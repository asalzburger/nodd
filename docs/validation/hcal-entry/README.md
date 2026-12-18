# Move the ECAL service bend to |z| = 3660 mm

**Draft DD4hep prototype · 2026-12-18** · [Design input](../../design/inputs/DES-046-hcal-entry.md) ·
[Port review](ports.md) · [Results](results.json) · [Reproduce](reproduce.md)

**All 11 short HCAL Barrel layers gain 560 mm per end.** Every layer
accepts two additional cassette rows at each end, and two layers accept
a third. This fills much of the loss in active sampling near |η| = 1.
The [400 mm ECAL opening and tracker routes](../tracker-panels/README.md)
and the [compact HCAL Endcap](../compact-hcal/README.md) stay fixed.
The prototype is opt-in. [ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md)
remains the selected configuration.

The composite adds the tracker panel end view to this study. See the
[merged tracker and calorimeter views](../../layouts/LAYOUT-002-tracker-3t-lar.md).

[![Signed R–Z section of the two extended HCAL Barrel ends](layout.png)](layout.svg)

[Full R–Z SVG](layout.svg) · [PNG](layout.png)

## What moves

All dimensions are mm. Take u = |z| at each end. The **first R400 bend**
starts at 3660. The axial lead starts at 3560 on R2547. The largest
jacket crosses the warm wall over u3826–3991. The second bend finishes
in the warm opening at u4398.54 and R3039.5, before the Endcap at 4500.
The original side reservation required the entire bend before u4000.
This prototype changes that allocation. The tracker turns outward at
u4300 in a different azimuthal slot. The shared rear exit still turns at
u5825, runs outward at u6225 and ends at R5950.

[![Old and new service curves, added steel bands and collector space](entry.png)](entry.svg)

[Entry detail SVG](entry.svg) · [PNG](entry.png)

The HCAL follows the new curve, leaving 120 beyond each end flange for
collectors. The analytic bounds and layer-by-layer results are in the
[screen](../../../tools/hcal_entry/screen.py) and [receipt](results.json).
The OD100 jacket leaves at least 20.53 to those collectors after allowing
for sampling. The tracker jacket leaves at least 101.74. Across 2352
tracker and EM line pairs per end, angular separation leaves at least
84.89 after radii and a 20 allowance.

| Inner layer index | Previous half-length | New half-length | Cassette rows, both ends included |
| --- | --- | --- | --- |
| 0–5 | 3140, 3180, 3230, 3260, 3280, 3300 | 3700, 3740, 3790, 3820, 3840, 3860 | 23 → 27 |
| 6–7 | 3330, 3360 | 3890, 3920 | 23 → 29 |
| 8–10 | 3400, 3460, 3540 | 3960, 4020, 4100 | 25 → 29 |

The 260 pitch, 240 cassette, 80 service allowance, 20 flange and four
axial phases stay fixed. The builder appends complete pairs from the
centre out and preserves existing row IDs. On the short layers, all
17,376 existing carriers retain their transforms. The new 3200 carriers
add **170,112 tile channels**. Their assemblies and the longer steel
and frames add **58.294 t** in the model. The 60 long layers, both
ECAL systems, HCAL Endcap, F1, readouts and unit templates are unchanged.

## Coverage measured in DD4hep

[![Steel and active paths before and after, with both signs at ten degrees](paths.png)](paths.svg)

[Path comparison SVG](paths.svg) · [PNG](paths.png)

The native comparison uses #177 as the control. Of 45,210 straight rays
from the IP, 40,278 sample 49 regular azimuths. The rest target edges and
seams. Changes below 10⁻⁶ in the plotted units count as zero.

| Regular-grid observable | Rays gaining | Rays losing | Observed gain interval in absolute η | Peak azimuth and sign mean gain |
| --- | ---: | ---: | ---: | ---: |
| Steel235 nuclear lengths | 808 | 0 | 0.96–1.12 | +2.981 at 1.06 |
| Sensitive scintillator path | 895 | 0 | 0.88–1.08 | +35.43 mm at 0.98 |

The active gains split 512 on −z and 383 on +z. A further 4976 matched
rays per geometry resolve the staggered cassette phases. At φ = 10°,
the first to last sampled active gains span 0.871–1.080 on −z and
0.894–1.050 on +z. Steel gains agree on both signs. The exact Barrel
seams at 11.25° and 191.25° still have directions without steel. Endcap
normal depths stay at 8.027 outer and 10.121 inner nuclear lengths.
These are geometric paths. Matched showers must establish the change in
response, leakage and calibration.

## What the zero-overlap result covers

The six calorimeter collections passed 6387 native ID checks, including
3648 targeted carrier probes. ROOT found zero overlaps or extrusions at
0.001 mm in the six-system compact and in a second world with all 392
passive tracker pieces and **1512 external Air volumes** representing
the physical swept jackets of 336 EM lines. The routing check omits
the wet launch and trims each line until it clears its vessel by 20.
Air is a geometric space reservation and is excluded from path scans.

**The cold interfaces remain open.** The [port study](ports.md) gives
24.54 clearance to the limiting vacuum-end corner at 3660. Moving the
bend to 3700 would intersect that corner by 5.13. The selected launch
still reaches occupied boards in the u3500 row and existing nitrogen
branches. Resolve board redistribution, inlet and return headers,
reinforced penetrations, thermal isolation, access and tolerances before
acceptance. No cryostat was cut and no installed boards were removed.
