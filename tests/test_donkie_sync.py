from copy import deepcopy
import pytest
from scripts.sync_donkie import catalog, reconcile
from scripts.run_donkie_sync import passing, check_pr


def data(*names, tare=140, sizes=(1000,)):
    return {"demo.json": {"manufacturer": "Demo", "filaments": [{
        "name": "{color_name}", "material": "PLA", "density": 1.24,
        "diameters": [1.75], "weights": [{"weight": g, "spool_type": "plastic",
                                        "spool_weight": tare} for g in sizes],
        "colors": [{"name": n, "hex": "123456"} for n in names],
    }]}}


def sync(old, new, here, retired=()):
    return reconcile(old, new, here, retired, {"PLA"})


def test_partial_addition_does_not_expand_local_packages_or_touch_other_colors():
    here = data("A", "Community", sizes=(500, 1000))
    existing = catalog(here)[0]
    new = data("A", "B")
    report = sync(data("A"), new, here)
    assert len(report["added"]) == 1
    rows = catalog(here)[0]
    assert len(rows) == 5
    assert all(rows[i] == row for i, row in existing.items())
    assert rows[report["added"][0]]["weight"] == 1000
    assert not sync(data("A"), new, here)["added"]


def test_three_way_metadata_with_local_extensions_and_separate_conflict():
    old = data("A", "B")
    here = deepcopy(old)
    a, b = here["demo.json"]["filaments"][0]["colors"]
    a["codes"] = ["own"]
    b["hex"] = "FFFFFF"
    new = data("A", "B", "C")
    for color in new["demo.json"]["filaments"][0]["colors"]:
        color["hex"] = "AAAAAA"
    report = sync(old, new, here)
    assert a["hex"] == "AAAAAA" and a["codes"] == ["own"]
    assert b["hex"] == "FFFFFF"
    assert len(report["updated"]) == len(report["held"]) == len(report["added"]) == 1


def test_catalog_preserves_identity_and_holds_retired_and_ambiguous_candidates():
    here = data("Gray")
    incoming = data("Grey", "Old", "New")
    retired = {i for i in catalog(incoming)[0] if "_old_" in i}
    report = sync({}, incoming, here, retired)
    assert len(report["added"]) == 1 and len(report["held"]) == 2
    before = deepcopy(here)
    report = sync(data("Gray"), data("Renamed"), here)
    assert len(report["held"]) == 2
    assert here == before


def test_shared_tare_needs_unanimous_match():
    here = data("A", "B", "Local")
    before = deepcopy(here)
    new = data("A", "B", tare=190)
    assert len(sync(data("A", "B"), new, here)["held"]) == 2
    assert here == before
    here = data("A", "B")
    assert len(sync(data("A", "B"), new, here)["updated"]) == 2
    assert here == new


def test_local_tare_conflict_and_upstream_removal_keep_local_data():
    here = data("A", tare=200)
    for tare in (190, None):
        assert sync(data("A"), data("A", tare=tare), here)["held"]
        assert here == data("A", tare=200)
    assert sync(data("A"), {}, here)["held"]
    assert here == data("A", tare=200)


def test_refill_without_packaging_and_unknown_material_are_held():
    here = data("A")
    assert sync({}, data("B - Refill"), here)["held"]
    new = data("C")
    new["demo.json"]["filaments"][0]["material"] = "NEW"
    assert sync({}, new, here)["held"]
    assert here == data("A")


def test_gate_requires_all_checks_and_rejects_failures():
    checks = [{"name": name, "workflow": "Build", "bucket": "pass"}
              for name in ("validate", "compile", "spoolman-canary")]
    assert not passing(checks)
    checks.append({"workflow": "", "name": "CodeQL", "bucket": "pass"})
    checks.append({"workflow": "Build", "name": "deploy", "bucket": "skipping"})
    assert passing(checks)
    checks[1]["bucket"] = "pending"
    assert not passing(checks)
    checks[1]["bucket"] = "fail"
    with pytest.raises(RuntimeError):
        passing(checks)


def test_reject_head_base_author_fork_or_review_change():
    pr = dict(state="OPEN", author={"login": "me"}, baseRefName="main",
              headRepository={"nameWithOwner": "Icezaza2543/SpoolmanDB-Community"},
              baseRefOid="base", headRefOid="head", headRefName="branch",
              mergeable="MERGEABLE", reviewDecision="")
    args = ("branch", "base", "head", "me")
    check_pr(pr, *args)
    for k, v in [("baseRefOid", "other"), ("headRefOid", "other"),
                 ("author", {"login": "someone"}), ("headRepository", None),
                 ("state", "CLOSED"), ("reviewDecision", "CHANGES_REQUESTED")]:
        with pytest.raises(RuntimeError):
            check_pr({**pr, k: v}, *args)


def test_publication_requires_fresh_green_pr_and_watches_deploy(monkeypatch):
    from scripts import run_donkie_sync as runner

    events = []
    branch = "codex/donkie-tip-base"

    def git(*args):
        if args[0] == "ls-remote":
            if args[2] != "refs/heads/main":
                return ""
            return "tip" if args[1] == runner.UPSTREAM else "base"
        if args[0] == "push":
            events.append("push")
            return ""
        assert args == ("rev-parse", "HEAD")
        return "head"

    def gh(*args):
        if args[0] == "api":
            return "me"
        if args[1] == "list":
            return "[]"
        events.append(args[1])
        if args[1] == "create":
            assert "--draft" in args
            return "https://github.com/" + runner.REPO + "/pull/42"
        if args[1] == "merge":
            assert args[-2:] == ("--match-head-commit", "head")

    def view(number):
        assert number == "42"
        if "merge" in events:
            return dict(state="MERGED", mergeCommit={"oid": "merged"})
        return dict(state="OPEN", author={"login": "me"}, baseRefName="main",
                    headRepository={"nameWithOwner": runner.REPO}, isDraft="ready" not in events,
                    baseRefOid="base", headRefOid="head", headRefName=branch,
                    mergeable="MERGEABLE", reviewDecision="")

    def checks(number):
        events.append("checks")
        return [{"name": name, "workflow": "Build", "bucket": "pass"}
                for name in ("validate", "compile", "spoolman-canary")] + [
                    {"workflow": "", "name": "CodeQL", "bucket": "pass"}]

    monkeypatch.setattr(runner, "git", git)
    monkeypatch.setattr(runner, "gh", gh)
    monkeypatch.setattr(runner, "view", view)
    monkeypatch.setattr(runner, "checks", checks)
    monkeypatch.setattr(runner.time, "sleep", lambda _: None)
    monkeypatch.setattr(runner, "wait_for_build", lambda sha: events.append("deploy-" + sha))
    report = dict(community="base", upstream="tip", previous="prior", added=["A"], updated=[], held={})
    runner.publish(report)
    assert events == ["push", "create", "checks", "ready", "checks", "checks", "merge", "deploy-merged"]
    events.clear()
    monkeypatch.setattr(runner, "checks", lambda _: [{"workflow": "Build", "name": "compile",
                                                      "bucket": "fail"}])
    with pytest.raises(RuntimeError, match="CI failed"):
        runner.publish(report)
    assert events == ["push", "create"]


def test_no_publication_when_current_or_only_conflicts(monkeypatch):
    from scripts import run_donkie_sync as runner

    tip = "c" * 40
    monkeypatch.setattr(runner, "git", lambda *args: tip)
    tracker = {"synced_through": tip}
    monkeypatch.setattr(runner, "load", lambda path: {"items": {"hold": {}}} if path == runner.PENDING
                        else {"upstreams": {"spoolmandb_upstream": tracker}})
    monkeypatch.setattr(runner, "publish", lambda report: pytest.fail("Empty PR"))
    assert runner.run(True)["pending_count"] == 1
    tracker["synced_through"] = "old"
    monkeypatch.setattr(runner, "prior_import_date", lambda *_: None)
    monkeypatch.setattr(runner, "prepare", lambda *a, **kw: dict(added=[], updated=[], held={"id": "review"}))
    with pytest.raises(SystemExit, match="Review held"):
        runner.run(True)


def test_fill_unique_product_tares_without_overwriting_a_shared_package():
    here = data("PLA Orange / 38-7986-9", "Other", "PLA Transparent / 38-7986-7", tare=None)
    original = catalog(here)[0]
    upstream = data("Orange 38-7986-9", "Transparent 38-7986-7", tare=107)
    report = sync({}, upstream, here)
    assert not report["added"] and not report["held"]
    assert len(report["matched_products"]) == len(report["updated"]) == 2
    rows = catalog(here)[0]
    for key in report["updated"]:
        original[key]["spool_weight"] = 107
    assert rows == original
    assert len(here["demo.json"]["filaments"]) == 2
    assert not sync({}, upstream, here)["updated"]


def test_same_code_different_material_or_local_measurement_is_held():
    here = data("PLA Black / 38-9247-1", tare=154)
    old = deepcopy(here)
    upstream = data("Black 38-9247-1", tare=107)
    assert sync({}, upstream, here)["held"]
    upstream["demo.json"]["filaments"][0]["material"] = "PETG"
    report = reconcile({}, upstream, here, {}, {"PLA", "PETG"})
    assert report["held"] and not report["added"]
    assert old == here


def test_shared_color_defaults_preserve_per_color_overrides_and_zero_alpha():
    from scripts.sync_donkie import expand_shared_colors

    source = data("A", "B", "C")["demo.json"]
    source["colors"] = {n: {"hex": "ABCDEF00", "translucent": True} for n in "ABC"}
    a, b, c = source["filaments"][0]["colors"]
    del a["hex"]
    b["translucent"] = False
    del c["hex"]
    c.update(hexes=["990011", "0000FF"], multi_color_direction="coaxial")
    result = expand_shared_colors(source)
    assert "colors" not in result
    assert a["hex"] == "ABCDEF00" and a["translucent"] is True
    assert b["hex"] == "123456" and b["translucent"] is False
    assert "hex" not in c and len(c["hexes"]) == 2


@pytest.mark.parametrize("definition", [{"ral": "9001"}, {"hex": "zzzzzz"}, {"translucent": 1}])
def test_unknown_color_reference_fails_before_publication(definition):
    from scripts.sync_donkie import expand_shared_colors

    source = data("A")["demo.json"]
    del source["filaments"][0]["colors"][0]["hex"]
    source["colors"] = {"A": definition}
    with pytest.raises(ValueError):
        expand_shared_colors(source)


def test_unresolved_items_survive_mixed_and_later_clean_batches():
    from scripts.sync_donkie import update_pending

    old = data("A")
    key = next(iter(catalog(old)[0]))
    prior = {"old": dict(reason="preserve", manufacturer="Other", upstream="a" * 40)}
    held = {"version": 1, "items": deepcopy(prior)}
    here = data("A", tare=200)
    report = sync(old, data("A", "B", tare=190), here)
    assert report["added"] and report["held"]
    ledger = update_pending(held, dict(report, upstream="b" * 40))
    assert ledger["items"]["old"] == prior["old"]
    assert ledger["items"][key]["manufacturer"] == "Demo"
    assert update_pending(ledger, {"held": {}}) == ledger
    # Later changes cannot silently take over an unresolved ID.
    again = reconcile(old, data("A", tare=205), data("A"), {}, {"PLA"}, ledger["items"])
    assert key in again["held"] and not again["updated"]


def test_new_upstream_row_keeps_a_local_extension():
    here = data("Wood")
    here["demo.json"]["filaments"][0]["fill"] = "wood"
    old = deepcopy(here)
    result = sync({}, data("Wood"), here)
    assert here == old and not result["held"] and not result["updated"]


def test_retry_date_is_validated_against_the_exact_tip(monkeypatch):
    import json
    from scripts import run_donkie_sync as runner

    tracker = dict(synced_through="tip", last_import_date="2020-12-30")
    monkeypatch.setattr(runner, "git", lambda *a: json.dumps(
        {"upstreams": {"spoolmandb_upstream": tracker}}))
    assert runner.prior_import_date("base", "tip") == "2020-12-30"
    with pytest.raises(ValueError):
        runner.prior_import_date("base", "other")
    tracker["last_import_date"] = "9999-01-01"
    with pytest.raises(ValueError):
        runner.prior_import_date("base", "tip")
