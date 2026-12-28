"""Three-way catalog import. Only the Community compiler interprets source data."""
from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.compile_filaments import expand_filament_data
from scripts.reconcile_upstream import candidate_key
from scripts.donkie_products import product_collisions, product_matches

PENDING = "contracts/donkie_pending.json"

IDENTITY = ("manufacturer", "name", "material", "weight", "diameter", "spool_type", "is_refill")
GROUP_FIELDS = {"density", "extruder_temp", "extruder_temp_range", "bed_temp",
                "bed_temp_range", "country_of_origin", "tds_url", "sds_url"}
COLOR_FIELDS = {"color_hex": "hex", "color_hexes": "hexes",
                "transmission_distance": "transmission_distance", "fill": "fill",
                "finish": "finish", "glow": "glow", "translucent": "translucent",
                "pattern": "pattern", "multi_color_direction": "multi_color_direction"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, encoding="utf-8").strip()


def expand_shared_colors(data):
    """Flatten explicit manufacturer defaults before using the Community compiler."""
    shared = data.pop("colors", {})
    if not isinstance(shared, dict):
        raise ValueError("Unsupported manufacturer color table")
    for group in data["filaments"]:
        for color in group["colors"]:
            defaults = shared.get(color["name"], {})
            if not isinstance(defaults, dict) or defaults.keys() - {"hex", "translucent"}:
                raise ValueError("Unsupported shared color definition for " + color["name"])
            if color.get("hex") is None and not color.get("hexes") and "hex" in defaults:
                value = defaults["hex"]
                if not isinstance(value, str) or not re.fullmatch(r"[a-fA-F0-9]{6}(?:[a-fA-F0-9]{2})?", value):
                    raise ValueError("Invalid shared color hex")
                color["hex"] = value
            if color.get("translucent") is None and "translucent" in defaults:
                if not isinstance(defaults["translucent"], bool):
                    raise ValueError("Invalid shared color translucency")
                color["translucent"] = defaults["translucent"]
    return data


def read_upstream(sha):
    # Read regular JSON blobs, never check out or execute the upstream tree.
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Invalid Donkie revision")
    result = {}
    for line in git("ls-tree", sha + ":filaments").splitlines():
        meta, name = line.split("\t", 1)
        if not name.endswith(".json"):
            continue
        if not meta.startswith("100644 blob ") or not re.fullmatch(r"[A-Za-z0-9_-]+\.json", name):
            raise ValueError("Unexpected upstream file: " + name)
        result[name] = expand_shared_colors(json.loads(git("show", sha + ":filaments/" + name)))
    if not result:
        raise ValueError("Empty upstream catalog")
    return result


def catalog(files):
    """Index rows and their source objects in compiler expansion order."""
    rows, bindings = {}, {}
    for filename, data in files.items():
        for group in data["filaments"]:
            # format() templates must only substitute the documented placeholder.
            if re.search(r"[{}]", group["name"].replace("{color_name}", "")):
                raise ValueError("Unsupported template in " + filename)
            expanded = expand_filament_data(data["manufacturer"], group)
            for weight in group["weights"]:
                for diameter in group["diameters"]:
                    for color in group["colors"]:
                        row = next(expanded)
                        key = row["id"]
                        if key in rows:
                            raise ValueError("Duplicate ID: " + key)
                        rows[key] = row
                        bindings[key] = filename, group, weight, diameter, color
    return rows, bindings


def target(binding, field):
    _, group, weight, _, color = binding
    if field in GROUP_FIELDS:
        return group, field
    if field == "spool_weight":
        return weight, field
    if field in COLOR_FIELDS:
        return color, COLOR_FIELDS[field]
    return None


def shade(row):
    return tuple(str(x).upper() for x in (row["color_hexes"] or [row["color_hex"]]))


def identifiers(row):
    return set((row["codes"] or []) + (row["eans"] or []) + (row["eans_refill"] or []))


def apply_product_tares(files, bindings, after, proposals, expected, held):
    """Isolate a subset of colors only when it maps to one physical package."""
    groups = defaultdict(list)
    applied = {}
    for src, dest in proposals.items():
        _, group, _, _, _ = bindings[dest]
        if len(group["weights"]) != 1 or len(group["diameters"]) != 1:
            held[src] = "product code shared across package definitions"
            continue
        groups[id(group), after[src]["spool_weight"]].append((src, dest))
    for (_, tare), pairs in groups.items():
        filename, group, _, _, _ = bindings[pairs[0][1]]
        colors = {id(bindings[dest][4]) for _, dest in pairs}
        part = group
        if len(colors) != len(group["colors"]):
            keep = [color for color in group["colors"] if id(color) not in colors]
            selected = [color for color in group["colors"] if id(color) in colors]
            part = deepcopy(dict(group, colors=selected))
            group["colors"] = keep
            files[filename]["filaments"].append(part)
        part["weights"][0]["spool_weight"] = tare
        for src, dest in pairs:
            expected[dest] = dict(expected[dest], spool_weight=tare)
            applied[src] = dest
    return applied


def reconcile(previous, upstream, files, retired, materials, pending=()):
    """Mutate only local source dictionaries. Conflicts stay out of the patch."""
    before, _ = catalog(previous)
    after, incoming = catalog(upstream)
    current, local = catalog(files)
    matches = product_matches(after, current, retired)
    collisions = product_collisions(after, current)
    proposals = {}
    removed = before.keys() - after.keys()
    held = {i: "removed or renamed upstream" for i in removed}
    names, packages, known_codes, brands = defaultdict(set), set(), set(), {}
    for filename, data in files.items():
        brands[data["manufacturer"].casefold()] = filename
    paths = {name.casefold(): name for name in files}
    for row in current.values():
        names[candidate_key(row)].add(row["id"])
        known_codes.update(identifiers(row))
    for key in removed:
        row = before[key]
        packages.add((row["manufacturer"], row["material"], shade(row)))
    # Only write a shared field if every affected variant independently agrees.
    requests = defaultdict(list)
    added, edited = set(), set()
    for key, row in sorted(after.items()):
        old, here = before.get(key), current.get(key)
        if old == row or here == row:
            continue
        if key in pending:
            held[key] = "previously held item changed upstream, review required"
            continue
        if key in matches:
            # Only fill a blank tare. A code match cannot authorize an ID or profile edit.
            dest = matches[key]
            tare = row["spool_weight"]
            existing = current[dest]["spool_weight"]
            if dest in removed or dest in pending or (row["manufacturer"], row["material"], shade(row)) in packages:
                held[key] = "possible replacement or unresolved local ID"
            elif old and any(old[f] != row[f] for f in row if f != "spool_weight"):
                held[key] = "additional upstream changes on a different ID"
            elif existing == tare:
                continue
            elif existing is not None or type(tare) not in (int, float) or not 0 < tare < float("inf"):
                held[key] = "product match has conflicting or missing tare"
            else:
                proposals[key] = dest
            continue
        filename, group, weight, diameter, color = incoming[key]
        if here is None:
            brand = row["manufacturer"].casefold()
            dest = brands.get(brand, filename)
            if old is not None or key in retired:
                held[key] = "not active locally or retired"
            elif row["material"] not in materials:
                held[key] = "material absent from Community"
            elif dest.casefold() in paths and files[paths[dest.casefold()]]["manufacturer"] != row["manufacturer"]:
                held[key] = "manufacturer or filename collision"
            elif key in collisions or names[candidate_key(row)] or identifiers(row) & known_codes:
                held[key] = "possible duplicate name, package or identifier"
            elif (row["manufacturer"], row["material"], shade(row)) in packages:
                held[key] = "possible replacement of a removed variant"
            elif "refill" in row["name"].casefold() and not row["is_refill"]:
                held[key] = "refill needs explicit package metadata"
            elif "legacy_id_spool_type" in weight:
                held[key] = "legacy identity requires review"
            else:
                # A single slice cannot cross-join a new color with old packages.
                part = deepcopy(dict(group, weights=[weight], diameters=[diameter], colors=[color]))
                files.setdefault(dest, {"manufacturer": row["manufacturer"], "filaments": []})
                files[dest]["filaments"].append(part)
                paths[dest.casefold()] = brands[brand] = dest
                names[candidate_key(row)].add(key)
                known_codes.update(identifiers(row))
                added.add(key)
            continue
        if any(here[f] != row[f] or (old and old[f] != row[f]) for f in IDENTITY):
            held[key] = "identity or display name differs"
            continue
        if shade(here) != shade(row) and (not old or shade(here) != shade(old)):
            held[key] = "local swatch differs"
            continue
        changes = {}
        for field, value in row.items():
            if value == here[field] or (old and old[field] == value) or (old is None and value is None):
                continue
            if value is None or (here[field] is not None and (not old or here[field] != old[field])):
                held[key] = "local conflict or removal: " + field
                break
            dest = target(local[key], field)
            if not dest:
                held[key] = "unsupported metadata: " + field
                break
            changes[field] = dest
        else:
            for field, (obj, attr) in changes.items():
                requests[id(obj), field].append((key, obj, attr))

    fields = {field for _, field in requests}
    owners = defaultdict(set)
    for key, binding in local.items():
        for field in fields:
            obj, _ = target(binding, field)
            owners[id(obj), field].add(key)
    # A blocked row can also block a second shared field. Resolve to a fixed point.
    while True:
        count = len(held)
        for token, entries in requests.items():
            keys = {entry[0] for entry in entries}
            values = {json.dumps(after[k][token[1]]) for k in keys}
            if keys != owners[token] or len(values) != 1 or keys.intersection(held):
                for key in keys:
                    held.setdefault(key, "shared definition: " + token[1])
        if len(held) == count:
            break
    expected = dict(current)
    for (_, field), entries in requests.items():
        for key, obj, attr in entries:
            if key not in held:
                obj[attr] = after[key][field]
                expected[key] = {**expected[key], field: after[key][field]}
                edited.add(key)
    applied = apply_product_tares(files, local, after, proposals, expected, held)
    edited.update(applied.values())
    expected.update({key: after[key] for key in added})
    if catalog(files)[0] != expected:
        raise ValueError("Unexpected change after compilation")
    return {"added": sorted(added), "updated": sorted(edited), "held": dict(sorted(held.items())),
            "matched_products": applied,
            "held_brands": {k: (after.get(k) or before[k])["manufacturer"] for k in sorted(held)}}


def load(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, data):
    dest = ROOT / path
    if dest.is_symlink():
        raise ValueError("Unexpected symbolic link")
    dest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8", newline="\n")


def update_links(audit):
    for filename in ("README.md", "public/index.html"):
        path = ROOT / filename
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        marked = [i for i, line in enumerate(lines) if "<!-- donkie-audit -->" in line]
        if len(marked) != 1:
            raise ValueError("Missing or duplicate audit marker in " + filename)
        i = marked[0]
        lines[i], count = re.subn(r"docs/audits/(?:upstream-2026-12-26\.md|donkie-[a-f0-9]{40}\.json)",
                                  audit, lines[i])
        if count != 1:
            raise ValueError("Missing or duplicate audit link in " + filename)
        path.write_text("".join(lines), encoding="utf-8", newline="\n")


def update_pending(pending, report):
    """Carry unresolved decisions forward until a reviewer removes them."""
    if pending.get("version") != 1 or not isinstance(pending.get("items"), dict):
        raise ValueError("Unexpected Donkie pending ledger")
    items = dict(pending["items"])
    for key, reason in report["held"].items():
        items[key] = dict(reason=reason, upstream=report["upstream"], manufacturer=report["held_brands"][key])
    return {"version": 1, "items": dict(sorted(items.items()))}


def prepare(base, tip, *, import_date=None):
    if git("rev-parse", "HEAD") != base or git("status", "--porcelain"):
        raise ValueError("Use a clean, isolated Community clone")
    status = load("contracts/upstream_status.json")
    tracker = status["upstreams"]["spoolmandb_upstream"]
    start = tracker["synced_through"]
    if not all(re.fullmatch("[0-9a-f]{40}", sha) for sha in (start, tip)):
        raise ValueError("Invalid upstream cursor")
    git("merge-base", "--is-ancestor", start, tip)
    files = {p.name: load(p) for p in sorted((ROOT / "filaments").glob("*.json"))}
    original = deepcopy(files)
    pending = load(PENDING)
    report = reconcile(read_upstream(start), read_upstream(tip), files,
                       load("contracts/retired_ids.json")["retired"],
                       {m["material"] for m in load("materials.json")}, pending["items"])
    report.update(previous=start, upstream=tip, community=base)
    pending = update_pending(pending, report)
    report["pending_count"] = len(pending["items"])
    for name, data in files.items():
        if original.get(name) == data:
            continue
        path = "filaments/" + name
        write(path, data)
        git("add", "--", path)
        git("commit", "-qm", "Sync Donkie catalog data for " + name, "--", path)
    if report["added"] or report["updated"]:
        write(PENDING, pending)
        tracker.update(synced_through=tip, latest_known_commit=tip,
                       last_import_date=import_date or datetime.now(timezone.utc).date().isoformat(),
                       latest_known_commit_date=git("show", "-s", "--format=%as", tip))
        write("contracts/upstream_status.json", status)
        audit = "docs/audits/donkie-" + tip + ".json"
        write(audit, report)
        update_links(audit)
        for script, args in [
            ("compile_id_baseline", ["--base-ref", base, "--update"]),
            ("readme_snapshot", ["--write"]),
            ("format_filaments", ["--check"]),
        ]:
            subprocess.run([sys.executable, "-X", "utf8", "scripts/" + script + ".py", *args],
                           cwd=ROOT, check=True)
        paths = [audit, PENDING, "public/index.html", "contracts/upstream_status.json", "contracts/compiled_id_baseline.json", "README.md"]
        git("add", "--", *paths)
        git("commit", "-qm", "Record reviewed Donkie revision, ID baseline and README totals", "--", *paths)
        git("diff", "--check", base, "HEAD")
        if git("status", "--porcelain"):
            raise ValueError("Unexpected uncommitted output")
    return report
