"""Detect identifiers propagated across sizes, including within one color entry."""
from collections import Counter, defaultdict
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tarfile

from scripts.compile_filaments import get_filaments_from_data


def sources(root, ref=None):
    """Read JSON only, never run code or extract files from the base tree."""
    if ref is None:
        for path in sorted((root / "filaments").glob("*.json")):
            yield json.loads(path.read_bytes())
        return
    sha = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}"],
        cwd=root, text=True,
    ).strip()
    archive = subprocess.check_output(["git", "archive", "--format=tar", sha, "filaments"], cwd=root)
    with tarfile.open(fileobj=BytesIO(archive), mode="r:") as tar:
        for entry in tar:
            path = Path(entry.name)
            if path.parent == Path("filaments") and path.suffix == ".json":
                if not entry.isfile():
                    raise ValueError(f"Unexpected source type: {entry.name}")
                yield json.load(tar.extractfile(entry))


def package_index(rows):
    """Barcodes are global. Product codes are scoped to one manufacturer."""
    index = defaultdict(Counter)
    for row in rows:
        size = (row["weight"], row["diameter"])
        for gtin in set(row.get("eans") or ()).union(row.get("eans_refill") or ()):
            index["GTIN", gtin][size] += 1
        codes = {code.strip().casefold() for code in row.get("codes") or ()}
        for code in codes - {""}:
            index[row["manufacturer"].casefold(), code][size] += 1
    return index


def conflicts(root, ref=None):
    rows = (row for source in sources(root, ref) for row in get_filaments_from_data(source))
    return {key: sizes for key, sizes in package_index(rows).items() if len(sizes) > 1}


def regressions(before, after):
    """Permit cleanup and ID-only renames. Block new sizes or more ambiguous bindings."""
    for key, sizes in sorted(after.items()):
        if not sizes <= before.get(key, Counter()):
            label = "GTIN" if key[0] == "GTIN" else f"SKU ({key[0]})"
            details = ", ".join(f"{g:g} g/{mm:g} mm x{n}" for (g, mm), n in sorted(sizes.items()))
            yield f"{label} {key[1]} now spans {details}. Scope codes to verified packages."
