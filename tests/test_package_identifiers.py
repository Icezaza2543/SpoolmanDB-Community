import subprocess

import pytest

from scripts.package_identifiers import conflicts, package_index, regressions, sources


def row(weight=1000, diameter=1.75, **extra):
    return dict(manufacturer="Acme", weight=weight, diameter=diameter, **extra)


def ambiguous(*rows):
    return {k: v for k, v in package_index(rows).items() if len(v) > 1}


def test_shared_color_expands_to_multiple_packages(tmp_path):
    (tmp_path / "filaments").mkdir()
    (tmp_path / "filaments" / "a.json").write_text(
        '{"manufacturer":"Acme","filaments":[{"name":"PLA {color_name}","material":"PLA",'
        '"density":1.24,"weights":[{"weight":500},{"weight":1000}],"diameters":[1.75,2.85],'
        '"colors":[{"name":"Red","hex":"FF0000","codes":["Red"],"eans":["8718924478622"]}]}]}',
        encoding="utf8",
    )
    found = conflicts(tmp_path)
    assert set(found) == {("acme", "red"), ("GTIN", "8718924478622")}
    assert len(found["acme", "red"]) == 4
    assert len(list(regressions({}, found))) == 2


def test_gtin_global_and_refill_included_but_codes_local():
    other = row(500, codes=["abc"], eans_refill=["123"])
    other["manufacturer"] = "Another"
    assert set(ambiguous(row(eans=["123"], codes=["ABC"]), other)) == {("GTIN", "123")}


def test_same_size_and_duplicate_values_are_not_conflicts():
    assert not ambiguous(row(codes=["a", "A"]), row(codes=["a"]))
    assert package_index([row(eans=["1"], eans_refill=["1"])])["GTIN", "1"][1000, 1.75] == 1


def test_guard_allows_reductions_not_different_sizes_or_more_rows():
    a, b, c = (row(weight=n, codes=[" Q "]) for n in (1000, 2000, 3000))
    base = ambiguous(a, b, c)
    assert not list(regressions(base, ambiguous(c, b, a)))
    assert not list(regressions(base, ambiguous(a, b)))
    assert not list(regressions(base, ambiguous(a)))
    assert list(regressions(base, ambiguous(a, b, b)))
    assert list(regressions(base, ambiguous(a, row(diameter=2.85, codes=["q"]))))


def test_invalid_base_does_not_disable_check(tmp_path):
    with pytest.raises(subprocess.CalledProcessError):
        list(sources(tmp_path, "--help"))
