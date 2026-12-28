"""Match differently named public IDs for tare comparisons only."""
from collections import Counter, defaultdict
import re

from scripts.data_semantics import validate_gtin_checksum
from scripts.duplicate_catalog import normalize_name


# Retail item numbers such as 38-7986-9. Do not infer SKUs from colors,
# dimensions, dates, filament weights or arbitrary numbers in a title.
_ITEM = re.compile(r"(?<![\w-])[0-9]{2}-[0-9]{4}-[0-9]{1,2}(?![\w-])")
_PACK = ("weight", "diameter", "spool_type")
_TRAITS = ("fill", "finish", "pattern", "multi_color_direction", "translucent", "glow")


def _codes(row):
    skus = {s.strip().casefold() for s in row.get("codes") or () if s.strip()}
    skus.update(_ITEM.findall(row["name"]))
    return skus, set(row.get("eans") or ())


def _index(rows):
    # Index all sizes, refills and already matched IDs before selecting candidates.
    # Otherwise a code shared across packages can appear unique.
    owners = defaultdict(set)
    for key, row in rows.items():
        skus, gtins = _codes(row)
        for sku in skus:
            owners[row["manufacturer"].casefold(), sku].add(key)
        for gtin in gtins.union(row.get("eans_refill") or ()):
            owners[None, gtin].add(key)
    return owners


def product_collisions(upstream, current):
    """Hold new IDs whose product numbers already exist even if metadata conflicts."""
    incoming, local = _index(upstream), _index(current)
    return {key for token in incoming.keys() & local.keys() for key in incoming[token]}


def _label(row):
    return normalize_name(_ITEM.sub("", row["name"]), row["manufacturer"], row["material"])


def _swatch(row):
    values = row.get("color_hexes") or [row.get("color_hex")]
    return tuple(v.upper() for v in values) if all(values) else ()


def _compatible(left, right):
    for row in (left, right):
        if row.get("is_refill") is not False or "refill" in row["name"].casefold():
            return False
        if row.get("spool_type") not in ("plastic", "cardboard", "metal"):
            return False
        if not all(validate_gtin_checksum(ean) for ean in row.get("eans") or ()):
            return False
    if any(left[k].casefold() != right[k].casefold() for k in ("manufacturer", "material")):
        return False
    if any(left[k] != right[k] for k in _PACK):
        return False
    if any(left.get(k) != right.get(k) for k in _TRAITS):
        return False
    # Refill barcodes can block a match, but never establish a spool match.
    codes = list(zip(_codes(left), _codes(right)))
    if not any(a & b for a, b in codes):
        return False
    for a, b in codes:
        if a and b and a != b:
            return False
    label, swatch = _label(left), _swatch(left)
    return bool(label and swatch and label == _label(right) and swatch == _swatch(right))


def product_matches(upstream, current, retired):
    """Return upstream ID -> Community ID for unique, compatible products.

    The caller decides whether a tare change is safe. Never use this to
    replace an ID, copy a print profile or overwrite a local measurement.
    """
    incoming, local = _index(upstream), _index(current)
    pairs = set()
    blocked = set()
    for token in incoming.keys() & local.keys():
        a, b = incoming[token], local[token]
        if len(a) != 1 or len(b) != 1:
            blocked.update(a | b)
            continue
        pairs.add((next(iter(a)), next(iter(b))))
    # A SKU and a GTIN may each be unique but point to different products.
    uses = Counter(key for pair in pairs for key in pair)
    return {
        src: dst for src, dst in sorted(pairs)
        if src not in current and dst not in upstream
        and src not in retired and dst not in retired
        and src not in blocked and dst not in blocked
        and uses[src] == uses[dst] == 1
        and _compatible(upstream[src], current[dst])
    }
