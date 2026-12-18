# Can the HCAL Barrel follow both bends?

**Yes, locally.** Increase the half-length from 3140 to 3540 mm across
the 11 innermost layers and from 5740 to 6000 mm over the outer turn.
This keeps all existing cassettes and adds five pairs of rows. The
straight service run between the bends still needs a **2200 mm change
of half-length** at apothem 3130. Removing that change entirely by
shortening the first long layers costs substantial active sampling.

**DRAFT / DD4hep working prototype · 2026-12-18** ·
[Design choices](../../design/inputs/DES-046-gradual-barrel.md) ·
[Layer table and native receipts](results.json) · [Reproduce](reproduce.md)

[![Two local grades and the alternative continuous grade](layout.png)](layout.svg)

[Layout SVG](layout.svg) · [PNG](layout.png)

## Two ways to lengthen the layers

**NODD DESIGN CHOICE.** [ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md)
selects the top panels for the [full detector layout](../../layouts/LAYOUT-002-tracker-3t-lar.md).
The lower panel records the rejected fully gradual comparison. Both use
[ADR-013](../../decisions/ADR-013-combined-calorimeter-baseline.md) as a
control. Both keep the 20.3 mm central
ECAL–HCAL clearance, F1 collar, two endcaps and outer envelope fixed.

All dimensions are mm. Read the following lists from low to high
apothem. Each value is a half-length on both ends. The 20 flange
sits inside it. The 120 collector reservation starts beyond it.

| Radial group | Keep every row | Fully gradual |
| --- | --- | --- |
| 11 inner layers from R2662 | 3140, 3180, 3230, 3260, 3280, 3300, 3330, 3360, 3400, 3460, 3540 | Same |
| Long layers 0–7 from R3130 | 5740, 5790, 5840, 5890, 5940, 5960, 5970, 5980 | 3800, 4060, 4320, 4580, 4840, 5100, 5360, 5620 |
| Long layers 8–10 from R3474 | 6000, 6000, 6000 | 5880, 5960, 5980 |
| Long layers 11–59 | 6000 | 6000 |

**FACT about the DD4hep models.** The grade uses complete 240 mm
cassettes with a 20 gap. With axial phase δ, n row pairs around the
middle row require H ≥ 260n + |δ| + 120 + 80 + 20. Thus steel and
cassette lengths grow at different rates. The outermost three layers of
the inner group accept 25 rows. In the first option long layers 5 and 6 accept
45 rows at phases −20 and +20. Layer 7 at +60 retains 43 rows.
Lengthening it to 6000 would fail the earliest turn by 0.109 mm.
The fully gradual option caps every rise at one 260 mm pitch, leaving
only 27 rows on the first long layer. All surviving carrier addresses
and poses are preserved. Removed addresses stay empty.

## What limits the shape?

**INFERENCE** from the [service routes](../service-sector/README.md)
and [clearance calculation](../../../tools/hcal_gradual/profile_hcal.py).
Let u = |z|. Enlarge the OD100 jacket by 20 on both sides. The two
offset radii around a 400 bend are 330 and 470. At each layer front
R the largest H is the first encounter with that protected curve minus
120. Use the inside offset of the first arc, then the outside offset
of the second arc. They join at R2820.15625. The second arc ends at
u3838.54 and the R3039.5 centreline runs axially to nominal u5825.
The reserved lane spans R2969.5–3109.5. It prevents the last inner
layer from extending across the intervening straight.

```text
R2662 to the join    H ≤ 3100 + sqrt(330² − (2947 − R)²) − 120
Join to R3109.5      H ≤ 3838.541637… − sqrt(470² − (R − 2639.5)²) − 120
R3130 and above      H ≤ 5790 + sqrt(330² − max(3439.5 − R, 0)²) − 120
```

The first two bounds round down to 10 mm increments. At R2905 the
inner grade leaves **20.59 mm** from collector to jacket. Adding 1 mm
to H there fails. The last bound uses the earliest turn. At the first
6000 face the clearance falls to **20.00 mm**. The unchanged endcap
constrains the latest turn. Both options retain the 5790–5870 range
and 30 mm after the 50 mm access debit. This is a clearance test for
the inherited external route. Actual cable bending limits, collector
connections between layers, headers, flanges, tolerances and
[port conflicts](../service-sector/ports.md) still require engineering.

## How much active coverage changes

[![Median material and active path differences](paths.png)](paths.svg)

[Path comparison SVG](paths.svg) · [PNG](paths.png)

| Change relative to ADR-013, both ends | Keep every row | Fully gradual |
| --- | ---: | ---: |
| Installed non-air mass | +31.12 t | −75.23 t |
| Carriers added / removed | 768 / 0 | 448 / 5920 |
| Net channels | +38,784 | −270,528 |
| Regular rays with longer / shorter scintillator path | 478 / 0 | 293 / 1685 |
| Median scintillator change at absolute η = 1.28 | +9.64 mm | −17.76 mm |

**INFERENCE.** The largest median loss for the fully gradual profile is
28.76 mm of scintillator at |η| = 1.24 and 2.90 interaction lengths
at 1.26. Keeping existing rows avoids losses on the sampled regular
grid. The added absorber around 0.96 has little corresponding active
gain. Recheck sampling weights, leakage and shower response before
physics qualification. The [earlier shower pilot](../combined-showers/README.md)
used different geometry.

**Navigation limitation.** The ECAL is unchanged. Its integrated sampling
differs from the reference on 98 exact-boundary probes for the first
option and 94 for the second, at φ = 11.25° or 191.25°. The regular
grid and 648 displaced controls per model agree in ECAL sampling. The
diagnostic azimuths are excluded from the curves and counts. Investigate
these differences before relying on boundary navigation. Both native
overlap screens found zero issues at 0.001 mm.
