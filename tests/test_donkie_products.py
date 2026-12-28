import pytest

from scripts.donkie_products import product_collisions, product_matches


def row(name="Orange", **changes):
    return dict({"name": name, "manufacturer": "Demo", "material": "PLA",
                 "weight": 1000, "diameter": 1.75, "color_hex": "DD8223",
                 "spool_type": "plastic", "is_refill": False}, **changes)


def test_embedded_product_number_matches_only_the_right_material():
    upstream = {"a": row("Orange 38-7986-9", spool_weight=107),
                "b": row("Black 38-9247-1", spool_weight=107)}
    community = {"c": row("PLA Orange / 38-7986-9", color_hex="dd8223"),
                 "d": row("PETG Black / 38-9247-1", material="PETG")}
    assert product_matches(upstream, community, {}) == {"a": "c"}
    assert product_collisions(upstream, community) == {"a", "b"}


@pytest.mark.parametrize("changes", [
    {"manufacturer": "Other"}, {"material": "PETG"}, {"weight": 750},
    {"diameter": 2.85}, {"is_refill": True}, {"name": "Orange Refill"},
    {"spool_type": "cardboard"}, {"spool_type": None}, {"name": "Silk Orange"},
    {"color_hex": "EE1122"}, {"finish": "matte"}, {"codes": ["A-002"]},
])
def test_sku_cannot_override_an_incompatible_package(changes):
    old = row(codes=["A-001"])
    assert not product_matches({"a": old}, {"b": {**old, **changes}}, {})


@pytest.mark.parametrize("attributes", [
    {"name": "PLA Orange 1000 g"}, {"name": "PLA 1.75 mm"},
    {"name": "Orange 2026-12-23"}, {"codes": ["SKU"], "color_hex": None},
    {"codes": ["SKU"], "spool_type": None}, {"codes": ["SKU"], "name": "Orange Refill"},
    {"eans_refill": ["4006381333931"]}, {"eans": ["4006381333930"]},
])
def test_shared_label_or_bad_identifier_does_not_establish_identity(attributes):
    same = row(**attributes)
    assert not product_matches({"a": same}, {"b": same}, {})


@pytest.mark.parametrize("attributes", [{"codes": ["A-001"]}, {"eans": ["4006381333931"]}])
def test_unique_product_only_and_no_retired_or_existing_id(attributes):
    product = row(**attributes)
    upstream, local = {"a": product}, {"b": product}
    assert product_matches(upstream, local, {}) == {"a": "b"}
    for retired in ({"a"}, {"b"}):
        assert not product_matches(upstream, local, retired)
    assert not product_matches(upstream, {"a": row(), **local}, {})
    assert not product_matches({"b": row(), **upstream}, local, {})
    other_pack = row(weight=500, **attributes)
    assert not product_matches(upstream, {**local, "x": other_pack}, {})
    assert not product_matches({**upstream, "y": other_pack}, local, {})


def test_conflicting_identifier_namespaces_or_crossed_matches():
    product = row(codes=["ABC"], eans=["4006381333931"])
    separate = {"x": row(codes=["ABC"]), "y": row(eans=["4006381333931"])}
    assert not product_matches({"a": product}, separate, {})
    assert not product_matches(separate, {"a": product}, {})
    conflicting = row(codes=["ABC"], eans=["8721632470086"])
    assert not product_matches({"a": product}, {"b": conflicting}, {})
    assert not product_matches({"a": product}, {"b": row(eans_refill=product["eans"])}, {})


def test_embedded_and_explicit_product_code_and_ordered_swatch():
    own = row(codes=["38-7986-9"], color_hex=None, color_hexes=["ff0000", "0000ff"])
    incoming = {**own, "codes": None, "name": "Orange 38-7986-9"}
    assert product_matches({"a": incoming}, {"b": own}, {}) == {"a": "b"}
    reversed_colors = {**own, "color_hexes": list(reversed(own["color_hexes"]))}
    assert not product_matches({"a": incoming}, {"b": reversed_colors}, {})
