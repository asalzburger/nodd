# Tracker patch panels and the two endcap gaps

**[Issue #174](https://github.com/asalzburger/nodd/issues/174) · LAYOUT-002 ·
DRAFT / analytical PROTOTYPE · 2026-12-18**

**Keep [ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md) for now.**
There is no common tracker patch panel in the maintained model. The cyan
region offers a route for signals to leave the solenoid bore. The low-radius
part of the magenta region could take more HCAL depth, at a considerable
mass and readout cost. Neither coloured gap is a measure of how much shorter
the detector can become.

[![Proposed patch location, cyan crossing and magenta HCAL extension](interfaces.png)](interfaces.svg)

[SVG](interfaces.svg) · [PNG](interfaces.png) ·
[Design assumptions](../../design/inputs/DES-003-layout-174.md) ·
[Numbers and hashes](results.json) · [Reproduction](#reproduce)

## What is in each box today?

**Model facts.** The [full R–Z drawing](../../layouts/LAYOUT-002-tracker-3t-lar.md)
combines separate models. The tracker outlines show sensitive elements.
The calorimeter compact contains neither tracker services nor the solenoid.
The [service paths](../service-sector/README.md) are engineering reservations
tested in separate fixtures. Read the issue colours as approximate markers.
Dimensions below are mm, u = |z|. The two ends mirror each other geometrically.

| Box | Existing model and reserved space | What to protect |
| --- | --- | --- |
| Brown, roughly u3450–4050 and R700–1000 | The short-strip tray still occupies R717–781.5 up to 3500. No common patch, optical conversion or route to the exterior is installed. | Keep the three subsystem handoffs and the solenoid bore. The panel needs an owner outside the tracker. |
| Cyan, u4100–4500 at R1700–2641.7 | Air between warm ECAL vessels. Sampling ends at 3910 and restarts at 4610. The barrel side takeoff has already turned toward R3039.5. | Keep a passage past the end of the solenoid and the barrel. At lower radius the F1 collar reaches 4390 and its collector allocation reaches 4440. |
| Magenta, u5660–6168 at R301–2949 | 508 of open space in the calorimeter compact at these radii. The first HCAL plate starts at 6168. The **full** endcap starts at 6340. | The side and rear service turns pass near the outer edge. The F1 core and neck run inside the bore. Endcap manifolds, mounts, access and motion are unresolved. |

The 400 behind the ECAL sampling stack **inside** its vessel is separate
from magenta. From 5260 to 5510 the bath contains the support, three
electronics planes and cooling. The next 150 closes the vessel with cold
Al, vacuum and warm Al. See [geometry](../../../tools/lar_calorimeter/endcap_geometry.py),
[local services](../../../tools/lar_calorimeter/endcap_services.py) and
[port clearance](../service-sector/ports.md). The proposed OD100 launch
already gives only 10 to the support against a trial 20 allowance.
The old [DES-010 common exit](../DES-010-tracker-services.md) was a conditional
space study. Its vessel-end passage at 3555–3645 crosses today's conditional
vessel, which extends to 3850.

## 1 · Patch the signals after the existing trays

**NODD DESIGN CHOICE for testing.** Centre 14 passive panels per end at
R850 in u3600–3700, between the short and long service radii. Use a 240
tangential × 180 radial face. The nearest edge is R760 and the farthest
corner R948. The [tracker region](../../../detector/config/tracker.json)
ends at 3600. Put the trial in a separate common services bay and keep
the 100 axial allowance for plugs and handling. Do not route strip power
or cooling through this signal panel.

| Source | Present handoff | Required connection |
| --- | --- | --- |
| [Pixels](../../../tools/pixel_detector_dd4hep/trimmed_services.py) | Rear turn u3150–3300, reaching R680 | Bridge outward and along z. The inherited reference trunk and neck already reach 103% and 140% of capacity. |
| [Short strips](../../../tools/short_strip_redesign/integrated_services.py) | R717–781.5 to 3500 | Continue from the tray end to the panel, leaving the existing payload in place. |
| [Long strips](../../../tools/long_strip_endcap/export.py) | R1144–1169 to 3500 | Fan inward downstream of the last disc and keep clear of the short-strip feeds. |

The three bridges and redistribution from the original azimuths into
14 slots remain to be designed. Rotate the patch centres with the proposed
slot directions. They retain at least 22.5° centre spacing, but individual
faces can cross a nominal sector boundary. Include those seams in the
bridge and mounting study. No upstream capacity improvement is assumed.

### How much material?

**INFERENCE for sizing.** The panel estimate covers supports, insulation
and contacts as equivalent sheets. No connector family is selected. The
nominal sheets are 1 Al, 2 polyimide and 0.035 Cu. For a normal hit use
Σ thickness / X₀. For mass multiply each sheet thickness by its density,
face area and panel count. Half and twice the nominal material illustrate
sensitivity. These are design trials, not statistical errors.

| Per end | Half | Nominal | Double |
| --- | ---: | ---: | ---: |
| 14 panels, kg | 1.77 | **3.54** | 7.08 |
| Normal hit on one panel, % X₀ | 1.03 | **2.07** | 4.14 |
| Normal area average across R700–1000, % X₀ | 0.39 | **0.78** | 1.56 |

**FACT.** Density and radiation-length rows in the PDG tables, indexed
by [source ID](../../../reference/manifest.yaml), supply these pure-material
proxies. They do not describe a finished connector.

| Material | g/cm³ | X₀ mm | Source ID |
| --- | ---: | ---: | --- |
| Al | 2.699 | 88.97 | SRC-PDG-ALUMINUM-2025 |
| Cu | 8.960 | 14.36 | SRC-PDG-COPPER-2025 |
| Polyimide | 1.420 | 285.7 | SRC-PDG-MATERIALS-DES002 |
| Fused silica | 2.200 | 122.9 | SRC-PDG-FUSED-SILICA-2020 |

**The onward cables dominate this trial.** Use [792 short-strip optical
groups](../DES-043/integration/summary.json) and [604 long-strip harnesses](../DES-023/inventory.json.gz)
per end. Use the [DES-043 fractions](../../../detector/config/short-strip-des043.json)
and the long-strip 48-strand core, coating and jacket recipe. For pixels
add the [barrel terminal links](../DES-012/PR34/engineering/screening.json)
to one uplink and one command for each of the 1156 inherited disc modules
per end. That gives 5328 / 5396 mm² of negative / positive reference
link footprint. These are [frozen global allowances](../DES-019/service-accounting.json),
not a fresh DES040 netlist. Apply the [pixel cable mixture](../../../detector/config/pixel-detector-balanced.json)
as a sensitivity only. No active conversion or power for it is assumed.

For each constituent multiply its cross-section by the 7.325 m route
length from the patch output to R5950. Gross strip signal material is
143 kg/end. Including the pixel proxy gives **200 / 201 kg** on the
negative / positive end. The radial run at R2000 gives **0.83 / 0.84%
X₀** averaged over azimuth for a normal crossing, from Σ(area / X₀) /
(2πR). Local bundles concentrate material. Do not add this average to
the panel hit or interpret either as a track integral. These gross figures
omit upstream bridges, replacements, slack, outer wrap, clamps, power,
cooling and receiving hardware. Merely extending the two strip power
copper sets by 100 would add 14.7 kg/end at 25.22 and 6.14 mm² per feed.

### A route worth building in one sector

**NODD DESIGN CHOICE.** Use a separate angular slot in each ordinary
sector. Continue at R850 to u4150, turn radially out at u4300, then
turn along z onto R3039.5 by u4450. Both bends have trial radius 150.
This clears the vessel end at 3850 and ECAL barrel end at 4100. At
u5825 follow an R400 bend to the radial exit at u6225 and stop at R5950.
The onward receiver is open. A straight radial route through cyan would
strike the HCAL Barrel starting at apothem 3130.

**INFERENCE.** Reserve OD90 with 80 usable diameter and 20 external
allowance. Offset the centre by 470 in arc length at R3039.5. The
[ordinary ECAL lane](../service-sector/README.md) spans ±350 and the
sector ±597. The projected clear margins after the allowance are 55 and
62. The ±550 utility lanes fail, so exclude sectors 0 and 8. This only
screens the slot at the side lane. Validate actual 3D sweeps against
collector takeoffs, supports, neighbouring sectors and ports.

With ideal redistribution, round each source count up separately.
The busiest patch needs 101 strip packages at OD3.6 and 386 pixel
equivalents at 1 mm². At trial pitches of 10 and 5 that takes 198 of
432 cells. With 25% spare, 1768 mm² fits 2011 mm² at 40% fill.
Doubling just the pixel demand requires 2250 and **fails**. Test the
existing pixel bottleneck, bend radii, actual grouping, insertion access,
signal integrity and radiation tolerance before reserving these corridors.

## 2 · Cyan can accommodate a local step only with a route

The low-radius [F1 collector](../combined-calo/interfaces.md) leaves 60
to the warm face. A rigid ECAL endcap shift inward is bounded by **40**
if 20 is retained. The physical tube and its allocation are distinct.
Moving ECAL alone leaves the overall detector length unchanged.

A 100 inward step at the outer turbine would start the warm exterior at
4400 and sampling at 4510, leaving the inner wheels fixed. The trial
R150 cable bend still clears the new outer corner by **7.3** beyond the
65 protected radius. R400 there gives a signed margin of −96.0. Its centreline enters
the vessel. Subtract the corner-to-centre distance and the protected
radius from the bend radius when the corner lies opposite the arc.
Keep the common bath, radial wall transitions, wheel supports, rear
takeoff and maintenance under review. The 10 gap between wheels cannot
be assumed to fit a new independent vessel.

## 3 · Magenta can buy depth more readily than length

Advancing the entire HCAL Endcap by δ moves the latest service turn from
5870 to 5870 − δ. The earliest stays at 5790. Keeping the full range
allows **zero** advance. Keeping only 50 for access permits **at most 30
per end**, consuming the remaining margin and requiring a new turn setting
and interface checks. This is a bound on the HCAL body. The forward
coolant turn still reaches u9074. See [the coupled interface](../hcal-interface/README.md)
and [forward envelopes](../combined-calo/results.json).

**NODD DESIGN CHOICE for testing.** Keep the old stack. Add complete
43 mm periods at apothems 300–2800. Reserving 120 for access plus 20
clearance leaves floor((508 − 140) / 43) = **8 periods**. The first face
would be at 5824, leaving 164 behind ECAL. The outer polygon corner is
2855 against the protected bus edge at 2969.5. Only 2 remains at the
bore to the R298 forward reservation. The 120 is a sensitivity borrowed
from the [Barrel collector](../service-sector/hcal.md), with no Endcap
hardware allocation established.

Eight uncut 30 mm plates would represent about **46.5 t of steel per
end** before frames, seams or cassettes. This uses the
[Steel235 model](../../../tools/hcal_response/model.py) at 7.85 g/cm³
and polygon area 16 tan(π/16) × (2800² − 300²). The [six-bit layer field](../../../tools/hcal_response/model.py)
already uses 0–63. Additional periods require a new identifier allocation
and downstream readout tests. They leave the outermost z unchanged.

## Can a step preserve X₀ or interaction lengths?

[![Envelope path changes for three test modifications](paths.png)](paths.svg)

[SVG](paths.svg) · [PNG](paths.png)

**INFERENCE.** Slide the entire outer wheel or inner HCAL section
forward, removing the same extent at its back. A ray at fixed |η|
moves to smaller R at the new front. Some rays enter through the inner
edge and lose the rear path. For each region intersect its u interval
with [Rmin sinh|η|, Rmax sinh|η|] and divide the nonnegative span by
tanh|η|. The central ray misses. Use the HCAL face and the corner
scaled by 1/cos(π/16). Symmetry makes the proxy identical at both ends.

| Trial, 4101 points at Δ&#124;η&#124; = 0.001 | Shorter paths | Largest envelope loss |
| --- | ---: | --- |
| ECAL outer wheel, 650 retained, 100 inward | 147 | 105.0 mm at 1.861 |
| HCAL fixed-depth inner section, 344 inward, face | 427 | 344.4 mm at 3.718 |
| Same, corner | 427 | 344.4 mm at 3.698 |
| HCAL eight extra periods, face and corner | 0 each | 0 |

These are lengths through geometric envelopes. The HCAL interval includes
the backing and treats the bore as a sharp polygon. No constituent X₀,
interaction length, active fraction or shower equivalence follows from
the screen. Before reducing z, compare signed η and φ maps of passive
and active paths in DD4hep with services included, test seams and displaced
controls, then repeat matched showers. Preserve the baseline until that
comparison and engineering review are complete.

## Reproduce

From the repository root, run the deterministic, offline calculations
and regenerate the plots. The original screen used Python 3.14.6.
The figure environment used Matplotlib 3.11.2 and NumPy 2.5.4.
No random sampling, native construction or transport is involved.

```sh
python3 -B tools/layout_interfaces/screen.py
MPLBACKEND=Agg python3 -B tools/layout_interfaces/figures.py
python3 -B -m unittest discover -s tools/layout_interfaces
```

The [input note](../../design/inputs/DES-003-layout-174.md) records the
base revision and attachment digest. The [script](../../../tools/layout_interfaces/screen.py)
reads the signed service counts and checks the source hashes of the
selected drawing. Tests use a 10⁻⁷ mm loss threshold and check replay,
the failing load and corner controls, and vector figures.
