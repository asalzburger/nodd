# Connected ECAL and HCAL service sectors

**PROTOTYPE · 17 December 2026 · DES-032 / DES-033 / DES-046**

**Carry 550 and 600 mm into mechanical review.** At 550 mm all three
exit bends fit the nominal assumptions. Only C retains room for the extra
50 mm access and motion test. At 600 mm all three pass that test, at a
cost of 100 mm more detector length than 550 mm. No option clears every
cold-side and hydraulic question. Retain 500 mm as a control.

This is the service part of [Step 4](../../design/inputs/DES-032-reduced-gap-development-plan.md)
after [the five-pair study](../coupled-calorimeters/README.md). The
[design input](../../design/inputs/DES-032-connected-service-sector.md) distinguishes
inherited model inputs and new **nODD design choices**. All calculated values
below are **inferences** conditional on those choices. No production change,
human sign-off, rebuilt forward region or shower result is implied.

[![Nominal and stressed turn budgets and length savings](figures/comparison.png)](figures/comparison.svg)

[Comparison SVG](figures/comparison.svg) · [PNG](figures/comparison.png) ·
[Numbers and interventions](results.json) · [ROOT checks](native.json)

## What moves together

Use outward u = |z| in mm. H is the end of the HCAL barrel. W is the distance
from H to the HCAL endcap front. Its back is H + W + 2590. Full savings are
twice the difference from the reference A back at 9350. The ECAL gap is a
different dimension, measured from the warm barrel end at 4100. At fixed
pair we move the HCAL endcap only. Each row below includes both signed ends.

| Pair | ECAL gap | ECAL rear | H | W | HCAL front | Turn start range past H | Nominal slack | After extra 50 | Full length saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C | 400 | 5660 | 6000 | 500 | 6500 | 20–30 | +10 | −40 | 520 |
| C | 400 | 5660 | 6000 | 550 | 6550 | 20–80 | +60 | +10 | 420 |
| C | 400 | 5660 | 6000 | 600 | 6600 | 20–130 | +110 | +60 | 320 |
| D | 660 | 5920 | 6000 | 500 | 6500 | empty | −10 | −60 | 520 |
| D | 660 | 5920 | 6000 | 550 | 6550 | 40–80 | +40 | −10 | 420 |
| D | 660 | 5920 | 6000 | 600 | 6600 | 40–130 | +90 | +40 | 320 |
| E | 400 | 5660 | 5740 | 500 | 6240 | empty | −10 | −60 | 1040 |
| E | 400 | 5660 | 5740 | 550 | 6290 | 40–80 | +40 | −10 | 940 |
| E | 400 | 5660 | 5740 | 600 | 6340 | 40–130 | +90 | +40 | 840 |

[![Paired service routes for the 550 mm exit](figures/routes.png)](figures/routes.svg)

[Routes SVG](figures/routes.svg) · [PNG](figures/routes.png)

### How to read the exit test

The two sources join the same annular corridor in separate azimuthal planes.
The barrel starts at (u,R) = (3000,2547), runs 100 axially and uses opposing
400 radius arcs to reach R3039.5 before u4000. The endcap starts radially
300 before the warm rear at R2639.5. Its quarter turn reaches the same bus
100 past the rear. Both follow a common turn station at H + t and turn
outwards through 90° to R3439.5, continuing to the R5950 handoff.

For the limiting OD100 envelope and a 20 allowance, the straight connection
requires t ≥ rear + 100 + 20 − H. Also require t ≥ 20. A conservative
HCAL exclusion extends from R3130 through depth d past H. Its corner must
remain inside the exit circle by 50 + 20, giving
`t ≥ d − sqrt(330² − 309.5²)`. The opposing endcap limits
`t ≤ W − 400 − 50 − 20`. The signed slack is the upper bound minus the
largest lower bound. The drawing uses the interval midpoint, or the lower
bound if empty. D/E at 500 have 10 actual face clearance against 20 required.
They can be drawn without a solid collision.

[![All nine equal-aspect exit cross sections](figures/exits.png)](figures/exits.svg)

[Exit detail SVG](figures/exits.svg) · [PNG](figures/exits.png)

The HCAL fixture uses d = 120. Increasing d to 160 or 200 raises the lower
bound to 45.50 or 85.50 for all pairs. At 200 even 550 is short by 5.50.
The separate access stress debits 10 for relative motion and 40 for
withdrawal from the nominal interval, allowing the turn to be repositioned.
It is an axial budget test. It does not simulate moving equipment, allocate
thermal contraction by material or prove access in the drawn midpoint pose.

## Connections and remaining work

[![Ordinary and utility station packing](figures/stations.png)](figures/stations.svg)

[Station SVG](figures/stations.svg) · [PNG](figures/stations.png)

* **ECAL.** At each end, 14 ordinary stations, barrel utility 0 and endcap
  utility 8 carry two OD80 nitrogen jackets, two OD25 water envelopes and
  one equivalent cable loom per source. The utility source adds four OD100
  LAr envelopes. The [original station budget](../../../tools/lar_calorimeter/services.py)
  gives the loom area at 40% fill and the independent packed-area test.
  Ordinary and mixed stations occupy 61,302 of 98,000 and 139,842 of
  154,000 mm² respectively. Combining both utilities needs 218,382 mm².
  The drawing uses physical pipe envelopes plus the packed loom. It does
  not distribute the remaining packing allowance around each pipe.
* **Separation.** Interleave sources with a trial 4 mm skin gap. At equal
  source use the chord at the smallest radius. Across sources the barrel is
  already at R3039.5 or beyond near the endcap, so its distance to the other
  azimuthal plane is at least 3039.5 sin(Δφ). The earlier barrel section
  is over 1500 mm away axially. Check every pair, including non-neighbours.
  The narrowest bus edge margin is 20.43 mm. A 4 mm relative positioning
  error can consume the local line gap. Clamp, insulation and vibration
  allowances require review.
* **Cold ports.** The [wall and hardware screen](ports.md) finds 0/6/3 barrel
  board contacts and 1/2/2 nitrogen branch conflicts. Clearing ten board
  slots retains capacity on paper. The original branches still need headers.
  The endcap OD100 setback must be **at least 296.14** for 20 clearance
  at every corner and **at most 290** at the support. The 300 trial leaves
  only 10 there. A formed nozzle, local recess or revised support is needed.
  External trajectories begin at proposed takeoffs. Seals, upstream
  collectors, active wiring and the warm-water transition remain open.
* **Material.** Only the [inherited nitrogen pipe](../../design/inputs/DES-032-routing-dd4hep.md)
  has assigned material along these ECAL paths. Multiply the two supply/return
  lengths per source by π(10² − 9²) and π9² mm², then by 7.84 and 0.02 g/cm³
  respectively with unit conversion. A C/550 station gives 9.779 kg steel
  and 0.106 kg core. This is a gross path inventory. Remove displaced
  material and replaced branches before integrating it. Other envelopes,
  supports, joints and wiring have no added mass credit.

[![Signed HCAL service faces at layer zero](figures/collector.png)](figures/collector.svg)

[HCAL SVG](figures/collector.svg) · [PNG](figures/collector.png)

* **HCAL.** The [collector model](hcal.md) connects 623 branches per end in
  one 60-layer sector across 45 rows for C/D and 43 for E. Supply enters
  at negative z and return leaves at positive z. Twenty-two feeds per end
  terminate directly at the trunk. Connector, support and access boxes
  clear the pipe capsules by at least 9 mm. Even nominal series pressure
  examples reach 36.19 bar for C/D and 31.63 bar for E. Compare parallel
  circuits and larger bores before retaining this topology. The connector
  boxes do not establish a power or signal path. Flange strength, leak
  isolation, fittings, endcap services and outside receivers are open.

## Reproduction and evidence boundary

Run from the repository root. Use Python 3 for the source-level model and
tests, the existing ROOT 6.40.04 environment for native geometry, and the
existing NumPy 2.5.4 / Matplotlib 3.11.2 environment for plots.

```sh
python3 -B tools/hcal_response/sector_model.py
software/env/run.sh python3 -B tools/hcal_response/sector_native.py
MPLBACKEND=Agg python3 -B tools/hcal_response/sector_figures.py
python3 -B tools/hcal_response/test_sector.py
```

The [generator](../../../tools/hcal_response/sector_model.py) writes full
route primitives and sector-local HCAL endpoints to ignored
`build/sector/routes.json`, `hcal-6000.json` and `hcal-5740.json`.
The [native script](../../../tools/hcal_response/sector_native.py) writes
`build/sector/exit.root`. Nine spatially separated fixtures each contain
three representative stations per end. Exact TGeo tubes and tori include
3420 jacket segments, nested steel and nitrogen where specified, and
conservative HCAL annular exclusions through R5950. ROOT found no overlaps
at 0.01 mm tolerance. All 13,500 centre and steel probes at segment midpoints
and 0.01 mm inside either end resolved correctly. Shape capacities reproduce
the analytic masses to 10⁻⁹ relative before rounding.

The native scene excludes the ECAL walls and internals screened in
[the port calculation](../../../tools/hcal_response/sector_ports.py)
and represents the [HCAL network](../../../tools/hcal_response/sector_hcal.py)
by its bounding zone. The detailed graph and finite exclusions are separate
source-level tests. ROOT navigation and sampled overlap checks cannot prove
a sealed, installable assembly. No transport, detector material map update or
physics selection was performed. Review the support and manifold revisions
with CaloTech and SysArch before proceeding to integrated geometry.
