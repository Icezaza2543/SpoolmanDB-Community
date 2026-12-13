import json
from types import SimpleNamespace

import pytest

from scripts import restack_rename as cli
from scripts.rename_migration import regen_line
from scripts.restack_rename import (
    RestackError, expected_paths, listed_pairs, new_pairs, parse_regen_command, parse_regen_line,
)

ARGS = ["--file", "NTHGrillon.json", "--rename", "grillon3 PLA | {color_name}", "grillon3 {color_name}", "PLA",
        "--ref", "https://github.com/Donkie/SpoolmanDB/pull/527",
        "--source", "772db6730b2adfd046be91d64914665268f1362e"]


def test_helper_regen_line_round_trips():
    line = regen_line([*ARGS, "--apply"])
    assert line.startswith("regen: python scripts/rename_migration.py ")
    assert parse_regen_line(f"Rename only.\n\n{line}\n") == ARGS


def test_helper_regen_line_drops_base_ref_and_adds_apply():
    line = regen_line([*ARGS, "--base-ref", "abc123"])
    assert "--base-ref" not in line and line.endswith(" --apply")
    assert parse_regen_line(line) == ARGS


@pytest.mark.parametrize("body", [
    "regen: `python scripts/rename_migration.py --file a.json --rename A B PLA --ref r --source s --apply`",
    "`regen: python scripts/rename_migration.py --file a.json --rename A B PLA --ref r --source s --apply`",
    "  regen: python3 scripts/rename_migration.py --file a.json --rename A B PLA --ref r --source s --apply",
])
def test_regen_line_accepts_markdown_forms(body):
    assert parse_regen_line(body)[:2] == ["--file", "a.json"]


@pytest.mark.parametrize("body, message", [
    ("no line here", "found 0"),
    ("regen:\n\n---\nregen:   \n", "found 0"),
    ("regen: python scripts/rename_migration.py --file a.json --ref r --source s --apply\n" * 2, "found 2"),
])
def test_regen_line_must_be_unique(body, message):
    with pytest.raises(RestackError, match=message):
        parse_regen_line(body)


@pytest.mark.parametrize("command, message", [
    ("python scripts/other.py --file a.json --ref r --source s --apply", "must start"),
    ("python scripts/rename_migration.py --file a.json --ref r --source s", "--apply"),
    ("python scripts/rename_migration.py --file a.json --ref r --source s --base-ref x --apply", "--base-ref"),
    ("python scripts/rename_migration.py --file a.json --ref r --source s --verify --apply", "--verify"),
    ("python scripts/rename_migration.py --file a.json --rename A B --ref r --source s --apply", "--rename needs 3"),
    ("python scripts/rename_migration.py --file a.json --source s --apply", "missing --ref"),
    ("python scripts/rename_migration.py --file 'a.json --apply", "cannot parse"),
])
def test_regen_command_rejects(command, message):
    with pytest.raises(RestackError, match=message):
        parse_regen_command(command)


def test_listed_pairs_and_new_pairs():
    body = "<details>\n\n```text\na_1 -> b_1\na_2 -> b_2\n```\n</details>"
    assert listed_pairs(body) == {"a_1": "b_1", "a_2": "b_2"}
    base = {"retired": {"old": {"replaced_by": "x"}}}
    head = {"retired": {"old": {"replaced_by": "y"}, "a_1": {"replaced_by": "b_1"}}}
    assert new_pairs(base, head) == {"a_1": "b_1"}


def test_expected_paths_cover_correction_mode():
    args = ["--file", "new.json", "--previous-file", "old.json", "--audit", "docs/audits/x.json",
            "--ref", "r", "--source", "s"]
    assert expected_paths(args) == {"contracts/retired_ids.json", "contracts/compiled_id_baseline.json",
                                    "filaments/new.json", "filaments/old.json", "docs/audits/x.json"}


def test_listed_pairs_accepts_helper_indentation_and_crlf():
    assert listed_pairs("  old -> new  \r\n  next -> final\r\n") == {"old": "new", "next": "final"}


@pytest.mark.parametrize("body", ["old -> one\nold -> two", "old -> one\nold -> one"])
def test_listed_pairs_rejects_duplicate_old_ids(body):
    with pytest.raises(RestackError, match="duplicate"):
        listed_pairs(body)


@pytest.mark.parametrize("url", [
    "https://github.com/owner/community.git",
    "git@github.com:owner/community.git",
    "ssh://git@github.com/owner/community",
])
def test_pr_lookup_uses_origin_even_when_gh_defaults_to_upstream(monkeypatch, url):
    def command(cmd, cwd):
        if cmd[:3] == ["git", "remote", "get-url"]:
            return SimpleNamespace(stdout=url + "\n")
        if cmd[:3] == ["gh", "pr", "view"]:
            community = "-R" in cmd and cmd[cmd.index("-R") + 1] == "owner/community"
            return SimpleNamespace(stdout='{"title":"rename"}' if community else '{"title":"unrelated"}')
        pytest.fail(str(cmd))

    monkeypatch.setattr(cli, "run", command)
    assert cli.pr_info(106, None)["title"] == "rename"


@pytest.mark.parametrize("options, pairs, error", [
    (["--base", "HEAD~1"], "old -> new", "--base"),
    (["--regen", "other"], "old -> new", "--regen"),
    ([], "", "mapping"),
    ([], "| old | new |", "mapping"),
    (["--repo", "owner/upstream"], "old -> new", "origin"),
    (["--base", "origin/main"], "old -> new", "--base"),
])
def test_push_stops_before_replay_on_unverified_inputs(monkeypatch, capsys, options, pairs, error):
    def command(cmd, cwd):
        if cmd[:3] == ["git", "remote", "get-url"]:
            return SimpleNamespace(stdout="https://github.com/owner/community.git\n")
        if cmd[:2] == ["git", "fetch"]:
            return SimpleNamespace(stdout="")
        if cmd[:3] == ["gh", "pr", "view"]:
            return SimpleNamespace(stdout=json.dumps({
                "body": regen_line(ARGS) + "\n" + pairs, "state": "OPEN", "isCrossRepository": False,
                "headRefName": "rename", "baseRefName": "main",
            }))
        pytest.fail(f"unexpected command: {cmd}")

    monkeypatch.setattr(cli, "run", command)
    assert cli.main(["106", "--push", *options]) == 1
    assert error in capsys.readouterr().err


@pytest.mark.parametrize("extra", [
    ["--file", "other.json"],
    ["--manufacturer-rename", "Old", "New", "--audit", "docs/audits/rename.json"],
])
def test_push_only_replays_single_file_renames(monkeypatch, extra):
    pr = {"body": "old -> new", "state": "OPEN", "isCrossRepository": False,
          "headRefName": "rename", "baseRefName": "main"}
    monkeypatch.setattr(cli, "run", lambda *args: pytest.fail("unexpected worktree creation"))
    with pytest.raises(RestackError, match="single"):
        cli.restack(pr, "origin/main", [*ARGS, *extra], push=True)
