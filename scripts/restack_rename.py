#!/usr/bin/env python3
"""Rebuild a rename-migration PR on the latest ``origin/main``.

Rename PRs that are opened from the same ``main`` conflict once one of them is
merged, because each adds retirements to ``contracts/retired_ids.json`` and
rewrites the baseline. Copying either side of such a conflict is unsafe, so this
tool regenerates the migration instead:

1. read the single ``regen:`` line from the PR description (the line
   ``scripts/rename_migration.py --apply`` prints);
2. replay it in a clean temporary worktree of the base commit;
3. check the result with ``rename_migration.py --verify``, the README snapshot
   and the formatter, and that only the expected files changed;
4. compare the new old -> new ID pairs with the pairs listed in the PR
   description (required for a push);
5. commit with the PR title and, only with ``--push``, force-push the PR branch
   with a lease on the head it read.

Without ``--push`` nothing outside the temporary worktree changes.

    python scripts/restack_rename.py 106                  # dry run on origin/main
    python scripts/restack_rename.py 106 --push           # rebuild and update the PR
    python scripts/restack_rename.py 106 --base <sha> --regen "python scripts/rename_migration.py ..."
"""

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HELPER = "scripts/rename_migration.py"
REGISTRY = "contracts/retired_ids.json"
BASELINE = "contracts/compiled_id_baseline.json"
# Flags a regen line may carry; everything that selects the base or the mode is set here.
VALUE_FLAGS = {
    "--file": 1, "--previous-file": 1, "--manufacturer-rename": 2, "--audit": 1, "--rename": 3,
    "--reclassify": 4, "--upstream": 2, "--keep": 2, "--ref": 1, "--source": 1,
}
REGEN_RE = re.compile(r"^[ \t]*`?regen:[ \t]*(\S.*?)`?[ \t]*$", re.M)
PAIR_RE = re.compile(r"^[ \t]*(\S+)[ \t]+->[ \t]+(\S+)[ \t]*\r?$", re.M)


class RestackError(Exception):
    pass


def parse_regen_line(body):
    """Return the helper arguments of the single ``regen:`` line in ``body``."""
    lines = REGEN_RE.findall(body or "")
    if len(lines) != 1:
        raise RestackError(f"expected exactly one 'regen:' line in the PR description, found {len(lines)}")
    return parse_regen_command(lines[0].strip("`").strip())


def parse_regen_command(command):
    try:
        words = shlex.split(command)
    except ValueError as exc:
        raise RestackError(f"cannot parse regen line: {exc}") from exc
    if len(words) < 2 or Path(words[0]).name not in {"python", "python3", "python.exe"} or words[1] != HELPER:
        raise RestackError(f"regen line must start with 'python {HELPER}'")
    args, i, saw_apply = [], 2, False
    while i < len(words):
        flag = words[i]
        if flag == "--apply":
            saw_apply, i = True, i + 1
            continue
        if flag not in VALUE_FLAGS:
            raise RestackError(f"regen line may not use {flag!r}")
        count = VALUE_FLAGS[flag]
        values = words[i + 1:i + 1 + count]
        if len(values) != count or any(value.startswith("--") for value in values):
            raise RestackError(f"{flag} needs {count} value(s)")
        args += [flag, *values]
        i += 1 + count
    if not saw_apply:
        raise RestackError("regen line must include --apply")
    for required in ("--file", "--ref", "--source"):
        if required not in args:
            raise RestackError(f"regen line is missing {required}")
    return args


def listed_pairs(body):
    pairs = {}
    for old, new in PAIR_RE.findall(body or ""):
        if old in pairs:
            raise RestackError(f"duplicate mapping for {old}")
        pairs[old] = new
    return pairs


def expected_paths(args):
    """Paths a replay of ``args`` may touch."""
    def values(flag):
        return [args[i + 1] for i, word in enumerate(args) if word == flag]
    paths = {REGISTRY, BASELINE, *(f"filaments/{name}" for name in values("--file") + values("--previous-file"))}
    paths.update(values("--audit"))
    return paths


def new_pairs(base_registry, registry):
    base = base_registry["retired"]
    return {old: entry["replaced_by"] for old, entry in registry["retired"].items() if old not in base}


def run(cmd, cwd, check=True):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if check and result.returncode:
        raise RestackError(f"{' '.join(cmd[:3])} ... failed:\n{result.stdout}{result.stderr}".rstrip())
    return result


def origin_repo(*, push=False):
    """gh may otherwise select the parent repository of this fork."""
    cmd = ["git", "remote", "get-url"]
    if push:
        cmd += ["--push", "--all"]
    url = run([*cmd, "origin"], ROOT).stdout.strip()
    match = re.fullmatch(r"(?:https://github\.com/|ssh://git@github\.com/|git@github\.com:)"
                         r"([\w.-]+/[\w.-]+?)(?:\.git)?/?", url, re.I)
    if not match:
        raise RestackError("expected a single GitHub repository for origin")
    return match[1]


def pr_info(number, repo):
    cmd = ["gh", "pr", "view", str(number), "-R", repo or origin_repo(), "--json",
           "body,title,state,baseRefName,headRefName,headRefOid,isCrossRepository"]
    return json.loads(run(cmd, ROOT).stdout)


def restack(pr, base, args, push, keep_worktree=False, log=print):
    expected = expected_paths(args)
    approved = listed_pairs(pr["body"])
    if push:
        if args.count("--file") != 1 or len(expected) != 3:
            raise RestackError("--push requires a single filament file plus the registry and baseline")
        if not approved:
            raise RestackError("--push requires the old -> new ID mappings in the PR description")
        if (pr["state"] != "OPEN" or pr["isCrossRepository"] or
                pr["baseRefName"] != "main" or pr["headRefName"] == "main"):
            raise RestackError("--push needs an open same-repository PR targeting main")
    worktree = Path(tempfile.mkdtemp(prefix="restack-"))
    worktree.rmdir()
    run(["git", "worktree", "add", "--quiet", "--detach", str(worktree), base], ROOT)
    try:
        base_sha = run(["git", "rev-parse", "HEAD"], worktree).stdout.strip()
        base_registry = json.loads((worktree / REGISTRY).read_text(encoding="utf-8"))
        log(f"replaying on {base_sha[:12]}: python {HELPER} {shlex.join(args)} --apply")
        run([sys.executable, HELPER, *args, "--apply"], worktree)
        run([sys.executable, HELPER, "--verify", "--base-ref", base_sha], worktree)
        run([sys.executable, "scripts/readme_snapshot.py", "--check"], worktree)
        run([sys.executable, "scripts/format_filaments.py", "--check"], worktree)
        run(["git", "add", "--all"], worktree)
        changed = set(run(["git", "diff", "--cached", "--name-only", "-z", "--no-renames"],
                          worktree).stdout.rstrip("\0").split("\0"))
        if changed != expected:
            raise RestackError(f"unexpected changed files: {sorted(changed)}")
        pairs = new_pairs(base_registry, json.loads((worktree / REGISTRY).read_text(encoding="utf-8")))
        if approved and pairs != approved:
            missing, extra = sorted(set(approved) - set(pairs)), sorted(set(pairs) - set(approved))
            changed_targets = sorted(old for old in set(pairs) & set(approved) if pairs[old] != approved[old])
            raise RestackError(f"pairs differ from the PR description: missing {missing[:5]}, "
                               f"extra {extra[:5]}, different targets {changed_targets[:5]}")
        log(f"{len(pairs)} old -> new pair(s)" + (", matching the PR description" if approved else
                                                  " (the PR description lists none to compare)"))
        run(["git", "commit", "--quiet", "-m", pr["title"]], worktree)
        head = run(["git", "rev-parse", "HEAD"], worktree).stdout.strip()
        if not push:
            log(f"dry run: built {head[:12]} in {worktree if keep_worktree else 'a temporary worktree'}; "
                "nothing pushed")
            return head
        branch = pr["headRefName"]
        run(["git", "push", "--quiet", f"--force-with-lease=refs/heads/{branch}:{pr['headRefOid']}",
             "origin", f"HEAD:refs/heads/{branch}"], worktree)
        log(f"pushed {head[:12]} to {branch} (was {pr['headRefOid'][:12]})")
        return head
    finally:
        if not keep_worktree:
            run(["git", "worktree", "remove", "--force", str(worktree)], ROOT, check=False)
            shutil.rmtree(worktree, ignore_errors=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pr", type=int, help="pull request number")
    parser.add_argument("--repo", help="OWNER/NAME for gh (default: origin)")
    parser.add_argument("--base",
                        help="commit to rebuild on (default origin/main, fetched first)")
    parser.add_argument("--regen", help="use this regen command instead of the one in the PR description")
    parser.add_argument("--push", action="store_true", help="force-push the rebuilt commit to the PR branch")
    parser.add_argument("--keep-worktree", action="store_true", help="keep the temporary worktree for inspection")
    opts = parser.parse_args(argv)
    try:
        if opts.push:
            if opts.base is not None or opts.regen is not None:
                raise RestackError("--base and --regen are for dry runs only")
            origin = origin_repo().lower()
            if origin_repo(push=True).lower() != origin or (opts.repo or origin).lower() != origin:
                raise RestackError("--push requires the same repository for PR lookup and origin fetch/push")
        base = opts.base or "origin/main"
        if base == "origin/main":
            run(["git", "fetch", "--quiet", "origin", "main:refs/remotes/origin/main"], ROOT)
        pr = pr_info(opts.pr, opts.repo)
        args = parse_regen_command(opts.regen) if opts.regen else parse_regen_line(pr["body"])
        restack(pr, base, args, opts.push, opts.keep_worktree)
    except RestackError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
