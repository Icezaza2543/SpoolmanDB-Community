import pytest
from scripts.compile_filaments import (
    expand_filament_data,
    generate_id,
    SpoolType,
    Finish,
    MultiColorDirection,
    normalize_spool_type_for_spoolman,
    resolve_is_refill,
)

def test_generate_id_normalization():
    # Test lowercase, ascii-stripping, and space removal
    result = generate_id(
        manufacturer="Bambu Lab",
        name="PLA Basic 🔵 Blue",
        material="PLA",
        weight=1000.0,
        diameter=1.75,
        spool_type=SpoolType.PLASTIC
    )
    # "🔵" is non-ascii, so encoded to ascii with ignore becomes ""
    # Spaces are stripped. everything becomes lowercase.
    assert result == "bambulab_pla_plabasicblue_1000_175_p"

def test_generate_id_no_spool_type():
    result = generate_id(
        manufacturer="Generic",
        name="Standard",
        material="PETG",
        weight=750.0,
        diameter=2.85,
        spool_type=None
    )
    assert result == "generic_petg_standard_750_285_n"

def test_expand_filament_data_invalid_hex():
    # Neither hex nor hexes specified
    filament_data = {
        "name": "Test PLA",
        "material": "PLA",
        "density": 1.24,
        "weights": [{"weight": 1000}],
        "diameters": [1.75],
        "colors": [{"name": "Red"}] # missing hex and hexes
    }
    with pytest.raises(ValueError, match="has no hex or hexes specified"):
        list(expand_filament_data("Test Brand", filament_data))

    # Both hex and hexes specified
    filament_data["colors"][0] = {
        "name": "Red",
        "hex": "FF0000",
        "hexes": ["FF0000", "00FF00"]
    }
    with pytest.raises(ValueError, match="has both hex and hexes specified"):
        list(expand_filament_data("Test Brand", filament_data))

def test_expand_filament_data_invalid_multicolor():
    # hexes specified but no direction
    filament_data = {
        "name": "Test PLA",
        "material": "PLA",
        "density": 1.24,
        "weights": [{"weight": 1000}],
        "diameters": [1.75],
        "colors": [{
            "name": "Multi",
            "hexes": ["FF0000", "00FF00"]
        }]
    }
    with pytest.raises(ValueError, match="has hexes specified but no multi_color_direction is set"):
        list(expand_filament_data("Test Brand", filament_data))

    # direction specified but no hexes
    filament_data["colors"][0] = {
        "name": "Single",
        "hex": "FF0000",
        "multi_color_direction": MultiColorDirection.COAXIAL
    }
    with pytest.raises(ValueError, match="has no hexes specified but multi_color_direction is set"):
        list(expand_filament_data("Test Brand", filament_data))

def test_expand_filament_data_valid():
    filament_data = {
        "name": "Super {color_name} PLA",
        "material": "PLA",
        "density": 1.24,
        "weights": [
            {"weight": 1000.0, "spool_weight": 250.0, "spool_type": SpoolType.PLASTIC},
            {"weight": 500.0}
        ],
        "diameters": [1.75, 2.85],
        "colors": [
            {"name": "Fire Red", "hex": "FF0000", "finish": Finish.GLOSSY},
            {"name": "Matte Black", "hex": "000000", "finish": Finish.MATTE}
        ]
    }
    results = list(expand_filament_data("BrandX", filament_data))

    # Total combinations = 2 weights * 2 diameters * 2 colors = 8 filaments
    assert len(results) == 8

    first = results[0]
    assert first["manufacturer"] == "BrandX"
    assert first["name"] == "Super Fire Red PLA"
    assert first["id"] == "brandx_pla_superfireredpla_1000_175_p"
    assert first["weight"] == 1000.0
    assert first["spool_weight"] == 250.0
    assert first["spool_type"] == SpoolType.PLASTIC
    assert first["diameter"] == 1.75
    assert first["color_hex"] == "FF0000"
    assert first["finish"] == Finish.GLOSSY


def test_expand_filament_data_upstream_compatible_name():
    """Compiled name must stay template + color only; material remains a separate field."""
    filament_data = {
        "name": "Plus {color_name}",
        "material": "ABS",
        "density": 1.04,
        "weights": [{"weight": 1000, "spool_type": SpoolType.PLASTIC}],
        "diameters": [1.75],
        "colors": [{"name": "BLACK", "hex": "000000"}],
    }
    result = list(expand_filament_data("AzureFilm", filament_data))[0]
    assert result["name"] == "Plus BLACK"
    assert result["material"] == "ABS"
    assert result["id"] == "azurefilm_abs_plusblack_1000_175_p"


def test_spool_type_normalization_and_id_stability():
    # Test normalization helper
    assert normalize_spool_type_for_spoolman(SpoolType.REFILL) is None
    assert normalize_spool_type_for_spoolman(SpoolType.UNKNOW) is None
    assert normalize_spool_type_for_spoolman("refill") is None
    assert normalize_spool_type_for_spoolman("unknow") is None
    assert normalize_spool_type_for_spoolman("unknown") is None
    assert normalize_spool_type_for_spoolman(None) is None

    assert normalize_spool_type_for_spoolman(SpoolType.PLASTIC) == "plastic"
    assert normalize_spool_type_for_spoolman(SpoolType.CARDBOARD) == "cardboard"
    assert normalize_spool_type_for_spoolman(SpoolType.METAL) == "metal"
    assert normalize_spool_type_for_spoolman("plastic") == "plastic"
    assert normalize_spool_type_for_spoolman("cardboard") == "cardboard"
    assert normalize_spool_type_for_spoolman("metal") == "metal"
    with pytest.raises(ValueError, match="Unsupported source spool_type"):
        normalize_spool_type_for_spoolman("invalid_value")

    assert resolve_is_refill(SpoolType.REFILL, None) is True
    assert resolve_is_refill(None, True) is True
    assert resolve_is_refill(SpoolType.UNKNOW, None) is False
    assert resolve_is_refill(None, None) is False

    # Test expand_filament_data with refill, unknow, metal, plastic, cardboard, and unknown
    filament_data = {
        "name": "{color_name} PLA",
        "material": "PLA",
        "density": 1.24,
        "weights": [
            {"weight": 1000.0, "spool_type": SpoolType.REFILL},
            {"weight": 1000.0, "spool_type": SpoolType.UNKNOW},
            {"weight": 1000.0, "spool_type": SpoolType.METAL},
            {"weight": 1000.0, "spool_type": SpoolType.PLASTIC},
            {"weight": 1000.0, "spool_type": SpoolType.CARDBOARD},
            {"weight": 1000.0, "spool_type": "unknown"}
        ],
        "diameters": [1.75],
        "colors": [
            {"name": "Red", "hex": "FF0000"}
        ]
    }

    results = list(expand_filament_data("TestBrand", filament_data))
    assert len(results) == 6

    # 1. refill -> normalized to None, ID suffix remains _r
    assert results[0]["spool_type"] is None
    assert results[0]["is_refill"] is True
    assert results[0]["id"] == "testbrand_pla_redpla_1000_175_r"

    # 2. unknow -> normalized to None, ID suffix remains _u
    assert results[1]["spool_type"] is None
    assert results[1]["is_refill"] is False
    assert results[1]["id"] == "testbrand_pla_redpla_1000_175_u"

    # 3. metal -> kept as metal, ID suffix is _m
    assert results[2]["spool_type"] == "metal"
    assert results[2]["is_refill"] is False
    assert results[2]["id"] == "testbrand_pla_redpla_1000_175_m"

    # 4. plastic -> kept as plastic, ID suffix is _p
    assert results[3]["spool_type"] == "plastic"
    assert results[3]["is_refill"] is False
    assert results[3]["id"] == "testbrand_pla_redpla_1000_175_p"

    # 5. cardboard -> kept as cardboard, ID suffix is _c
    assert results[4]["spool_type"] == "cardboard"
    assert results[4]["is_refill"] is False
    assert results[4]["id"] == "testbrand_pla_redpla_1000_175_c"

    # 6. unknown (string) -> normalized to None, ID suffix falls back to _n
    assert results[5]["spool_type"] is None
    assert results[5]["is_refill"] is False
    assert results[5]["id"] == "testbrand_pla_redpla_1000_175_n"

    # 7. unexpected invalid spool type -> raises KeyError
    with pytest.raises(KeyError):
        generate_id(
            manufacturer="TestBrand",
            name="PLA",
            material="PLA",
            weight=1000.0,
            diameter=1.75,
            spool_type="invalid_value"
        )


def test_explicit_refill_metadata_and_conflicts():
    filament_data = {
        "name": "{color_name} PLA",
        "material": "PLA",
        "density": 1.24,
        "weights": [{"weight": 1000.0, "is_refill": True}],
        "diameters": [1.75],
        "colors": [{"name": "Red", "hex": "FF0000"}],
    }

    result = list(expand_filament_data("TestBrand", filament_data))[0]
    assert result["spool_type"] is None
    assert result["is_refill"] is True
    assert result["id"] == "testbrand_pla_redpla_1000_175_r"

    filament_data["weights"] = [
        {"weight": 1000.0, "spool_type": SpoolType.PLASTIC, "is_refill": True}
    ]
    with pytest.raises(ValueError, match="cannot have another spool_type"):
        list(expand_filament_data("TestBrand", filament_data))

    filament_data["weights"] = [
        {"weight": 1000.0, "spool_type": SpoolType.REFILL, "is_refill": False}
    ]
    with pytest.raises(ValueError, match="conflicts with is_refill false"):
        list(expand_filament_data("TestBrand", filament_data))

    filament_data["weights"] = [
        {"weight": 1000.0, "spool_type": SpoolType.UNKNOW, "is_refill": True}
    ]
    with pytest.raises(ValueError, match="cannot have another spool_type"):
        list(expand_filament_data("TestBrand", filament_data))


def test_expand_filament_data_fill_metadata():
    import json
    import jsonschema
    from pathlib import Path
    from scripts.compile_filaments import Fill

    filament_data = {
        "name": "Nylon {color_name}",
        "material": "PA",
        "density": 1.14,
        "fill": Fill.CARBON_FIBER,
        "weights": [{"weight": 1000, "spool_type": SpoolType.PLASTIC}],
        "diameters": [1.75],
        "colors": [
            {"name": "Standard CF", "hex": "1A1A1A"},
            {"name": "Custom GF", "hex": "D3D3D3", "fill": Fill.GLASS_FIBER},
        ],
    }

    results = list(expand_filament_data("TestBrand", filament_data))
    assert len(results) == 2

    # Top-level fill passthrough
    assert results[0]["fill"] == Fill.CARBON_FIBER
    assert results[0]["id"] == "testbrand_pa_nylonstandardcf_1000_175_p"

    # Color-level override
    assert results[1]["fill"] == Fill.GLASS_FIBER
    assert results[1]["id"] == "testbrand_pa_nyloncustomgf_1000_175_p"

    # Omitted fill
    no_fill_data = {
        "name": "PLA {color_name}",
        "material": "PLA",
        "density": 1.24,
        "weights": [{"weight": 1000, "spool_type": SpoolType.PLASTIC}],
        "diameters": [1.75],
        "colors": [{"name": "Red", "hex": "FF0000"}],
    }
    no_fill_res = list(expand_filament_data("TestBrand", no_fill_data))[0]
    assert no_fill_res["fill"] is None

    # Verify ID is identical whether fill is provided or omitted
    data_without_fill = dict(filament_data)
    del data_without_fill["fill"]
    data_without_fill["colors"] = [{"name": "Standard CF", "hex": "1A1A1A"}]
    res_no_fill_id = list(expand_filament_data("TestBrand", data_without_fill))[0]
    assert results[0]["id"] == res_no_fill_id["id"]

    # Validate against compiled schema
    compiled_schema_path = Path(__file__).parent.parent / "filaments.compiled.schema.json"
    with compiled_schema_path.open(encoding="utf-8") as f:
        compiled_schema = json.load(f)

    validator = jsonschema.Draft7Validator(compiled_schema)
    validator.validate(results)


def test_legacy_id_spool_type_behavior():
    filament_data = {
        "name": "{color_name} PLA",
        "material": "PLA",
        "density": 1.24,
        "weights": [
            {
                "weight": 1000.0,
                "spool_type": SpoolType.PLASTIC,
                "legacy_id_spool_type": SpoolType.UNKNOW,
            },
            {
                "weight": 1000.0,
                "spool_type": SpoolType.CARDBOARD,
                "legacy_id_spool_type": None,
            },
        ],
        "diameters": [1.75],
        "colors": [{"name": "White", "hex": "FFFFFF"}],
    }

    results = list(expand_filament_data("TestBrand", filament_data))
    assert len(results) == 2

    # Result 0: real spool_type is plastic, but generated ID has legacy _u suffix
    assert results[0]["spool_type"] == "plastic"
    assert results[0]["id"] == "testbrand_pla_whitepla_1000_175_u"
    assert "legacy_id_spool_type" not in results[0]

    # Result 1: real spool_type is cardboard, legacy_id_spool_type is null, so generated ID has legacy _n suffix
    assert results[1]["spool_type"] == "cardboard"
    assert results[1]["id"] == "testbrand_pla_whitepla_1000_175_n"
    assert "legacy_id_spool_type" not in results[1]


def test_corrected_refill_can_retain_its_historical_physical_spool_id():
    data = {
        "name": "{color_name}", "material": "PLA", "density": 1.24,
        "weights": [
            {"weight": 1000, "legacy_id_spool_type": "cardboard", "is_refill": True},
            {"weight": 750, "legacy_id_spool_type": "plastic", "is_refill": True},
            {"weight": 500, "is_refill": True},
        ],
        "diameters": [1.75], "colors": [{"name": "Blue", "hex": "0000ff"}],
    }
    rows = list(expand_filament_data("Test", data))
    assert [row["id"].split("_")[-1] for row in rows] == ["c", "p", "r"]
    for row in rows:
        assert row["is_refill"] and row["spool_type"] is None and row["spool_weight"] is None
        assert "legacy_id_spool_type" not in row


def test_compiled_schema_refill_exceptions_are_limited_to_audited_ids():
    import csv
    import json
    from pathlib import Path
    import jsonschema

    root = Path(__file__).resolve().parents[1]
    schema = json.loads((root / "filaments.compiled.schema.json").read_bytes())
    with (root / "docs/audits/refill-2026-12-28.csv").open(encoding="utf-8") as source:
        approved = {r["public_id"] for r in csv.DictReader(source) if r["decision"] == "confirmed refill"}
    rule = schema["items"]["allOf"][0]
    assert len(approved) == 83
    with (root / "docs/audits/refill-2026-12-30.csv").open(encoding="utf-8") as source:
        newly_verified = {r["public_id"] for r in csv.DictReader(source) if r["decision"] == "confirmed refill"}
    assert len(newly_verified) == 193
    assert not approved.intersection(newly_verified)
    approved.update(newly_verified)
    with (root / "docs/audits/followup-2026-12-30-coils.csv").open(encoding="utf-8") as source:
        coils = list(csv.DictReader(source))
    ids = {entry["public_id"] for entry in coils}
    assert len(ids) == len(coils) == 92
    assert not approved.intersection(ids)
    assert all(entry["source"].startswith("https://") and entry["reason"] for entry in coils)
    approved.update(ids)
    assert set(rule["then"]["properties"]["id"]["anyOf"][1]["enum"]) == approved
    validate = jsonschema.Draft7Validator(rule).is_valid
    row = dict(is_refill=True, spool_type=None)
    assert all(validate(dict(row, id=k)) for k in approved)
    assert validate(dict(row, id="new_r"))
    assert not validate(dict(row, id="unaudited_p"))
    assert not validate(dict(row, id=next(iter(approved)), spool_type="plastic"))


def test_color_display_name_preserves_public_id_input():
    data = {
        "name": "PLA Pure {color_name}",
        "material": "PLA",
        "density": 1.24,
        "weights": [{"weight": 1000, "spool_type": SpoolType.PLASTIC}],
        "diameters": [1.75],
        "colors": [
            {
                "name": "Pure White",
                "display_name": "PLA Pure White",
                "hex": "FFFFFF",
            }
        ],
    }

    result = list(expand_filament_data("Bambu Lab", data))[0]

    assert result["name"] == "PLA Pure White"
    assert result["id"] == "bambulab_pla_plapurepurewhite_1000_175_p"
    assert "display_name" not in result

