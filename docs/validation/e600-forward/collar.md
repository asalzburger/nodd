# Three collar options for E600

**DRAFT / isolated PROTOTYPE · 2026-12-17 · DES-039 and ADR-010.** All distances are mm, with `u = |z|`. Dimensions and placements are proposed nODD choices. No changes to the maintained geometry or sign-off follow from this study.

**Model facts.** At `a145c72383c5091dc8860cdd1d386523de29aaf6`, [E-600](../service-sector/results.json) retains the ECAL front at 4500, rear at 5660 and HCAL front at 6340. The [forward interface study](../coupled-calorimeters/interfaces.md) shows why the existing collar conflicts with ECAL. Keep the [DES-039](../../design/DES-039-common-forward-calorimeter.md) main body at 4850–6650 with R50–290 and separate the collar signals as proposed under [ADR-010](../../decisions/ADR-010-common-forward-calorimeter.md). The [numerical inputs](../../../tools/forward_calorimeter/inputs.json) and [model](../../../tools/forward_calorimeter/model.py) govern the component comparisons.

| Option | Body u | Sampling u and R | Collector u | Consequence |
| --- | ---: | --- | ---: | --- |
| F1, translate | 3950–4390 | 3960–4060, R55–430 | 4390–4440 | 60 to ECAL. Extend the service connection 410 to the core front. Check upstream interference and loss at the inner edge. |
| F2, narrow | 4350–4790 | 4360–4460, R55–261 | 4790–4840 | R281 leaves 20 to the ECAL vessel. The collector must reach the R294 pipe centre before the R290 core, with 10 axial clearance. |
| F3, ECAL pocket | 4400–4840 | 4410–4510, R55–430 | 4840–4890 | Enlarge the ECAL entrance to R470 through u4910. The R450 package and collector have 20 radial clearance and the collector ends 20 before the step. |

**Inference.** F1 loses the collar's η5 ray even at the back, where `4060/sinh(5) < 55`. F2 loses lower-|η| acceptance. F3 removes at least the nominal ECAL sampling intersection R410–470, u4610–4910. The opening also displaces the inner wall, vacuum, bath and wheel support. The bore alone understates the lost material if shell thicknesses are retained. Each option needs signed trajectories, separate subsystem deposits and a new pipe, support and withdrawal assessment.

## Narrow cartridge and services trial

**Proposed nODD design choice.** Keep the 440 package, 100 tungsten–quartz sampling, 5 pitch and 50 short-fibre offset. Retain the 16 sectors, three radial bands and both populations to isolate the aperture change. Split R55–261 at 125 and 195 into comparable widths. Place six 30-square cartridges per sector at R95/128/161/194/227/260. The original first row preserves angular clearance. A 33 pitch leaves 3 between rows. Preserve the 8 radial cradle allowance, 12 outer sampling shell, 2 rear shell and 2 cover, with rear closure reaching R271. Run OD6/ID4 coolant at R275, between R271 and the rear shell starting at R279. Put the feed in the cooling bay after the sensors. In F2 the outer sensor corners extend into the same radial band, so a pipe continuing through the cassette is excluded.

Use the [component calculation](../../../tools/forward_calorimeter/e600_collar.py) for the full and narrow finite lattices. The [DES-039 inputs](../../../tools/forward_calorimeter/inputs.json) place the **full coolant at R444**. The older routing sketch starts at R435. Here the full collector connects R444 directly to R294, retaining two 18-radius quarter turns and adjusting the straight section. In F2, the R275 to R294 outward shift is too small for those two quarter turns. Instead use two equal opposite arcs of radius 18 and angle `acos(1 − 19/36)` with axial tangents at both ends. Centre both transitions within the 50 collector. The outlet extends to R297, so the 20 radial clearance of the narrow housing does not apply to the services. Keep the R290–298 service neck and distinct supply, return, dry purge and electrical azimuths. The full collector crosses alongside the core in F3, so all occupied surfaces there must stay outside R290. The OD6 supply and return alone span R291–447 in the full collector, and R272–297 in F2. The latter must complete its turn upstream of the core.

The collar uses the same thermal stresses, conversion loss and water-equivalent assumptions as DES-039. Exclude beam heat, external plant and pipes from the local electronics heat prediction. Partial mass omits detailed readout, connectors, fanout, service lines and external mounts. A positive endpoint or bend margin does not qualify fibre crossings, attenuation, seals, installation access, structural strength or hydraulic performance.

## Recomputed component comparison

**Inferences per end.** The [generator](../../../tools/forward_calorimeter/e600_collar.py) rebuilds every long and short site with the finite hole and seam cuts, recomputes the optical endpoint map and checks each buffered endpoint against its assigned pixel. It uses the existing material and thermal formulas. The fanout length is the sum of sampled 220 mm bay routes, excluding the fibres within the tungsten.

| Quantity | F1 and F3 full | F2 narrow |
| --- | ---: | ---: |
| Fibres, long + short | 11406 + 11406 | 4070 + 4070 |
| Signals / physical pixels | 96 / 1536 | 96 / 1536 |
| Fibres per signal, min–max | 113–344 | 45–121 |
| Peak fibres per pixel out of 25 | 22 | 8 |
| Minimum buffered endpoint margin, mm | 0.600 | 0.600 |
| Cartridge corner to rear housing, mm | 12.741 | 3.591 |
| Fanout length, m | 5240.54 | 1822.58 |
| Minimum individual bend radius, mm (70 required) | 73.27 | 114.14 |
| Tungsten / aluminium, kg | 1079.30 / 24.47 | 386.32 / 14.32 |
| Partial mass including quartz and buffer, kg | 1105.17 | 401.14 |
| Area-averaged sample X₀ / nuclear λ | 28.002 / 0.989 | 28.004 / 0.989 |
| Heat, nominal / stress, W | 109.47 / 458.49 | 109.47 / 458.49 |
| Ideal flow, nominal / stress, g/s | 8.72 / 36.53 | 8.72 / 36.53 |
| Each coolant turn / intervening radial straight | 90° / 114 mm | 61.82° / 0 mm |
| Axial drift / minimum elbow face margin | 36 / 4 mm | 31.73 / 6.13 mm |

F2 saves 704.03 kg of accounted mass per side. Its retained channels leave the electronics heat and nominal data demand unchanged. The area-averaged depths are similar because the pitch and sampling length are fixed. The angular limits differ substantially. For a point at the interaction point, full axial traversal of the sampling envelope spans `asinh(u_back / R_outer)` to `asinh(u_front / R_inner)`. This gives |η| = 2.941–4.970 for F1, 3.532–5.066 for F2 and 3.046–5.077 for F3. In particular F2 has no sampling intersection below 3.510. An aligned clamshell seam still gives zero matrix depth in every case. Neither a collar gap nor a collar interception establishes the response of the combined calorimeters.
