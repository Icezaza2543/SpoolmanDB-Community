import pytest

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
