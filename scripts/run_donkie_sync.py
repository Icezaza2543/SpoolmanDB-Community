"""Daily Donkie sync. Preview by default, publish only with --publish."""
import argparse
from datetime import date, datetime, timezone
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.sync_donkie import PENDING, ROOT, git, load, prepare

REPO = "Icezaza2543/SpoolmanDB-Community"
UPSTREAM = "https://github.com/Donkie/SpoolmanDB.git"
ORIGIN = "https://github.com/" + REPO + ".git"
PR_FIELDS = ("state,isDraft,headRepository,headRefName,baseRefName,headRefOid,"
             "baseRefOid,author,mergeable,reviewDecision,mergeCommit")


def gh(*args):
    return subprocess.check_output(["gh", *args], cwd=ROOT, encoding="utf-8").strip()


def view(number):
    return json.loads(gh("pr", "view", number, "-R", REPO, "--json", PR_FIELDS))


def check_pr(pr, branch, base, head, user):
    if not (pr["state"] == "OPEN" and pr["author"]["login"] == user
            and (pr.get("headRepository") or {}).get("nameWithOwner") == REPO
            and pr["baseRefName"] == "main" and pr["headRefName"] == branch
            and pr["baseRefOid"] == base and pr["headRefOid"] == head
            and pr["reviewDecision"] not in ("CHANGES_REQUESTED", "REVIEW_REQUIRED")
            and pr["mergeable"] != "CONFLICTING"):
        raise RuntimeError("PR changed, blocked or awaiting human review")


def passing(checks):
    required = {("Build", name) for name in ("validate", "compile", "spoolman-canary")}
    required.add(("", "CodeQL"))
    for check in checks:
        key = (check["workflow"], check["name"])
        if check["bucket"] == "skipping" and key == ("Build", "deploy"):
            continue
        if check["bucket"] in ("fail", "cancel"):
            raise RuntimeError("CI failed: " + check["name"])
        if check["bucket"] != "pass":
            return False
        required.discard(key)
    return not required


def checks(number):
    result = subprocess.run(["gh", "pr", "checks", number, "-R", REPO,
                             "--json", "name,bucket,workflow"], cwd=ROOT,
                            text=True, encoding="utf-8", capture_output=True)
    if result.returncode not in (0, 8) and "no checks reported" not in result.stderr:
        raise RuntimeError(result.stderr or "PR check failed")
    return json.loads(result.stdout or "[]")


def wait_for_build(sha):
    for _ in range(60):
        runs = json.loads(gh("run", "list", "-R", REPO, "--workflow", "build.yml",
                             "--event", "push", "--commit", sha, "--json", "databaseId"))
        if runs:
            run = str(runs[0]["databaseId"])
            subprocess.run(["gh", "run", "watch", run, "-R", REPO, "--compact",
                            "--interval", "30", "--exit-status"], timeout=1800, check=True)
            jobs = json.loads(gh("run", "view", run, "-R", REPO, "--json", "jobs"))["jobs"]
            if not any(j["name"] == "deploy" and j["conclusion"] == "success" for j in jobs):
                raise RuntimeError("Pages deployment did not complete")
            return
        time.sleep(10)
    raise TimeoutError("No main build after merge")


def sync_branch(base, tip):
    return f"codex/donkie-{tip[:12]}-{base[:12]}"


def prior_import_date(base, tip):
    # Reproduce the original date when a previously opened PR resumes on another day.
    ref = "refs/heads/" + sync_branch(base, tip)
    if not git("ls-remote", ORIGIN, ref):
        return None
    git("fetch", "--no-tags", "origin", ref)
    status = json.loads(git("show", "FETCH_HEAD:contracts/upstream_status.json"))
    tracker = status["upstreams"]["spoolmandb_upstream"]
    day = date.fromisoformat(tracker["last_import_date"])
    if tracker["synced_through"] != tip or day > datetime.now(timezone.utc).date():
        raise ValueError("Unexpected sync branch metadata")
    # publish() still requires the entire regenerated Git tree to match.
    return day.isoformat()


def publish(report):
    base, tip = report["community"], report["upstream"]
    branch = sync_branch(base, tip)
    user = gh("api", "user", "--jq", ".login")

    def fresh():
        if (git("ls-remote", ORIGIN, "refs/heads/main").split()[0] != base or
                git("ls-remote", UPSTREAM, "refs/heads/main").split()[0] != tip):
            raise RuntimeError("Community or Donkie advanced. Recalculate on the next run.")

    fresh()
    prs = json.loads(gh("pr", "list", "-R", REPO, "--head", branch,
                        "--state", "all", "--json", "number,state"))
    remote = git("ls-remote", ORIGIN, "refs/heads/" + branch)
    if remote:
        head = remote.split()[0]
        git("fetch", "--no-tags", "origin", "refs/heads/" + branch)
        if git("rev-parse", "FETCH_HEAD^{tree}") != git("rev-parse", "HEAD^{tree}") or \
                git("rev-parse", "FETCH_HEAD") != head:
            raise RuntimeError("Remote branch differs from regenerated tree")
    elif prs:
        raise RuntimeError("Prior PR has no branch. Do not reopen it automatically.")
    else:
        head = git("rev-parse", "HEAD")
        git("push", "origin", "HEAD:refs/heads/" + branch)
    if prs:
        if len(prs) != 1 or prs[0]["state"] != "OPEN":
            raise RuntimeError("Do not reuse a closed or ambiguous sync PR")
        number = str(prs[0]["number"])
    else:
        body = (f"Upstream [comparison](https://github.com/Donkie/SpoolmanDB/compare/"
                f"{report['previous']}...{tip}). Added {len(report['added'])}, "
                f"updated {len(report['updated'])}, held {len(report['held'])}. "
                f"[Decisions](https://github.com/{REPO}/blob/{head}/docs/audits/donkie-{tip}.json). "
                "No public ID deletions or renames.")
        url = gh("pr", "create", "-R", REPO, "--base", "main", "--head", branch,
                 "--draft", "--title", "Sync Donkie main " + tip[:12], "--body", body)
        number = url.splitlines()[-1].rsplit("/", 1)[-1]
    print(f"https://github.com/{REPO}/pull/{number}", flush=True)
    for _ in range(90):
        pr = view(number)
        check_pr(pr, branch, base, head, user)
        if pr["mergeable"] == "MERGEABLE" and passing(checks(number)):
            fresh()
            if pr["isDraft"]:
                gh("pr", "ready", number, "-R", REPO)
            else:
                # GitHub enforces the expected head atomically at merge time.
                final = view(number)
                check_pr(final, branch, base, head, user)
                if final["isDraft"] or final["mergeable"] != "MERGEABLE" or not passing(checks(number)):
                    raise RuntimeError("PR readiness or checks changed")
                fresh()
                gh("pr", "merge", number, "-R", REPO, "--squash", "--match-head-commit", head)
                merged = view(number)
                if merged["state"] != "MERGED":
                    raise RuntimeError("Merge not confirmed")
                wait_for_build(merged["mergeCommit"]["oid"])
                return
        time.sleep(20)
    raise TimeoutError("CI is missing, pending or blocked. PR left open.")


def run(publish_changes):
    base = git("rev-parse", "HEAD")
    tracker = load("contracts/upstream_status.json")["upstreams"]["spoolmandb_upstream"]
    tip = git("ls-remote", UPSTREAM, "refs/heads/main").split()[0]
    if not re.fullmatch(r"[a-f0-9]{40}", tip):
        raise ValueError("Invalid Donkie main revision")
    if tip == tracker["synced_through"]:
        print("Already synchronized:", tip)
        return dict(community=base, previous=tip, upstream=tip, added=[], updated=[], held={},
                    matched_products={}, held_brands={}, pending_count=len(load(PENDING)["items"]))
    git("fetch", "--no-tags", UPSTREAM, "refs/heads/main")
    if git("rev-parse", "FETCH_HEAD") != tip:
        raise RuntimeError("Donkie advanced during fetch")
    day = prior_import_date(base, tip) if publish_changes else None
    report = prepare(base, tip, import_date=day)
    if publish_changes or os.environ.get("GITHUB_ACTIONS") != "true":
        print(json.dumps(report, ensure_ascii=False), flush=True)
    if publish_changes and (report["added"] or report["updated"]):
        publish(report)
    if publish_changes and report["held"]:
        raise SystemExit("Review held changes in the report above.")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true")
    options = parser.parse_args()
    os.environ.update(GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", PYTHONUTF8="1")
    # Ignore any checkout being edited. Use only Community main for the runner.
    with tempfile.TemporaryDirectory(prefix="donkie-") as tmp:
        checkout = Path(tmp) / "community"
        subprocess.run(["git", "clone", "-q", "--no-tags", "--single-branch",
                        "--branch", "main", "--depth=1", ORIGIN, str(checkout)], check=True)
        subprocess.run([sys.executable, "-X", "utf8", "-c",
                        "from scripts.run_donkie_sync import run; run(" + str(options.publish) + ")"],
                       cwd=checkout, check=True)
