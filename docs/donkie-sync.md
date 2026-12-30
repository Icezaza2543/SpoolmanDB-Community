# Donkie catalog sync

The daily job compares [Donkie main](https://github.com/Donkie/SpoolmanDB/tree/main/filaments)
with its previous import and the current Community catalog. The initial checkpoint is the
[26 December review](audits/upstream-2026-12-26.md). See
[upstream_status.json](../contracts/upstream_status.json) for the `synced_through` revision.

## What gets published

* Only merged filament JSON from Donkie main is read. No upstream code is run.
* A new, unambiguous variant gets its own source entry for the exact color, weight and diameter.
  New materials and uncertain package matches need review.
* For existing IDs, changes to supported properties such as empty spool weight, color,
  density, temperatures and document URLs can fill a blank or update the previous upstream value.
  Every variant affected by a shared field must agree. Local additions and public IDs are preserved.
* For different IDs, a unique SKU, valid GTIN or an item number such as `38-7986-9` can
  fill an empty spool weight. Brand, normalized product label, material, swatch, finish,
  weight, diameter and spool material must agree. Refills, reused codes, retired IDs,
  conflicting data and ambiguous packages require review. Where only selected colors match
  a single package, the importer separates those colors and compares every compiled field.
  See the [Clas Ohlson example](audits/2026-12-28-clasohlson-tare.md).
* Named manufacturer colors can supply missing HEX and translucency values. Explicit
  color-level values win. An unsupported shared definition stops the batch for review.
  No RAL conversions are inferred. This adapter reads only merged main data.
* Deletions, ID migrations, conflicting values and unsupported changes stay out of the patch.
  The job reports these under `held`. With only held changes the checkpoint stays put and no PR opens.
  A mixed batch publishes only safe rows. The merged [audit](audits/) records all decisions.
  The [review queue](../contracts/donkie_pending.json) retains unresolved upstream IDs.
  See the [December decisions](audits/package-review-2026-12-30.md#donkie-review) for the initial three cases. Subsequent changes to a held ID
  require review. Resolve each entry in a reviewed PR by checking the source commit,
  documenting the decision and removing its key from `items`. Refresh the README snapshot.
  For an exclusively held batch, the unchanged checkpoint keeps it in the next comparison.
  Its IDs are available in the preview artifact until a safe import records them in Git.
* Each import updates the ID baseline, README counts and the latest report links in README and Explorer.
  After merge, the main build compiles the catalog and publishes the site to GitHub Pages.

## Cloud preview

[Donkie preview](https://github.com/Icezaza2543/SpoolmanDB-Community/actions/workflows/donkie-preview.yml)
checks merged data daily at 00:43 UTC (07:43 in Bangkok) and can be started manually on main.
It has read-only repository permissions and runs in a disposable checkout without persisted
credentials. The summary shows the counts and the JSON artifact retains decisions for 30 days.
The preview and publisher independently compare both repositories. The publisher never trusts an
artifact as an instruction to merge. Only the local job opens PRs and publishes changes.

## Run or troubleshoot

The maintainer's local Codex job runs daily at 08:15 Bangkok time. It needs an awake machine,
Codex, Python 3.11+, Git with commit identity, project dependencies and an authenticated
GitHub CLI with push, PR, merge and Actions read access. The schedule is local to the maintainer.
Cloning this repository does not enable a schedule.

```sh
python -X utf8 scripts/run_donkie_sync.py
python -X utf8 scripts/run_donkie_sync.py --publish
```

The first command previews in a disposable clone of Community main. The second also publishes.
No catalog changes means no PR. For a new batch the runner creates a draft, waits for validation,
compilation, Spoolman compatibility, CodeQL and other reported checks, then marks it ready and
checks again before squash merge. Only the PR's skipped Pages deployment is expected.
It verifies the main deployment after merge. A failed deployment needs attention even when the PR merged.

A changed base or upstream revision, changed branch contents, review block, conflict, missing check
or CI failure stops the run. Inspect the log and PR. A retry can reuse an open PR for the same pair
of revisions only if the regenerated tree still matches. The runner never force-pushes or overrides
branch rules. Resolve obsolete drafts manually if the base changes during CI.
