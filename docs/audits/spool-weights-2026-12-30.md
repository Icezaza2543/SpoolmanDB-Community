# Empty spool weights, 30 December 2026

The [package review](package-review-2026-12-30.md) resolved one of the [17,822 previously missing weights](spool-weights-2026-12-28.md) for Snapmaker. Starting at [8f8e7de9](https://github.com/Icezaza2543/SpoolmanDB-Community/commit/8f8e7de9), we checked the remaining 17,821 variants across 427 brands. We added 153 reference weights without changing any public ID or other compiled field.

**33,507 of 51,175 non-refill variants have a positive empty spool weight.** The other 17,668 still need evidence. All 1,253 confirmed refills are excluded.

| Review file | Contents |
| --- | --- |
| [Evidence by ID](spool-weights-2026-12-30.csv) | Net size, diameter, reel type, empty weight in grams, source links and matching criteria for every addition |
| [Coverage by manufacturer](spool-weights-2026-12-30-brands.csv) | All 427 brands, including those with no qualified matches |
| [Remaining packages](spool-weights-2026-12-30-pending.csv) | 3,131 groups by brand, material, product line, size, diameter, reel type and follow-up. The last column counts variants. |

## How to use the references

Check reel design, size and revision before relying on a reference. Use the actual weight of your own empty reel when available. Manufacturers can change packaging between batches. A line-level specification covers the indicated size and does not establish current availability of every shade.

| Source | Added | Scope |
| --- | ---: | --- |
| Manufacturers | 110 | 104 from [3D4Makers](https://3d4m.com/products/pla-filament) reel tables by product and size, five [Filament Hub](https://www.filamenthub.com.au/products/pla-pro-black) color pages and one [3DQF](https://www.3dqf.co.uk/product-page/shadow-black-petg-1-75mm-uk-made-3d-printer-filament) 2.6 kg cardboard spool |
| Retailer | 22 | [3D FUN](https://www.3dfun.cz/3dpower-pla-ht--tepelne-odolny--1-kg-bezova--beige-/) lists the empty reel weight by 3DPower line, color and net size |
| [OpenPrintTag](https://github.com/OpenPrintTag/openprinttag-database/tree/3907025f794e0f7e2781f2fe6f8f9bee5a724f90) | 13 | Five Francofil, four Buddy3D and four Amolen packages. The CSV links each package to its specific container. |
| [Open Filament Database](https://github.com/SimplyPrint/open-filament-database/tree/2b050e510fdabcbe5ff398e5dd89cd4df370f1f6) | 8 | Five standard SmartPrint PLA, two Hobby Lobby PLA and one Inland Chameleon PLA package |

The 21 community records are package references. Some sources omit reel material, and unknown types remain unknown. We checked material, diameter, net weight, line, shade and color hex. For Francofil we matched the French and English color names. [Amolen Matte](https://www.amolen.com/products/pla-matte) and [Silk](https://www.amolen.com/products/pla-silk-basic) list the corresponding shades. Where there are multiple similar catalog IDs we preserved them. See the [data licenses](spool-weights-2026-12-28-licenses.md).

## What remains open

We checked every missing ID against [Donkie](https://github.com/Donkie/SpoolmanDB/tree/cda62b99cfb0879a21124ab6219365f3e8677879) by public ID and the sync tool's compatible, unique product identifiers. No additional positive tare matched. We also compared 1,942 weighted OpenPrintTag packages and 5,358 weighted Open Filament Database records. Manufacturer and retailer checks targeted particular products and packaging conflicts.

The brand table counts candidate IDs before review. Open Filament Database candidates share a product code or match the line, shade and hex. OpenPrintTag candidates share the color hex. Both searches also require matching brand, material, net weight and diameter. The columns may overlap. A color alone cannot identify a product.

* [AURAPOL](https://www.aurapol.com/cz/p/aurapol-pla-3d-filament-banana-peel-1-kg-1-75-mm) lists 220 g and 250 g reels for the same color. The catalog cannot distinguish the two versions. L3D identifiers also overlap across different reel types.
* Some Ambrosia plastic and cardboard variants have the same shade and net weight. We kept the existing packaging distinction. SmartPrint PLA+ and PLA Plus have potentially conflicting reel weights.
* Seven historical entries with “refill” in the name still need product evidence. These are the four Octofiber packs and the three historical Print With Smile PLA IDs discussed in the [package review](package-review-2026-12-30.md). Confirmed ASA refills have their own IDs.

To resolve a package, include the public ID and a product link specifying the empty weight, or a measurement of the identified reel with its net size, diameter, reel material and revision. Gross shipping weights can include boxes, bags and desiccant.
