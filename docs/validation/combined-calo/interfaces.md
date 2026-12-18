# Clearances and service ownership

**DRAFT / PROTOTYPE** · [ADR-012](../../decisions/ADR-012-e600-f1-calorimeters.md) · 17 December 2026

The [independent envelope check](../../../tools/combined_calo/interfaces.py) uses
the design inputs at `24a6e0b15c5ae0bc3c536766c73390105e459973`. The
[native checks](README.md) test the instantiated geometry separately.
All dimensions below are in mm. Use u = |z|. A rotation of π about x maps
the forward assembly to the other end and reverses the local azimuth.

| Component | Radial extent | Axial extent |
| --- | --- | --- |
| Warm ECAL barrel | 1700–2641.7 | 0–4100 |
| Warm ECAL endcaps | 301–2949 | 4500–5660, sampling at 4610–5260 |
| HCAL barrel | Apothem 3130–5720, maximum corner 5832.061 | 0–5740, 43 rows |
| HCAL endcaps | Apothem 300–5710 | 6340–8930, 60 layers |
| Common forward core | 50–290 | 4850–6650 |
| F1 collar | 50–450 | 3950–4390, sampling at 3960–4060, collector to 4440 |
| F1 coolant | R444 takeoff to R294 neck | Turn at 8993, radial leg at 9011 to R5950 |
| Core coolant | R284 | Turn at 9053, radial leg at 9071 to R5950 |

The common air box has half lengths 13000, 13000 and 20000. The conservative
bounds R5953 and u9074 leave margins of 7047 transversely and 10926 axially.
The receiving allocation to u9130 also fits. These are navigation margins.
The [new factory](../../../prototypes/combined_calo/Forward.cpp) leaves the
world medium under host control. The standalone forward factory sets its
mother material and cannot be substituted directly.

## Nominal separation

| Interface | Clearance | Interpretation |
| --- | ---: | --- |
| ECAL barrel to endcap | 400 | Sampling limits are 700 apart |
| ECAL barrel / endcap to HCAL barrel | 488.3 / 181 | Includes uninstalled service allocations |
| ECAL rear to HCAL barrel end / endcap front | 80 / 680 | Final 600 forms the radial exit |
| F1 rear / collector to ECAL front | 110 / 60 | Separate from the ECAL barrel gap |
| Core to ECAL / HCAL bore | 11 / 10 | Uses the minimum HCAL apothem |
| Collar coolant outer edge R297 to ECAL / HCAL | 4 / 3 | Bare tube only |
| R298 neck reservation to ECAL / HCAL | 3 / 2 | Insulation, clips and motion still need space |
| OD6 lines at R284 and R294 | 4 | The outer line turns first |
| Core turn / radial leg / far face beyond HCAL | 123 / 141 / 144 | Relative to u8930 |

The adverse controls retain the failing cases. A 9000 half-world misses 74.
Adding 25 outside the hypothetical R27.8 pipe exceeds the R50 bore by 2.8.
An R296 HCAL bore intersects the collar tube by 1. Moving the collector
downstream by 65 costs 5 beyond its allocation. Restoring the old collar
at 4400–4840 overlaps ECAL by 340 axially where their radii intersect.

## Barrel service space

**INFERENCE from the envelopes above.** The barrel separation at the
nearest HCAL face is 3130 − 2641.7 = **488.3 mm**. It increases toward a
polygon corner. Both F0 and F1 leave air here. The cold electronics,
internal supports and local cooling already lie inside the ECAL warm
vessel. No continuous layer is assigned outside it.

**NODD DESIGN CHOICE under study.** Panel C of the [overview](overview.svg)
projects the [E/600 service routes](../service-sector/README.md#how-to-read-the-exit-test)
at different azimuths onto the same plane. The projections can coincide.
They reserve space in individual sectors and add no simulated material.

| Location, u = &#124;z&#124; in mm | Proposed use |
| --- | --- |
| Central barrel, u below 3000 | No external trunk is specified here. Support, installation and access needs remain open. |
| Barrel side, u = 3000–4000 | The side takeoff bends from R2547 through the warm vessel to R3039.5 at u ≈ 3839. |
| Alongside the endcap, u = 4500–5660 | The endcap reaches R2949. The remaining 181 mm allows a 140 mm lane at R2969.5–3109.5 with 20.5 mm nominal margin on either side. |
| Beyond the HCAL barrel, u = 5740–6340 | Barrel and rear endcap services turn outward through this 600 mm window. The illustrated trial turn starts at u = 5825. |

The [16 stations per end](../coupled-calorimeters/interfaces.md#representative-service-sector)
provide for jacketed nitrogen lines, warm water, power and HV, controls,
grounding and data cables or fibres. Dedicated utility stations also carry
liquid argon. The 140 mm dimension is the radial budget of the straight
lane. It does not apply across the entire barrel.

The [port study](../service-sector/ports.md) identified conflicts with
boards and cooling branches. Sealed penetrations, headers and supports
still need design. The [HCAL collector study](../service-sector/hcal.md)
covers a separate interface. Neither its external hardware nor shared
mounts have been allocated to the ECAL lane.

## What enters the mass and path totals

Both models contain the ECAL local hardware, HCAL cassettes and local
titanium/water branches, forward core and its cooling exactly once. Only F1
adds the collar and its own cooling. The [forward readout](forward.md)
uses system 15 in both.

* ECAL external sweeps, necks and cuts await the [port interventions](../service-sector/ports.md).
* HCAL series joins, flange bores, headers, trunk and support/access boxes remain [sector reservations](../service-sector/hcal.md).
* Purge lines, cables, receivers, valves and external mounts are absent.
* The tracker, beam pipe, shielding, solenoid, magnetic field, frame and muon system are absent.

These gaps limit what can be inferred about installation, full material,
response and downstream acceptance.
