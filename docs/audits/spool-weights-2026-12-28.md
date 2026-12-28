# Empty spool weights, 28 December 2026

Of the 19,068 variants missing a positive tare at [2f57edce](https://github.com/Icezaza2543/SpoolmanDB-Community/commit/2f57edce), [83 were confirmed as refills](refill-2026-12-28.md) and 1,163 gained a reference weight. **17,822 variants across 427 brands still need evidence**, including seven possible refills. The two reviews keep all 52,420 public IDs intact.

| Review file | What it contains |
| --- | --- |
| [Weights and evidence](spool-weights-2026-12-28.csv) | One line per changed ID, including source links, net and empty weights in grams, diameter and match criteria |
| [Coverage by brand](spool-weights-2026-12-28-brands.csv) | All 433 affected brands, including those without a reliable match |
| [Unresolved packages](spool-weights-2026-12-28-pending.csv) | 3,167 groups by brand, material, line, net weight, diameter and reel type. The last column counts variants. |
| [Refill decisions](refill-2026-12-28.csv) | All 90 possible refills from the initial set |

## How to use the weights

Treat each value as a reference for the indicated package. Empty reels can vary by batch, design and year. Use a measured value for your own reel when available. A line-level specification describes the reel for that net size. It does not establish current stock or availability of every color.

* **701 manufacturer references** come from product cards, FAQs and spool tables. Examples include [Atomic Filament](https://atomicfilament.com/pages/filament-spool-sizes), [ReForm rPET](https://b2b.formfutura.com/reform/reform-rpet), [Nobufil](https://www.nobufil.com/en/faq) and [SpiderMaker](https://www.3dspidermaker.com/en/products/pa-cf20-black). The [MatterHackers Build Series](https://help.matterhackers.com/article/129-empty-spool-weights) value describes its 2020 spool.
* **68 retailer references** use 3D FUN's explicit empty weights by line and size for [3DPower](https://www.shop3dfun.com/en/3dpower-asa-1-kg-silver/) and [colorfil](https://www.shop3dfun.com/en/colorfil-pla-1-kg-pink/).
* **394 community references** come from [OpenPrintTag](https://github.com/OpenPrintTag/openprinttag-database/tree/3907025f794e0f7e2781f2fe6f8f9bee5a724f90) (246) and the [Open Filament Database](https://github.com/SimplyPrint/open-filament-database/tree/748ca4fae784016b5b158734f468d8953bc591dc) (148). The CSV links to the package and, where applicable, its container. These are contributor records and can differ from factory specifications. See the [license notices](spool-weights-2026-12-28-licenses.md).

Community matches required the same brand, material, diameter and net weight, plus either a product code and shade or matching product and color information including the color hex. Names were normalized for case, spacing and punctuation. We rejected conflicting identifiers and ambiguous packaging. Some records do not identify reel material. The catalog retains its original package fields, including unknown values. We split source color groups where necessary to limit weights to the matched variants.

## What remains open

The brand review combined web searches with lookups in both package databases. Of 305 linked technical and safety documents checked, 245 had usable text, 35 yielded too little text and 25 could not be retrieved. The brand table counts distinct document links within each brand. Candidate counts precede conflict checks and can overlap. The last three reference flags indicate brand presence in [rabeekit](https://github.com/rabeekit/filament-spool-weight-data), [EmptySpool](https://emptyspool.github.io/) and [FilamentFacts](https://filamentfacts.com/data/empty-spool-weights). The search links are for follow-up only.

* [3D-Fuel](https://www.3dfuel.com/pages/frequently-asked-questions) lists two 1 kg spool designs with different weights. [Fiberlogy](https://fiberlogy.com/en/faq-2/) distinguishes several generations. A product name alone cannot identify the version.
* [ELEGOO's single 3 kg spool](https://uk.elegoo.com/products/3-kg-filament-spool) has a nominal 315 g tare. Some 5 kg offers bundle five separate 1 kg reels. The 5 kg records remain open.
* A gross shipping weight can include packaging and desiccant. Never infer tare by subtracting net weight from that figure.

To resolve a group, provide the package URL or a measurement with the public ID, net size, diameter, spool material and any identifying revision or SKU. If a source covers a single color, apply it only to that color.
