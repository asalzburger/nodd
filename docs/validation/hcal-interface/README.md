# HCAL Barrel and Endcap around the E/600 service turn

**[ADR-013 parent geometry](../../decisions/ADR-013-combined-calorimeter-baseline.md) · DD4hep PROTOTYPE · 18 December 2026**

[Design choices](../../design/inputs/DES-046-paired-faces.md) ·
[Reproduction](reproduce.md) · [Native evidence](results.json) ·
[Parent geometry](../stepped-hcal/README.md)

**[ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md) now refines both Barrel bends. The parent extends 52 barrel layers and adds four endcap periods.**
The outer opening shrinks from 600 to **340 mm**. At small radius the
endcap starts **172 mm earlier**. This pair preserves the 20.3 mm central
ECAL–HCAL clearance, E/600 ECAL, F1 forward systems and 30 mm of turn
position range after the access allowance. It adds **271.67 t** and
**723,072 channels** relative to #171.

[![R–Z overview and service bend](layout.png)](layout.svg)

[Layout SVG](layout.svg) · [PNG](layout.png)

[Follow-up comparison of gradual HCAL Barrel lengths](../hcal-gradual/README.md)

## How the faces fit

**FACT about this implementation.** Write u = |z|. All dimensions
below are mm. R denotes apothem at the sector face. Both ends have the
same envelope. The [CMS precedent](../stepped-hcal/exit.md#cms-precedent)
motivates routing across a shaped boundary. A straight 53° passage
would need 1944 in u. We keep the existing curved exit and fit whole
modules around it.

* **HCAL Barrel** retains the central 11 layers up to u3140. Of the
  60 longer layers, the first eight stop at u5740. Layers 8–59 now have
  45 rows each. New centres are at ±5720 plus the existing axial phase.
  The outer end flanges move to u5980–6000. There is one rear cover.
  The outer apothem remains 5720.
* **HCAL Endcap** keeps the full stack at u6340–8930. Ahead of it, four
  43 mm periods use 30 mm steel, a 12 mm cassette and 1 mm allowance.
  Each has its own frames, four quarter plates, a 300 bore apothem and
  whole carriers. The old stack supplies the backing. This leaves 10 to
  the R290 core, 3 to the R297 jacket and 2 to its R298 reservation in
  the [forward interface study](../combined-calo/interfaces.md).

| Layer ID | Front u | Outer apothem | Quarter phase | Carriers per end |
| ---: | ---: | ---: | ---: | ---: |
| 60 | 6168 | 3010 | 0° | 236 |
| 61 | 6211 | 3050 | 22.5° | 240 |
| 62 | 6254 | 3100 | 45° | 248 |
| 63 | 6297 | 3180 | 67.5° | 260 |

At a sector face the axial opening is 557 over R3130–3180, 600 over
R3180–3474 and 340 over R3474–5710. Corners extend farther radially.
The drawing overlays external services. Only detector solids and
in-cassette equipment contribute to the DD4hep material results.

## Joint optimisation

**NODD DESIGN CHOICE.** Maximise complete extra rows, then usable turn
range, then the number of extended layers. For each range choose the
largest complete endcap envelopes on a 10 mm apothem grid. This rewards
access before marginal coverage. Mass and cost carry no penalty in this
bounded search. Four periods exhaust the six-bit endcap layer field.

**INFERENCE.** The [solver](../../../tools/hcal_interface/faces.py)
tests 60 barrel partitions for each of one and two extra rows per end.
55 of 120 survive the [access test](../service-sector/README.md).
The OD100 jacket follows a 400 radius turn from R3039.5 at u = t,
ending at R3439.5 and u = t + 400, then runs radially to R5950.
Keep 20 clear on both sides. The 120 deep collector ends at u5860 or
u6120. For split apothem S and outer half-length H the bounds are

```text
earliest t = max(5780, H + 120 − sqrt(330² − max(3439.5 − S, 0)²))
latest t   ≤ 6340 − 470 = 5870
plate apothem at front U ≤ cos(π/16) × (3439.5 − sqrt(470² − (U − latest t)²))
```

The 5780 bound comes from the ECAL connection. The original inner
collector corner clears throughout. The barrel constrains the inside of
the bend. The latest turn sets the tightest limit on each endcap corner,
including its frame. Subtract 10 for motion and 40 for withdrawal from
the interval. The remaining range is distinct from the clearance at a
particular position.

| Quantity relative to #171 | Selected | Tighter control |
| --- | ---: | ---: |
| Extended layers / split apothem | 52 / 3474 | 55 / 3345 |
| New endcap apothems | 3010, 3050, 3100, 3180 | 3030, 3070, 3130, 3210 |
| Allowed t | 5790–5870 | 5803.820–5854.467 |
| Range after access | **30** | **0.647** |
| Extra mass, both ends | 271.671 t | 281.703 t |
| Extra carriers / boards | 12,112 / 21,792 | 12,640 / 22,688 |
| Extra channels | 723,072 | 751,680 |
| Added local heat at 2 / 100 / 1000 μA per device | 67.41 / 70.39 / 97.72 kW | 70.25 / 73.34 / 101.76 kW |

The tighter control extends as many layers as the 50 allowance permits
and uses the rounding margin from the plate corners. Both retain t = 5825.
The selected jacket clearances there are 38.53 and 55 to the two
collectors, 54.92 to the nearest new plate and 65 to the original endcap.
At the allowed extremes the limiting clearance is 20.

**Adverse cases.** Extending 56 layers misses access by 0.0104.
Two extra rows miss by at least 230. Advancing a full-radius plate to
u6297 leaves 22 at the nominal turn but fails access by 13.
Increasing collector depth to 160 or 200 leaves deficits of 10 or 50.
The selected barrel adds 209.99 t and both endcaps together add 61.68 t.
Loads exclude external routing, power distribution and structural additions.

## What the native scans establish

[![Paired changes in depth and scintillator path](paths.png)](paths.svg)

[Material maps SVG](paths.svg) · [PNG](paths.png)

Each geometry uses the same 45,210 finite paths. On the 40,278 regular
entries no sampled loss exceeds 10⁻⁷ in the recorded units. The selected
pair adds interaction depth on 19,088 entries and scintillator on 15,989.
These counts depend on the angular grid.

| Absolute η | Median added interaction lengths | Median added scintillator | Rays gaining scintillator |
| ---: | ---: | ---: | ---: |
| 1.00 | 1.571 | 14.88 mm | 98 / 98 |
| 1.26 | 1.345 | 5.76 mm | 81 / 98 |
| 1.28 | 1.069 | 0 mm | 35 / 98 |
| 1.30 | 0.403 | 0 mm | 0 / 98 |
| 1.60 | 0.853 | 6.51 mm | 92 / 98 |

At 1.28 the tighter control gains a median 15.44 mm on 98/98 rays.
At 1.30 it adds 1.285 interaction lengths and a median 5.91 mm of
scintillator, with 78 of 98 rays gaining active path. Neither pair
adds active path at the six grid points from 1.32 through 1.42.
Existing sampling remains.

**Navigation limitation.** Six diagnostic azimuths are excluded from
regular summaries. At exactly 11.25° the unchanged ECAL sampling
differs from #171 at η = ±0.16 and ±1.00 for the selected geometry.
At 191.25° it differs at ±0.98 for the tighter control. All 80 nearby
controls per geometry recover identical ECAL sampling. Keep the
[parent anomalies](../stepped-hcal/README.md) open too. Treat these
exact-boundary differences as unresolved navigation effects.

## Readout and remaining decisions

Both variants pass the 0.001 mm overlap check. All 356,496 pre-existing
carrier keys and transforms in systems 13 and 14 agree. All 2,714 parent
point IDs survive ROOT I/O. A point in every new carrier agrees with its
predicted raw and cell ID. Barrel rows append in ID order. Endcap layers
are traversed as **60–63, then 0–59**. Code assuming 60 layers or
monotonic ID order needs updating.

1. Engineer the two-plane collector, central feed, crossed services,
   cooling and support loads. Check assembly, extraction and azimuthal
   packing with the forward reservations in place.
2. Resolve seam navigation and verify reconstruction layer order.
3. Run matched Geant4 showers through both signs and seam offsets,
   especially around |η| = 1.26–1.52. Compare leakage, response tails
   and active energy with #171. These geometry scans do not measure
   shower performance. Production and engineering approval remain open.
