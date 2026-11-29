"""A filler alone cannot identify the material of a new public record (#86)."""

import json

import pytest

from scripts.compile_id_baseline import (
    check_baseline_manifest_detailed,
    compile_current_id_manifest,
    write_baseline_manifest,
)


def catalog(sources, material, colors, *, append=False):
    sources.mkdir(exist_ok=True)
    definition = {
        "material": material, "name": "Sample {color_name}", "density": 1.2,
        "weights": [{"weight": 1000, "spool_type": "plastic"}], "diameters": [1.75],
        "colors": [{"name": name, "hex": "000000"} for name in colors],
    }
    path = sources / "brand.json"
    definitions = json.loads(path.read_text())["filaments"] if append else []
    path.write_text(json.dumps({"manufacturer": "Brand", "filaments": [*definitions, definition]}))
    manifest, errors = compile_current_id_manifest(sources)
    assert not errors
    return {"version": 1, "count": len(manifest), "manifest": manifest}


@pytest.mark.parametrize("material", ["CF", "cf", "Carbon Fiber", "CF15", "15% Carbon Fibre"])
def test_new_filler_only_variant_fails_even_when_enrolled(tmp_path, material):
    sources = tmp_path / "filaments"
    base = catalog(sources, material, ["Black"])
    head = catalog(sources, material, ["Black", "Blue"])
    result = check_baseline_manifest_detailed(head, sources, base, strict_head_sync=True)
    assert len(result.all_errors) == 1
    error = result.all_errors[0]
    assert "base polymer" in error and "sampleblue" in error and "sampleblack" not in error
    assert not result.added_diagnostics  # Don't suggest enrolling a rejected variant.


@pytest.mark.parametrize("material", ["PETG-CF", "PA-CF", "PA6-CF15", "TPU", "TPE"])
def test_composite_or_ungraded_polymer_does_not_need_a_percentage_or_hardness(tmp_path, material):
    sources = tmp_path / "filaments"
    head = catalog(sources, material, ["Black"])
    result = check_baseline_manifest_detailed(head, sources, {"version": 1, "count": 0, "manifest": {}},
                                              strict_head_sync=True)
    assert not result.all_errors


def test_enrolling_new_bare_cf_does_not_write_baseline(tmp_path):
    sources = tmp_path / "filaments"
    base = catalog(sources, "CF", ["Black"])
    path = tmp_path / "baseline.json"
    path.write_text(json.dumps(base))
    original = path.read_bytes()
    catalog(sources, "CF", ["Black", "Blue"])
    with pytest.raises(SystemExit):
        write_baseline_manifest(path, sources)
    assert path.read_bytes() == original


@pytest.mark.parametrize("supply_base", [False, True])
def test_new_baseline_file_cannot_enroll_bare_cf(tmp_path, supply_base):
    sources = tmp_path / "filaments"
    base = catalog(sources, "CF", ["Black"])
    path = tmp_path / "new-baseline.json"
    catalog(sources, "CF", ["Black", "Blue"])
    with pytest.raises(SystemExit):
        write_baseline_manifest(path, sources, base_baseline_path=base if supply_base else None)
    assert not path.exists()


def test_exact_reinstatement_of_historical_cf_is_not_a_new_product(tmp_path):
    sources = tmp_path / "filaments"
    base = catalog(sources, "PETG-CF", ["Black"])
    head = catalog(sources, "CF", ["Black"], append=True)
    [(key, old_id)] = head["manifest"].items() - base["manifest"].items()
    previous = {"version": 1, "retired": {old_id: {
        "reason": "reclassification", "replaced_by": "brand_petg-cf_sampleblack_1000_175_p",
        "ref": "#86", "source": "https://example.org/audit", "retired_key": key,
    }}}
    result = check_baseline_manifest_detailed(head, sources, base, strict_head_sync=True, base_retired=previous)
    assert not result.all_errors
    assert result.stats["reinstated"] == 1
