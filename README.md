# SpoolmanDB Community

[![Build](https://github.com/Icezaza2543/SpoolmanDB-Community/actions/workflows/build.yml/badge.svg)](https://github.com/Icezaza2543/SpoolmanDB-Community/actions/workflows/build.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-2ea44f.svg)](CONTRIBUTING.md)

An independent, community-maintained filament catalog that complements [Donkie/SpoolmanDB](https://github.com/Donkie/SpoolmanDB). Browse colors and materials, inspect technical documents, and use the published database with [Spoolman](https://github.com/Donkie/Spoolman).

[**Open the Explorer →**](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer) · [Missing spool weights](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?tare=missing) · [Contribute data](CONTRIBUTING.md) · [Compatibility](docs/UPSTREAM_COMPATIBILITY.md) · [Data policy](POLICY.md)

## Use with Spoolman

1. Browse the [catalog](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer) and check the product and packaging you need.
2. Set this environment variable in your Spoolman server configuration (for Docker Compose, under your existing service's `environment`):

   ```yaml
   EXTERNAL_DB_URL: https://icezaza2543.github.io/SpoolmanDB-Community/
   ```

3. Restart/recreate your Spoolman service with that configuration, then use its external filament picker. The URL is the **directory**, including the trailing slash; Spoolman requests the JSON files beneath it.

The Explorer's copy button only copies the URL. It cannot configure or access your Spoolman server. See [Spoolman's configuration example](https://github.com/Donkie/Spoolman/blob/master/.env.example) for sync settings.

## Explore the catalog

![Explorer showing Sunlu PETG 2.0 variants](docs/assets/explorer/after-desktop.png)

- Browse responsive product cards or switch to a comparison table; open details with the keyboard.
- Share a filtered search or link to an individual variant.
- Search by manufacturer, material, color, product code, EAN or public ID.
- Compare diameter, net weight and packaging; missing values remain visible.
- Follow available TDS/SDS references and inspect the source schemas.
- Use Analytics for catalog coverage and Contributor Tools to find the right source file.

Data completeness describes which fields are present. It does **not** certify a product, measurement or printing profile.

## Data you can review

[Daily sync](docs/donkie-sync.md) compares merged Donkie data with Community. Each import goes through a pull request and CI. The [latest import report](docs/audits/upstream-2026-12-26.md) lists changes and items held for review. <!-- donkie-audit -->

The [30 December package review](docs/audits/package-review-2026-12-30.md) covers barcode corrections, verified refills and the three Donkie decisions. Print With Smile codes 431–433 identify **ASA** refills. The historical PLA IDs remain available without these codes.

The [spool weight and EAN follow-up](docs/audits/followup-2026-12-30.md) covers 593 additional weights, 92 products supplied without spools and all 86 remaining shared EANs. When a barcode matches several packages, Explorer flags the ambiguity. Check the net weight, diameter and reel on your own package.

Earlier reports include the [first 30 December weight review](docs/audits/spool-weights-2026-12-30.md), [28 December evidence](docs/audits/spool-weights-2026-12-28.md) and [refill decisions](docs/audits/refill-2026-12-28.md).

We prefer manufacturer product pages, technical documents and recorded measurements. Unknown density, colors, identifiers and spool tare must not be invented. A catalog entry is reference data; check the exact package and manufacturer's current guidance.

Historical public IDs are protected by a baseline gate. Community extensions include document links, product identifiers and refill metadata. Some fields are supported by upstream SpoolmanDB but are not consumed by the Spoolman application. [Read the field compatibility matrix](docs/UPSTREAM_COMPATIBILITY.md).

For integrations that store public IDs, consult the [retired-ID registry](https://icezaza2543.github.io/SpoolmanDB-Community/retired_ids.json). The [Polymaker migration](docs/audits/2026-11-25-polymaker-rename.md) renamed 1,046 IDs without changing materials or packaging. The [AzureFilm pilot](docs/audits/2026-11-23-azurefilm-reclassification.md) was a separate material correction. Spoolman keeps existing local spool data but does not follow these mappings automatically.

## Find a replacement ID

Paste a full retired ID into [Explorer](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer).
For example, [look up the old eSUN PLA-lite Black ID](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?q=esun_pla_pla-liteblack_1000_175_c).
Select **Copy current ID** to update your integration, or follow the displayed ID to share the current variant.
The Explorer lookup does not change your Spoolman server or imported spools.

For bulk updates, download [retired_ids.json](https://icezaza2543.github.io/SpoolmanDB-Community/retired_ids.json)
and read `retired[old_id].replaced_by`. Check the target against the current [catalog](https://icezaza2543.github.io/SpoolmanDB-Community/filaments.json).
The December 13 review compared all 492 Community brands with the merged Donkie catalog.
It changed 224 IDs across 11 brands. Use the [old-to-new CSV](docs/audits/donkie-2026-12-13.csv)
or see the [migration history](docs/migration-history.md) for the matching criteria and the earlier 337 replacements.

The [December product review](docs/audits/catalog-evidence-2026-12-13.md) covers 33 additions,
[package and identifier coverage by brand](docs/audits/brand-coverage-2026-12-13.csv) and the
[133 names kept unchanged](docs/audits/held-decisions-2026-12-13.csv).
In Explorer, search for **Grilon3** or **translucent**. Product details show swatch alpha and transmission distance separately.

The [26 December upstream review](docs/audits/upstream-2026-12-26.md) covers all 16 changed manufacturers,
194 additions and [80 updates to existing spool weights](docs/audits/tare-2026-12-26.csv).
The [Clas Ohlson follow-up](docs/audits/2026-12-28-clasohlson-tare.md) adds two 107 g weights while retaining both public IDs.
The Explorer home page shows live tare coverage excluding refills. Catalog weights can be shared across packaging generations.

## Current snapshot

* **Published records**: 52,428

<!-- readme-snapshot:start -->
Last Donkie import on 2026-12-26 ([`cda62b99`](https://github.com/Donkie/SpoolmanDB/commit/cda62b99cfb0879a21124ab6219365f3e8677879)) · [Pending reviews (0)](https://icezaza2543.github.io/SpoolmanDB-Community/#home?view=reviews)

### Empty spool weights

34,100 of 51,083 non-refill variants have a recorded weight above zero. [Browse all brands](https://icezaza2543.github.io/SpoolmanDB-Community/#home?view=brands) or [view 16,983 missing weights](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?tare=missing) across 424 brands.

| Brands with the most missing weights | Recorded | Missing |
| --- | ---: | ---: |
| [Formfutura](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?manufacturer=Formfutura&tare=missing) | 1,809 | 665 |
| [Print With Smile](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?manufacturer=Print%20With%20Smile&tare=missing) | 247 | 444 |
| [FiloAlfa](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?manufacturer=FiloAlfa&tare=missing) | 483 | 323 |
| [Arianeplast](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?manufacturer=Arianeplast&tare=missing) | 0 | 314 |
| [Amolen](https://icezaza2543.github.io/SpoolmanDB-Community/#explorer?manufacturer=Amolen&tare=missing) | 31 | 274 |

### Catalog totals

| Source | Count |
| --- | ---: |
| Manufacturer source files | 494 |
| Material definitions | 157 |
| Source filament objects | 12,708 |
| Color entries | 38,686 |
| Compiled filament variants | 52,428 |
| Source filaments with country of origin | 9,996 |
| Source filaments with TDS/product links | 5,845 |
| Source filaments with SDS links | 1,909 |
| Manufacturer product code/ID entries | 12,939 |
| EAN/GTIN entries | 2,413 |
| ASEAN manufacturer coverage | 24 brands / 147 source filaments |

Counts in this block are generated from the current repository state. Run `python scripts/readme_snapshot.py --write` after source-data changes. The compiled variant count expands source data across color, diameter, weight, and spool combinations.

### Spool metadata snapshot

| Source weight metadata | Entries |
| --- | ---: |
| `spool_type: plastic` | 9,821 |
| `spool_type: cardboard` | 3,260 |
| `spool_type: metal` | 0 |
| `spool_type: refill` (legacy) | 258 |
| `spool_type: unknow` (legacy) | 26 |
| `spool_type: null` | 0 |
| `spool_type` omitted | 379 |
| Effective refill (`is_refill: true` or legacy `spool_type: refill`) | 328 |
<!-- readme-snapshot:end -->

Source counts include repeated entries when a group is split by package. These splits keep Community-only variants on their existing IDs. They add no new variants, product codes or EANs to the compiled records.

Counts describe repository source data. The live site reflects the latest deployed main commit; a draft branch is not deployed. ASEAN counts use the [curated brand registry](scripts/asean_manufacturers.json), not manufacturing origin.

## Contribute

To [report a missing spool weight](https://github.com/Icezaza2543/SpoolmanDB-Community/issues/new/choose), copy the variant ID from Explorer. Include the filament's net weight, spool material and empty spool weight in grams. Link the manufacturer's specification or describe how you weighed the empty spool.

For other corrections or a focused manufacturer PR, start with [CONTRIBUTING.md](CONTRIBUTING.md). Maintainers can follow the [maintenance guide](docs/maintenance.md).

For local development, use Python 3.11+ and Node.js 22:

```sh
python -m pip install -r requirements-dev.txt
python scripts/compile_filaments.py
python scripts/validate.py --strict
python scripts/compile_id_baseline.py --strict
python -m pytest -q
node tests/test_display_name.cjs
node tests/test_explorer_security.cjs
python scripts/check_spoolman_compat.py --mode stable
python scripts/readme_snapshot.py --check
python -m http.server 8000
```

Open `http://localhost:8000/public/` to preview the Explorer. Do not commit generated `filaments.json`. New, verified identities need safe baseline enrollment as described in the contributor guide.

## Documentation

| Need | Read |
| --- | --- |
| Source fields, schemas, compiler and repository map | [Data reference](docs/data-reference.md) |
| IDs, evidence, packaging and review rules | [Maintenance](docs/maintenance.md) |
| Native fields, extensions and contract checks | [Upstream compatibility](docs/UPSTREAM_COMPATIBILITY.md) |
| Accepted imports and deferred conflicts | [Reconciliation audit](docs/audits/2026-10-30-reconciliation.md) |
| Requested manufacturer identities and evidence gaps | [Manufacturer coverage](docs/audits/2026-10-30-manufacturer-coverage.md) |
| Discovery, contributions and experimental Orca integration | [Roadmap](docs/roadmap.md) |
| Tests, browser checks and review limitations | [Quality report](docs/audits/2026-10-30-quality.md) |
| Missing evidence and reopening conditions | [Coverage backlog](docs/coverage-backlog.md) |
| Earlier owner-approved duplicate migrations | [Migration history](docs/migration-history.md) |

Published resources: [filaments.json](https://icezaza2543.github.io/SpoolmanDB-Community/filaments.json) · [materials.json](https://icezaza2543.github.io/SpoolmanDB-Community/materials.json) · [compiled schema](https://icezaza2543.github.io/SpoolmanDB-Community/filaments.compiled.schema.json).

## Thanks to upstream

Thank you to [Donkie](https://github.com/Donkie) for creating and maintaining Spoolman and SpoolmanDB, and to everyone who contributes data and reviews. We appreciate the collaboration on [Inslogic #297](https://github.com/Donkie/SpoolmanDB/pull/297), [country-of-origin support #283](https://github.com/Donkie/SpoolmanDB/pull/283), and the discussion of [material classification #309](https://github.com/Donkie/SpoolmanDB/issues/309).

This project supports that work through focused, evidence-backed contributions. It is independently maintained and does not claim official status or endorsement.

## License and policies

[MIT license](LICENSE), preserved from upstream. [Terms](TERMS.md) and [data/privacy policy](POLICY.md) explain hosted resources and contribution expectations.
