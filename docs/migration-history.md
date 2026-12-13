# Catalog ID migration history

Archived from the README on 2026-10-30. These record prior approved campaigns, not authorization for new migrations.

[Maintenance rules](maintenance.md) · [Backlog](coverage-backlog.md)

## Maintenance stance

Owner-approved duplicate and rename migrations are recorded in the [retired-ID registry](../contracts/retired_ids.json) (`reason: "duplicate"`, `"rename"` or `"reclassification"`). The tooling retires no data automatically. Each approved true-duplicate migration intentionally removes its listed IDs from the catalog: existing Spoolman spools keep their local imported data, but Spoolman does not read the registry, redirect old catalog lookups or migrate stored external IDs. Other consumers must apply the old-to-survivor mapping themselves. See the [review, ID-safety and exact-reinstatement rules](maintenance.md#4-public-id-immutability-rule).

### Current duplicate campaign status

The campaign **closed on 2026-10-05** with **2,022 registered retirements** and **51,412 catalog records**. The owner resolved all 180 final decision-sheet groups: 179 merged, and OV083 (Overture TPU Gray/Grey) retained as a confirmed non-duplicate. The owner-pending list is empty; the full-catalog audit reports **0 unresolved groups**.

CI rejects unresolved candidates under the documented duplicate-matching rules. The only current exemption is the exact OV083 membership in `not_duplicates.json`; detection does not prove that every physically equivalent product is identifiable. See [the campaign closure](audits/2026-10-04-duplicate-campaign-final.md#closure-2026-10-05) and [the remaining future-work backlog](audits/duplicate-backlog.md). The brand sections below retain their original migration checkpoints.

### Verified Donkie variant names (2026-12-13)

[All 224 replacements](audits/donkie-2026-12-13.csv) · [492-brand comparison](audits/brands-2026-12-13.csv) · [133 held candidates](audits/held-2026-12-13.csv)

Compared [Community 67582ec4](https://github.com/Icezaza2543/SpoolmanDB-Community/commit/67582ec46e3baba68d479659d8d44b548094b7fa) with [Donkie 8e391c16](https://github.com/Donkie/SpoolmanDB/tree/8e391c16be4bfde29dfc184e2f0b9a8d154ab550/filaments).
The starting catalogs contained 52,177 and 10,058 variants respectively. They shared 5,543 exact IDs before the review and 5,767 after it. Each replacement uses the **exact Donkie name and ID**. Existing Spoolman spools keep their imported data. Update stored catalog IDs manually or use the [registry](https://icezaza2543.github.io/SpoolmanDB-Community/retired_ids.json).

| Manufacturer | New IDs | Examples |
| --- | ---: | --- |
| eSUN | 100 | PLA+, PLA Wood, PETG Basic and Luminous |
| VOXELPLA | 28 | PLA and PETG |
| Siddament | 27 | ABS |
| R3D | 16 | PETG and PLA Basic |
| Tinmorry | 15 | PLA |
| Protopasta | 12 | Matte Fiber and Translucent |
| Sunlu | 11 | ASA, ABS FR, High Speed and Matte |
| Snapmaker | 8 | Translucent PETG |
| Extrudr | 3 | PLA HS |
| Overture | 3 | Rock White, Rock Rainbow and Matte Light Grey |
| Prusament | 1 | ASA |
| **Total** | **224** | **52,177 variants after migration** |

**How to read the files.** The brand comparison counts a manufacturer match only when the labels agree ignoring case. This covers 84 Community brands. The other 408 brands (24,751 variants) retain their IDs. The `unchanged_other` column counts variants outside both the original exact-ID overlap and this migration. It does not assert that a product is absent upstream.

**Evidence.** Each match preserves manufacturer, material, net weight, diameter, spool type, refill status and the exact color value or ordered color list, ignoring hex case. Candidates had to match a single available target with the same product line and color. The 203 ordinary line changes include eight Snapmaker PETG colors where Donkie includes Translucent in the color label. One Overture spelling changed from Light gray to Light Grey with the same hex, finish, density, temperatures and package.

Twenty more pairs were traced to the [pre-cleanup catalog](https://github.com/Donkie/SpoolmanDB/tree/2b1f1186/filaments) and the merged changes for [eSUN](https://github.com/Donkie/SpoolmanDB/pull/522), [Overture](https://github.com/Donkie/SpoolmanDB/pull/526) and [Protopasta](https://github.com/Donkie/SpoolmanDB/pull/523). Their source colors already carried the full product line. Exact keys are in the [eSUN](audits/2026-12-13-esun-repeated-line.json), [Overture](audits/2026-12-13-overture-repeated-line.json) and [Protopasta](audits/2026-12-13-protopasta-repeated-line.json) audits.

**Boundaries.** Split mixed groups by package, diameter and color so only the matching variants move. All 51,953 unaffected records are identical to the base. The 224 moved records differ only in name and ID. Four older Overture retirements point directly to the final IDs. The 4,447 retired IDs have live targets.

The eSUN package split repeats ten EANs in source definitions. [The EAN audit](audits/2026-12-13-esun-gtin-split.json) tracks all 60 original assignments and their exact destinations across regular and refill fields. No additional compiled variant acquired any of these EANs.

The held list covers template candidates with a different color value (119) or an occupied or ambiguous target (14). Other unmatched cases include Professional LAB with unspecified upstream packaging versus Community plastic, SMARTFIL Basic without a matching Community Basic line, and Overture Silk Purple with an existing target. No material reclassifications, duplicate merges, unmerged upstream submissions or case-only rekeys are included.

### Upstream naming alignment: 13 rename PRs (2026-12-09)

This batch replaced 337 public IDs one-to-one without changing the catalog count
(52,177) or the underlying products. Each PR describes its exact mappings.

| Manufacturer | Community PRs | Replacements |
| --- | --- | ---: |
| 3DXTECH | [#94 ABS](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/94) | 64 |
| NTH Grillon | [#95 PLA](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/95) | 48 |
| CR3D | [#96 FibCR20 (ABS+GF20)](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/96), [#97 ABS](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/97), [#98 PETG](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/98) | 59 |
| FlashForge | [#99 PLA](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/99), [#100 Pro](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/100), [#101 Starter](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/101) | 91 |
| eSUN | [#102 Basic](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/102), [#103 Matte](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/103), [#104 Silk Magic](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/104), [#105 Silk Mystic](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/105), [#106 lite](https://github.com/Icezaza2543/SpoolmanDB-Community/pull/106) | 75 |
| **Total** | | **337** |

Upstream references: Donkie/SpoolmanDB [#520](https://github.com/Donkie/SpoolmanDB/pull/520),
[#522](https://github.com/Donkie/SpoolmanDB/pull/522), and
[#527](https://github.com/Donkie/SpoolmanDB/pull/527).
Existing imported spools retain their local data. Spoolman does not redirect old
catalog IDs; integrations can look up the old ID's `replaced_by` in the
[published retirement registry](https://icezaza2543.github.io/SpoolmanDB-Community/retired_ids.json).

### Polymaker rename migration (2026-11-25)

This is an **intentional breaking catalog migration**. It applies the upstream Polymaker name cleanup ([Donkie/SpoolmanDB#518](https://github.com/Donkie/SpoolmanDB/pull/518)) to 13 groups. Exactly 1,046 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 52,158 records. Material, package, colour and metadata are unchanged. The nine material changes in #518 are not included. See the [migration record](audits/2026-11-25-polymaker-rename.md) for the full mapping.

### AzureFilm material reclassification (2026-11-23)

This is an **intentional breaking catalog migration** and the first under `reason: "reclassification"` ([#86](https://github.com/Icezaza2543/SpoolmanDB-Community/issues/86)). It moves 5 AzureFilm groups from a generic material code to a more specific one (TPU → TPU-85A / TPU-98A, PC → PC+ABS, CF → PAHT-CF / PET-CF), prompted by [Donkie/SpoolmanDB#515](https://github.com/Donkie/SpoolmanDB/pull/515). Exactly 21 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,446 records. Each mapping has product-specific evidence. See the [migration record](audits/2026-11-23-azurefilm-reclassification.md) for the evidence and the full mapping.

### Ambrosia rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Ambrosia name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 1 group. Exactly 6 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-ambrosia-rename.md) for the full mapping.

### Prusament rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Prusament name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 1 group. Exactly 1 ID is retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-prusament-rename.md) for the full mapping.

### QIDI Tech rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream QIDI Tech name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 1 group. Exactly 7 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. The material change is not included. See the [migration record](audits/2026-11-20-qiditech-rename.md) for the full mapping.

### Formfutura rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Formfutura name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 1 group. Exactly 350 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-formfutura-rename.md) for the full mapping.

### Creality rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Creality name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 3 groups. Exactly 13 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-creality-rename.md) for the full mapping.

### ELEGOO rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream ELEGOO name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 3 groups. Exactly 48 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. 12 earlier retirements are re-pointed to the final IDs. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-elegoo-rename.md) for the full mapping.

### Printed Solid rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Printed Solid name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 2 groups. Exactly 47 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-printedsolid-rename.md) for the full mapping.

### Rosa3D rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Rosa3D name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 1 group. Exactly 41 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-rosa3d-rename.md) for the full mapping.

### Soleyin rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Soleyin name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 1 group. Exactly 17 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-soleyin-rename.md) for the full mapping.

### Sunlu rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It applies the upstream Sunlu name cleanup ([Donkie/SpoolmanDB#527](https://github.com/Donkie/SpoolmanDB/pull/527)) to 1 group. Exactly 12 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-sunlu-rename.md) for the full mapping.

### Overture Easy PLA rename migration (2026-11-20)

This is an **intentional breaking catalog migration**. It aligns Overture Easy PLA with upstream ([Donkie/SpoolmanDB#532](https://github.com/Donkie/SpoolmanDB/pull/532)) by renaming 2 groups. Exactly 28 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. See the [migration record](audits/2026-11-20-overture-easy-rename.md) for the full mapping.

### Overture rename migration (2026-11-19)

This is an **intentional breaking catalog migration**. It applies the upstream Overture name cleanup ([Donkie/SpoolmanDB#526](https://github.com/Donkie/SpoolmanDB/pull/526)) to 55 groups. Exactly 90 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Five earlier duplicate retirements are re-pointed to the final IDs. Material, package, colour and metadata are unchanged. The TPU material change is not included, and three colours whose names upstream also shortened (`Rock White`, `Rock Rainbow`, `Silk Purple`) keep their current IDs. Community keeps the `Light Gray` spelling. See the [migration record](audits/2026-11-19-overture-rename.md) for the full mapping.

### add:north rename migration (2026-11-16)

This is an **intentional breaking catalog migration** and the first rename migration (`reason: "rename"`). It applies the upstream add:north name cleanup ([Donkie/SpoolmanDB#521](https://github.com/Donkie/SpoolmanDB/pull/521)) to 23 groups. Exactly 137 IDs are retired, each replaced by one new ID for the same physical record, so the catalog stays at 51,434 records. Material, package, colour and metadata are unchanged. The 27 add:north groups that exist only in Community are not renamed yet. See the [migration record](audits/2026-11-16-addnorth-rename.md) for the full mapping.

### Kingroon duplicate migration (2026-10-03)

This is an **intentional breaking catalog migration** approved by the owner for [issue #66](https://github.com/Icezaza2543/SpoolmanDB-Community/issues/66). It retires exactly five duplicate records, reducing the compiled catalog from 53,434 to 53,429 records without creating replacement IDs. Each survivor already exists, and its identity and metadata are unchanged.

| Retired public ID | Existing survivor public ID |
| --- | --- |
| `kingroon_pla_kingroonplablack_1000_175_p` | `kingroon_pla_plablack_1000_175_p` |
| `kingroon_petg_kingroonpetgblack_1000_175_p` | `kingroon_petg_petgblack_1000_175_p` |
| `kingroon_petg_kingroonpetggrey_1000_175_p` | `kingroon_petg_petggray_1000_175_p` |
| `kingroon_pla_kingroonplawhite_1000_175_p` | `kingroon_pla_plawhite_1000_175_p` |
| `kingroon_petg_kingroonpetgwhite_1000_175_p` | `kingroon_petg_petgwhite_1000_175_p` |

PETG Basic remains a separate family: all ten of its records are untouched. The unique `Kingroon PLA` Grey, Red and Blue records retain their original IDs and metadata, as do all refill variants. No other brand is included.

The [reviewed decisions and original audit](audits/2026-10-03-kingroon-duplicate-review.json) retain unresolved conflicts: PLA Black/White density 1.23 versus 1.24 g/cm³ and nozzle 190–210 versus 190–230 °C; PETG White HEX `FFFFFF` versus `F5F5F5`. Survivor values are kept. The official PLA Basic page and general filament guide are not yet bound to these historical variants or their production lots, so they do not authorize changing those values. The registry preserves each retired record's exact original baseline key for audit and exact reinstatement.

### Nebula duplicate migration (2026-10-03)

This is an **intentional breaking catalog migration** approved for groups N001–N345. It retires 345 matched OFD `PLA Premium` / `PETG Premium` records, reducing the compiled catalog from 53,429 to 53,084 and Nebula from 1,623 to 1,278 records. The existing `Premium PLA` / `Premium PETG` IDs survive by Rule 3, following Nebula's official `PREMIUM PLA` / `PREMIUM PET-G` product names; Cartesian record counts do not decide the direction. No new IDs are created, and all survivor and unique identities and metadata stay unchanged.

The [complete list of 345 retired IDs and their survivors](audits/2026-10-03-nebula-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-nebula-duplicate-review.json) retain each original baseline key, source record and unresolved conflict. All 773 Nebula SKU/code bindings are preserved. PETG page-versus-TDS ranges and PETG 5kg density/temperature conflicts remain unresolved; survivor values are kept because no matching newer-lot evidence establishes a correction.

All 505 non-matching or otherwise out-of-scope OFD variants remain untouched, including all 2.85mm and Silk records. No other brand is changed. Retired IDs disappear from catalog lookups; existing Spoolman spools keep their local imported data, but Spoolman does not read the registry, redirect those lookups or migrate stored external IDs. Other consumers must apply the old-to-survivor mapping themselves.

### Protopasta duplicate migration (2026-10-03)

This is an **intentional breaking catalog migration** approved for 38 groups. It retires 41 duplicate IDs, reducing the compiled catalog from 53,084 to 53,043 and Protopasta from 889 to 848 records. Existing upstream-preferred IDs survive by Rule 1; no new IDs or changed/rekeyed survivor identities are introduced. Existing Spoolman spools retain their local imported data, but old catalog lookups disappear and Spoolman does not follow the retired-ID registry automatically.

The [complete list of 41 retired IDs and their survivors](audits/2026-10-03-protopasta-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-protopasta-duplicate-review.json) retain exact original baseline keys, source templates, unresolved conflicts and the three approved Simply line/color bindings. All 234 Protopasta SKU/code bindings are preserved. P004/P009/P012/P016 remain deferred and untouched; packaging/spool/tare and all other brands are unchanged.

The owner also approved 19 printing-field corrections on nine PETG survivors using current official product-line evidence, plus eight wrong-document-link corrections on four survivors. P034/P041 use explicitly approved **family-level PETG/PETG-CF7 material-table evidence** (250°C at 12 mm³/s, 80°C plate), not a manufactured min/max range or production-lot claim. Their recycled density stays 1.24 g/cm³ unresolved. Static Dissipative PETG now links matching PETG-ESD TDS/SDS; wrong PLA/HTPLA links on the two recycled survivors were removed because exact RPET document coverage is not confirmed. See the audit for every old/new field and source.

### Bambu Lab duplicate migration (2026-10-03)

This is an **intentional breaking catalog migration** approved for 124 groups: 117 Rule 1 groups, five Rule 3 Dual Color groups, and B043/B044 with the official **Blue Grey** survivor name. It retires 124 duplicate IDs, reducing the catalog from 53,043 to 52,919 and Bambu Lab from 614 to 490 records. No new IDs or changed/rekeyed survivor identities are introduced. Existing Spoolman spools keep their local imported data, but retired catalog lookups disappear; Spoolman does not follow the registry automatically.

The [complete list of 124 retired IDs and existing survivors](audits/2026-10-03-bambulab-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-bambulab-duplicate-review.json) retain exact original baseline keys, source-definition locations/templates, conflicts and ten lossless Dual Color bindings; full source definitions remain available at the pinned audit base. Existing codes are transferred only to the 24 approved target IDs, with no identifier changes to other weights/refills: Bambu code bindings become 734 → 723 as redundant bindings collapse, while all 678 unique values are preserved. EAN and refill-EAN bindings remain 18 and three respectively.

The owner also approved 15 printing-field changes on ten survivors using current official TDS: Aero uses raw-filament density 1.21 g/cm³ for length calculation; PC nozzle is 260–280°C; PC FR density is 1.18 g/cm³; PVA nozzle is 220–250°C. Silk/Lite values and 20 non-case HEX/representation differences remain unresolved, retaining survivor values. All 366 out-of-scope Bambu records, packaging/spool/tare and other manufacturers are unchanged.

### Fillamentum duplicate migration (2026-10-03)

This is an **intentional breaking catalog migration** approved for F001–F120: 60 ASA and 60 PLA groups. It retires exactly 120 duplicate IDs, reducing the catalog from 52,919 to 52,799 and Fillamentum from 244 to 124 records. Existing upstream-preferred `Extrafill {color_name}` IDs survive by Rule 1; no new IDs or changed/rekeyed survivor identities are introduced. Existing Spoolman spools retain their imported local data, but retired catalog lookups disappear; Spoolman does not consume the registry or redirect those lookups automatically.

The [complete list of 120 retired IDs and existing survivors](audits/2026-10-03-fillamentum-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-fillamentum-duplicate-review.json) retain each byte-identical original baseline key, all four full source definitions, compiled records and official evidence. All survivor metadata is unchanged, including packaging/spool/tare; four unique PLA Lilac records and every other manufacturer's compiled data are untouched. Codes/EAN bindings and unique values remain zero, with no transfers or losses.

Temperature-profile, density-document and 210/230/250 g tare conflicts remain documented and unresolved; 16 HEX differences are case-only. The current shop confirms 41 matching weight/diameter/color combinations, not the entire historical Cartesian matrix. The remaining 79 groups are current-unconfirmed, not declared unavailable or removed as obsolete. This approval authorizes duplicate retirement only, not new 1 kg variants, name changes or packaging corrections.

### Devil Design duplicate migration (2026-10-03)

This is an **intentional breaking catalog migration** approved for 110 duplicate groups, excluding D031–D035. It retires exactly 110 IDs, reducing the catalog from 52,799 to 52,689 and Devil Design from 608 to 498 records; the registry grows from 635 to 745 entries. Existing upstream-preferred IDs survive by Rule 1. There are no new IDs or changed/rekeyed survivor identities, metadata updates, or SKU/EAN transfers or losses.

The [complete list of 110 retired IDs and existing survivors](audits/2026-10-03-devildesign-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-devildesign-duplicate-review.json) preserve original baseline keys, source definitions, compiled records, official evidence and unresolved conflicts. D031–D035 (Galaxy PETG line/color decomposition) remain deferred in the [running duplicate backlog](audits/duplicate-backlog.md); all ten IDs and 378 other unique/out-of-scope Devil Design records are untouched. Survivor printing values, HEX, packaging and tare are retained.

Retired IDs disappear from the published catalog. Existing Spoolman spools retain their imported local data, but Spoolman does not read the registry, redirect old catalog lookups or migrate stored external IDs. Other consumers must follow the exact mappings themselves; rollback requires exact original-key reinstatement and baseline re-enrollment. This approval does not authorize retirement of Galaxy PETG, new variants, naming changes or packaging corrections.

### Paramount 3D duplicate migration (2026-10-03)

This is an **intentional breaking catalog migration** retiring 114 duplicate OFD IDs: the catalog decreases from 52,689 to 52,575 records, Paramount 3D from 266 to 152, and the registry grows from 745 to 859 entries. The owner-selected older, well-formed `Paramount 3D PLA/PETG/ABS/ASA` families survive; their prefixes are not renamed. Survivor/unique identities, metadata, packaging and tare are unchanged, with no new IDs or identifier transfers. All 109 SKU bindings and 108 unique SKU values remain.

The [exact retired IDs, survivors and original keys](audits/2026-10-03-paramount3d-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-paramount3d-duplicate-review.json) record the explicit owner-pattern override and unresolved metadata. PM070 (Matte Black) and prefix cleanup remain in the [backlog](audits/duplicate-backlog.md). Existing Spoolman spools keep local imported data, but Spoolman does not consume the registry or redirect retired external lookups.

This community extension complements the original SpoolmanDB while maintaining its own data-quality tooling and public explorer. Upstream changes are monitored, and suitable source-backed corrections may be proposed back through focused PRs following review and an explicit contribution decision. Community-only extensions remain documented separately, with careful attention to public-ID stability, validation, and a green GitHub Pages deployment.

### AzureFilm duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 77 exact duplicate IDs in 77 reviewed groups: 52,575 → 52,498 catalog records, with 9 tooling/decomposition groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-azurefilm-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-azurefilm-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 260 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### elegoo duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 49 exact duplicate IDs in 49 reviewed groups: 52,498 → 52,449 catalog records, with 37 tooling/decomposition groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-elegoo-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-elegoo-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 160 official-evidence printing/document field changes and 10 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### overture duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 81 exact duplicate IDs in 81 reviewed groups: 52,449 → 52,368 catalog records, with 2 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-overture-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-overture-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 4 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### prusament duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 74 exact duplicate IDs in 74 reviewed groups: 52,368 → 52,294 catalog records, with 1 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-prusament-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-prusament-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 116 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### Print With Smile duplicate audit (2026-10-03)

All 68 candidate groups are deferred for identity or line/color-decomposition review. No migration was applied: the catalog remains at 52,294 records, and all Print With Smile IDs, compiled metadata and identifiers are unchanged.

The [review and conflicts](audits/2026-10-03-printwithsmile-duplicate-review.md) and [JSON audit](audits/2026-10-03-printwithsmile-duplicate-review.json) retain the original source definitions and keys. The [running backlog](audits/duplicate-backlog.md) lists every preserved group and its blocker.

### gizmodorks duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 55 exact duplicate IDs in 55 reviewed groups: 52,294 → 52,239 catalog records, with 10 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-gizmodorks-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-gizmodorks-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 165 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### sunlu duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 47 exact duplicate IDs in 47 reviewed groups: 52,239 → 52,192 catalog records, with 15 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-sunlu-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-sunlu-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 202 official-evidence printing/document field changes and 39 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### dasfilament duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 51 exact duplicate IDs in 51 reviewed groups: 52,192 → 52,141 catalog records, with 2 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-dasfilament-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-dasfilament-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### sakata3d duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 28 exact duplicate IDs in 28 reviewed groups: 52,141 → 52,113 catalog records, with 13 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-sakata3d-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-sakata3d-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 10 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### polarfilament duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 40 exact duplicate IDs in 40 reviewed groups: 52,113 → 52,073 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-polarfilament-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-polarfilament-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### buddy3d duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 36 exact duplicate IDs in 36 reviewed groups: 52,073 → 52,037 catalog records, with 1 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-buddy3d-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-buddy3d-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### anycubic duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 36 exact duplicate IDs in 36 reviewed groups: 52,037 → 52,001 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-anycubic-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-anycubic-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 9 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### winkle duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 27 exact duplicate IDs in 27 reviewed groups: 52,001 → 51,974 catalog records, with 3 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-winkle-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-winkle-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 8 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### extrudr duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 29 exact duplicate IDs in 29 reviewed groups: 51,974 → 51,945 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-extrudr-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-extrudr-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 32 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### pushplastic duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 29 exact duplicate IDs in 29 reviewed groups: 51,945 → 51,916 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-pushplastic-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-pushplastic-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 34 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### 3djake duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 27 exact duplicate IDs in 27 reviewed groups: 51,916 → 51,889 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-3djake-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-3djake-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 29 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### fiberlogy duplicate audit (2026-10-03)

All 27 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,889 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-fiberlogy-duplicate-review.md) and [JSON audit](audits/2026-10-03-fiberlogy-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md). Exact-target EAN transfers conflicted with the current source-level duplicate-GTIN checker while unrelated 1 kg bindings remained intact, so all data changes were withdrawn before commit.

### filatech duplicate audit (2026-10-03)

All 24 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,889 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-filatech-duplicate-review.md) and [JSON audit](audits/2026-10-03-filatech-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### geeetech duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 23 exact duplicate IDs in 23 reviewed groups: 51,889 → 51,866 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-geeetech-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-geeetech-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### verbatim duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 5 exact duplicate IDs in 5 reviewed groups: 51,866 → 51,861 catalog records, with 17 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-verbatim-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-verbatim-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 15 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### ninjatek duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 20 exact duplicate IDs in 20 reviewed groups: 51,861 → 51,841 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-ninjatek-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-ninjatek-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### aurapol duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 15 exact duplicate IDs in 15 reviewed groups: 51,841 → 51,826 catalog records, with 3 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-aurapol-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-aurapol-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### americanfilament duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 13 exact duplicate IDs in 13 reviewed groups: 51,826 → 51,813 catalog records, with 4 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-americanfilament-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-americanfilament-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 13 official-evidence printing/document field changes and 13 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### 22network duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 12 exact duplicate IDs in 12 reviewed groups: 51,813 → 51,801 catalog records, with 3 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-22network-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-22network-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### ic3d duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 14 exact duplicate IDs in 14 reviewed groups: 51,801 → 51,787 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-ic3d-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-ic3d-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 42 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### tecbears duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 12 exact duplicate IDs in 12 reviewed groups: 51,787 → 51,775 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-tecbears-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-tecbears-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 24 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### ldo duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 11 exact duplicate IDs in 11 reviewed groups: 51,775 → 51,764 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-ldo-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-ldo-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### francofil duplicate audit (2026-10-03)

All 10 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,764 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-francofil-duplicate-review.md) and [JSON audit](audits/2026-10-03-francofil-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### polymaker duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 8 exact duplicate IDs in 8 reviewed groups: 51,764 → 51,756 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-polymaker-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-polymaker-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### qiditech duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 8 exact duplicate IDs in 8 reviewed groups: 51,756 → 51,748 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-qiditech-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-qiditech-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### eryone duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 2 exact duplicate IDs in 2 reviewed groups: 51,748 → 51,746 catalog records, with 5 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-eryone-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-eryone-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 1 official-evidence printing/document field changes and 1 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### jayo duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 6 exact duplicate IDs in 6 reviewed groups: 51,746 → 51,740 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-jayo-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-jayo-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### teqstone duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 6 exact duplicate IDs in 6 reviewed groups: 51,740 → 51,734 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-teqstone-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-teqstone-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### zyltech duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 6 exact duplicate IDs in 6 reviewed groups: 51,734 → 51,728 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-zyltech-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-zyltech-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 10 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### aceaddity duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 4 exact duplicate IDs in 4 reviewed groups: 51,728 → 51,724 catalog records, with 1 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-aceaddity-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-aceaddity-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### nobufil duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 5 exact duplicate IDs in 5 reviewed groups: 51,724 → 51,719 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-nobufil-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-nobufil-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### arianeplast duplicate audit (2026-10-03)

All 4 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,719 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-arianeplast-duplicate-review.md) and [JSON audit](audits/2026-10-03-arianeplast-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### gst3d duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 4 exact duplicate IDs in 4 reviewed groups: 51,719 → 51,715 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-gst3d-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-gst3d-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 2 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### 3de duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 3 exact duplicate IDs in 3 reviewed groups: 51,715 → 51,712 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-3de-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-3de-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### AmazonBasics duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 3 exact duplicate IDs in 3 reviewed groups: 51,712 → 51,709 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-amazonbasics-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-amazonbasics-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### iemai duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 3 exact duplicate IDs in 3 reviewed groups: 51,709 → 51,706 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-iemai-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-iemai-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 3 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### voxelpla duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 3 exact duplicate IDs in 3 reviewed groups: 51,706 → 51,703 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-voxelpla-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-voxelpla-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### alzament duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 1 exact duplicate IDs in 1 reviewed groups: 51,703 → 51,702 catalog records, with 1 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-alzament-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-alzament-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 2 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### creality duplicate audit (2026-10-03)

All 2 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-creality-duplicate-review.md) and [JSON audit](audits/2026-10-03-creality-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### flashforge duplicate audit (2026-10-03)

All 2 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-flashforge-duplicate-review.md) and [JSON audit](audits/2026-10-03-flashforge-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### r3d duplicate audit (2026-10-03)

All 2 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-r3d-duplicate-review.md) and [JSON audit](audits/2026-10-03-r3d-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### chckx duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-chckx-duplicate-review.md) and [JSON audit](audits/2026-10-03-chckx-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### conjure duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-conjure-duplicate-review.md) and [JSON audit](audits/2026-10-03-conjure-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### filamentsdepot duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-filamentsdepot-duplicate-review.md) and [JSON audit](audits/2026-10-03-filamentsdepot-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### filamentworld duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-filamentworld-duplicate-review.md) and [JSON audit](audits/2026-10-03-filamentworld-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### iboss duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-iboss-duplicate-review.md) and [JSON audit](audits/2026-10-03-iboss-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### inland duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-inland-duplicate-review.md) and [JSON audit](audits/2026-10-03-inland-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### l3d duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-l3d-duplicate-review.md) and [JSON audit](audits/2026-10-03-l3d-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### matterhackers duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,702 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-matterhackers-duplicate-review.md) and [JSON audit](audits/2026-10-03-matterhackers-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### polyterra duplicate migration (2026-10-03)

This **intentional breaking catalog migration** retires 1 exact duplicate IDs in 1 reviewed groups: 51,702 → 51,701 catalog records, with 0 tooling/identity groups deferred. No new IDs or changed/rekeyed survivor/unique identities are introduced. Packaging and tare are unchanged.

The [complete mappings and conflicts](audits/2026-10-03-polyterra-duplicate-review.md#complete-approved-retired-id-list) and [reviewed JSON audit](audits/2026-10-03-polyterra-duplicate-review.json) retain each original baseline key, source definition and exact metadata/identifier decision. This commit lists 0 official-evidence printing/document field changes and 0 exact-target identifier transfers; unrelated variants are unchanged and unique identifier values are preserved. Existing Spoolman spools retain local data; Spoolman does not follow the retirement registry automatically.

### professionallab duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,701 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-professionallab-duplicate-review.md) and [JSON audit](audits/2026-10-03-professionallab-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### sirayatech duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,701 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-sirayatech-duplicate-review.md) and [JSON audit](audits/2026-10-03-sirayatech-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### smartprint duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,701 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-smartprint-duplicate-review.md) and [JSON audit](audits/2026-10-03-smartprint-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### spectrum duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,701 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-spectrum-duplicate-review.md) and [JSON audit](audits/2026-10-03-spectrum-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).

### splice3d duplicate audit (2026-10-03)

All 1 candidate groups are deferred for identity or tooling review. No migration was applied; the catalog remains at 51,701 records. Original IDs, compiled metadata, identifiers, packaging and tare are unchanged.

The [review](audits/2026-10-03-splice3d-duplicate-review.md) and [JSON audit](audits/2026-10-03-splice3d-duplicate-review.json) retain the complete candidates, evidence and conflicts; all blockers are recorded in the [running backlog](audits/duplicate-backlog.md).
