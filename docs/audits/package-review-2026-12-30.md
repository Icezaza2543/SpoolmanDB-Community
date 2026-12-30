# Package and barcode review, 30 December 2026

Compared with [045a0e71](https://github.com/Icezaza2543/SpoolmanDB-Community/commit/045a0e71), all 52,420 public IDs survive. Eight new refill packs bring the catalog to 52,428 IDs. The two packaging reviews now account for 276 historical IDs with a spool suffix on a refill. Use `is_refill` to determine packaging.

## Refills

The [decision table](refill-2026-12-30.csv) includes 194 positive-tare name matches, four previously unverified Octofiber entries and four additional Formfutura coils found by barcode.

| Brand | Converted to refill | Held |
| --- | ---: | ---: |
| The Filament | 93 | 0 |
| 3DTrcek | 43 | 0 |
| Fiberlogy | 24 | 0 |
| 3D Printing Canada | 18 | 0 |
| Formfutura | 15 | 0 |
| R3D | 0 | 4 |
| Overture | 0 | 1 |
| Octofiber | 0 | 4 |

For 193 confirmed coils we removed the physical reel type and tare. The 189 name matches include all 11 ReFill PETG 750 g variants. The other four are 500 g packages identified by SKU. R3D and Overture may duplicate other variants. Octofiber still lacks package evidence. No duplicate was retired.

Five 3DE Premium PLA refill barcodes were shared by physical reels across three weights and two diameters. Each now has a dedicated 1.75 mm, 1 kg refill ID and model code. The manufacturer lists [Pirate Black](https://3deksperten.dk/products/3de-premium-pla-pirate-black-1-75mm-1-kg-refill), [Snow White](https://3deksperten.dk/products/3de-premium-pla-snow-white-1-75mm-1kg-refill), [Slate Grey](https://3deksperten.dk/products/3de-premium-pla-slate-grey-1-75mm-1kg-refill), [Mailbox Red](https://3deksperten.dk/products/3de-premium-pla-mailbox-red-1-75mm-1kg-refill) and [Terminator Grey](https://3deksperten.dk/products/3de-premium-pla-terminator-grey-1-75mm-1kg-refill). These retain the Community shade and PLA density for the same product line.

## Print With Smile

The manufacturer identifies [431 White](https://www.printwithsmile.cz/katalog/cz/3d-filamenty/refill-civky/refill-asa_94/produkt/refill---asa----850-g---white---1-75-mm), [432 Black Volkano](https://www.printwithsmile.cz/katalog/cz/3d-filamenty/refill-civky/refill-asa_94/produkt/refill---asa---850-g---black-volkano---1-75-mm) and [433 Dark Grey](https://www.printwithsmile.cz/katalog/cz/3d-filamenty/refill-civky/refill-asa_94/produkt/refill---asa---850-g---dark-grey---1-75-mm) as ASA refill coils at 850 g and 1.75 mm. Their codes and EANs now resolve only to the new ASA rows. The three historic PLA IDs remain unverified and have no barcode or SKU. Explorer links each to the corresponding ASA result. Existing Spoolman users should check imported records manually.

The ASA entries use the [material sheet](https://www.materialpro3d.sk/user/related_files/data_sheet_asa.pdf) for density, product pages for temperatures and the existing Community ASA shades for display. No historical PLA profile was repurposed.

## EAN and SKU decisions

Each row in the [EAN ledger](package-eans-2026-12-30.csv) and [SKU ledger](package-skus-2026-12-30.csv) lists the affected IDs before and after the review. A vertical bar separates IDs. The primary and retailer links identify specific products. Community evidence links pin the [OpenPrintTag and Open Filament Database revisions and licenses](spool-weights-2026-12-28-licenses.md).

Of 1,086 regular EANs shared across sizes in 12 brands, 996 were restricted to one verified package. Four were unlinked entirely. One Formfutura code describes a 250 g pack absent from the catalog, and three Canadian PETG-GF codes had been attached to plain PETG. No grade or package was inferred from those codes. Of the remaining 86, Polymaker accounts for 51, Spectrum 13, Fiberlogy and 3D Prima Basic eight each, 3DE three, 3DTrcek two and Eolas Prints one. Treat these as ambiguous. Some match a package size but have conflicting packaging generations, names or grades. Their URLs are leads only.

The EAN ledger also records 168 new manufacturer GTIN bindings for 3D4Makers, two verified identifiers from the decisions below, and the three Print With Smile corrections. The separate five 3DE refill GTINs use `eans_refill` and are listed in the SKU ledger. A SKU is scoped to its manufacturer. Unverified alternative codes stay untouched.

## Donkie review

The three [original holds](https://github.com/Icezaza2543/SpoolmanDB-Community/blob/045a0e71/contracts/donkie_pending.json) were reviewed manually against [Donkie main](https://github.com/Donkie/SpoolmanDB/tree/cda62b99cfb0879a21124ab6219365f3e8677879/filaments). The import checkpoint is unchanged. The [133 historical naming decisions](held-review-2026-12-26.csv) still retain their public IDs.

* **Clas Ohlson** — reject the PLA import for [38-9247-1](https://www.clasohlson.com/se/p/38-9247-1). The retailer specifies PETG. Keep the local PETG row and do not copy the conflicting PLA weight.
* **3DJAKE** — [the upstream rename](https://github.com/Donkie/SpoolmanDB/pull/561) would introduce another Sky Blue entry. Keep both existing IDs and colors. Attach the [1 kg Sky Blue identifiers](https://www.3djake.com/3djake/ecopla-sky-blue) only to eco PLA Sky Blue. No conclusion about equivalence of the Light Blue shade is needed.
* **Snapmaker** — the single [PVA Natural 500 g, 1.75 mm package](https://www.snapmaker.com/en/filaments/pva/normal/) matches [model 34019](https://www.robotsepeti.com/snapmaker-1-75mm-pva-filament-natural-500g) and [barcode 6971573440453](https://www.robolinkmarket.com/snapmaker-pva-natural-filament-500gr). Use [Donkie’s 500 g reel correction](https://github.com/Donkie/SpoolmanDB/commit/0666b70d14506eeaa001526dfdb2afefbde3282b) of 133 g as a reference for this package. Preserve the local swatch, density and temperature profile. Reel revisions may differ.
