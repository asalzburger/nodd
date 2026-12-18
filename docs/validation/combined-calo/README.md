# E/600 and F1 in a common DD4hep geometry

**Follow-up.** [The HCAL Barrel with a stepped profile](../stepped-hcal/README.md) reduces the central gap with short HCAL layers. The original F1 geometry below remains the control.

**DRAFT / PROTOTYPE** · 17 December 2026 · [ADR-012](../../decisions/ADR-012-e600-f1-calorimeters.md) · [Reproduce](reproduce.md) · [Results](results.json)

**F1 closes the regular-grid sampling gap in the assembled calorimeters.**
The 90° seam remains open. At |η| = 3.4 the median forward sampling depth
rises from 0 to 28.60 radiation lengths, while the median straight path in
silica remains zero. A particle crossing tungsten can miss every fibre.
The next physics check needs showers on and off the seam.

![E/600 R–Z layout, forward sampling and the proposed barrel service routes](overview.svg)

[PNG overview](overview.png) · [Vector overview](overview.svg)

## What occupies the barrel gap?

**In both DD4hep models the 488.3 mm radial gap contains air.** Panel C
shows where the proposed ECAL services would run. The warm barrel ends at
R2641.7 mm and the nearest HCAL face starts at R3130 mm. The central span
has no assigned continuous fill. Near each end, the dashed routes carry
cryogenic lines, warm water, power and readout from the side of the ECAL
toward the 600 mm exit. The [service allocation](interfaces.md#barrel-service-space)
explains why the full gap cannot be counted as free clearance.

## Matched comparison

Each case loads the restored 400 mm LAr ECAL, the 43-row HCAL barrel and
the 60-layer HCAL endcaps at 6340–8930 mm in **one** air world. The 600 mm
HCAL exit begins at 5740 mm. Both ends include the forward core. F1 adds
the R50–450 mm collar at |z| = 3950–4390 mm and its coolant.
F0 removes these together. The [interface ledger](interfaces.md) distinguishes
installed hardware from unresolved service reservations.

| Native result, both ends | F0 control | F1 selected |
| --- | ---: | ---: |
| Placed nodes including world | 99,982,372 | 100,122,792 |
| Distinct mothers tested | 10,699 | 10,708 |
| Overlaps or extrusions reported at 0.001 mm | 0 | 0 |
| Forward silica fibres checked | 48,648 | 94,272 |
| Coolant bridge points checked | 12 | 40 |
| Forward mass including coolant, kg | 9,690.40 | 11,923.14 |
| Synthetic point IDs read back through ROOT | 2,671 | 2,685 |
| No EM sampling, 3.20–3.60, out of 4,018 regular rays | 3,332 | 0 |
| Median total X₀ / interaction lengths in that band | 119.08 / 12.98 | 147.47 / 13.96 |
| Cross silica, 3.25–3.58, out of 3,332 regular rays | 0 | 446 |
| No EM sampling at φ = 90°, 3.25–3.58, out of 68 probes | 68 | 68 |

The **2,232.74 kg** increase covers both ends and the extra coolant hardware.
The ECAL and HCAL material inventories match between cases. Bare collar
coolant clears the HCAL bore by 3 mm. The R298 reservation leaves only 2 mm.
The overlap screen does not qualify mounting or motion.

![Signed material and sensitive path maps](material.svg)

[PNG maps](material.png) · [Vector maps](material.svg)

## Native readouts and checks

| Collection | System | Physical sensitive placements in F1 | Logical cells in F1 |
| --- | ---: | ---: | ---: |
| LArBarrelHits | 10 | 27,456 | 1,979,328 |
| LArEndcapHits | 11 | 9,856 | 1,203,200 |
| HCALBarrelHits | 13 | 245,616 | 13,882,464 |
| HCALEndcapHits | 14 | 110,880 | 7,983,360 |
| FCALHits | 15 | 94,272 | 94,272 |

All descriptors start with the low eight system bits. The standalone FCAL
system 10 would collide with the ECAL barrel. Its [reversible remap](forward.md)
preserves side, component, sector, ring, population and fibre. Every forward
placement, packed ID, centre and sensitive point was checked in the combined
world. ECAL and HCAL channel counts come from the source segmentations.
Their physical multiplicities were counted natively. Synthetic probes used
all five readouts and round-tripped raw and segmented identifiers through
a ROOT tree. Transported hit collections still need validation.

## Why the totals differ from the forward study

Each case has 45,210 ray records. The 30,910 forward records share the
[previous study](../e600-forward/README.md) grid. ECAL and HCAL totals
agree with the separate scans within 3 × 10⁻¹⁰ X₀ and 4 × 10⁻¹¹ interaction
lengths. Forward silica paths agree within 10⁻⁹ mm. DD4hep derives material
lengths from the recipes. For tungsten this gives 103.43 mm per interaction
length versus the earlier fixed 99.46 mm. F1 differs by up to 0.0159 X₀
and 0.503 interaction lengths. Applying the old lengths to the same forward
steps brings both residuals below 4 × 10⁻⁹. The maps use the native values.

## Next decision

Keep F1 as the working geometry. Resolve external routing, bore tolerances
and downstream machine hardware. Exercise saved hits and joined energy
accounting with matched F1/F0 particles across the shoulder, seam and forward
transition using the [pilot protocol](../coupled-calorimeters/protocol.md).
The maintained detector, calibration and review states are unchanged.
