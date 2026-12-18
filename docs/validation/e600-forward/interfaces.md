# E600 forward interfaces and exclusions

**DRAFT / PROTOTYPE · 17 December 2026 · E600-INTERFACES**

The [interface calculation](../../../tools/forward_calorimeter/e600_services.py)
applies [DES-039](../../design/DES-039-common-forward-calorimeter.md) and
[ADR-010](../../decisions/ADR-010-common-forward-calorimeter.md) at revision
`a145c72383c5091dc8860cdd1d386523de29aaf6`. Use outward u = |z| in mm.
A rotation of π about x maps the positive assembly to negative z and
reverses local φ, preserving sampling and readout order. Existing dimensions
are **model facts**, calculations are **inferences** and all new placements
are **proposed nODD design choices** with human approval pending.

## Space on either side of the ECAL

The [E600 sector calculation](../service-sector/results.json) leaves 90 mm
of nominal turn budget and 40 mm under the proposed access and motion test.
That result applies to the main calorimeters. Forward services use an
independent exit behind the HCAL back at 8930.

| Option | Body / collector u [mm] | Limiting interface |
| --- | --- | --- |
| F0 | Absent | Missing-collar control with the shared R50–290 core at 4850–6650 |
| F1 | 3950–4390 / 4390–4440 | 60 mm from collector to ECAL and 100 mm from the conditional solenoid end at 3850 to the collar front |
| F2 | 4350–4790 / 4790–4840 | 20 mm between body and ECAL bore, 10 mm between collector and core front |
| F3 | 4400–4840 / 4840–4890 | Requires a pocket to R470 through 4910, giving 20 mm radial clearance to the body and 20 mm behind the collector |

The [tracker](../../layouts/tracker-baseline-des043.json) sensitive extent
ends at 3128.1. The resulting F1/F2/F3 separations are 821.9, 1221.9 and
1271.9 mm. These bounds omit passive services. The corresponding separations
from the [conditional solenoid](../../layouts/LAYOUT-002-restored.json) are
100, 500 and 550 mm. The F3 pocket displaces the inner LAr walls and first
wheel. The [material calculation](reproduce.md) includes the return wall
beyond the nominal pocket. The R298 service neck still passes through R301.

## Corrected coolant paths

The [physical inputs](../../../tools/forward_calorimeter/inputs.json) place
the full collar takeoff at R444. The historical
[service sketch](../../../tools/forward_calorimeter/model.py) starts at R435,
leaving a 9 mm mismatch. Two 18 mm quarter turns follow 444 → 426 → 312 → 294.
The radial straight is 114 mm. The OD6 envelope reaches R447. With axial
centreline offsets 7, 25, 25 and 43, the elbows leave 4 mm at either face
of the 50 mm collector.

F2 has only 19 mm between R275 and R294. Two quarter turns would require a
negative 17 mm straight. Opposing 18 mm arcs of angle
`acos(1 − 19/36)` advance 31.733 mm axially. Their 37.733 mm swept bound
leaves 6.133 mm at each face when centred. This check covers bend geometry,
with fitting and manufacturing requirements open.

At local φ = 11.25° and 191.25°, the two OD6 circuits at R284 and R294
have 4 mm surface separation. Reserve independent OD4 purge lines at
101.25° and 6 mm square electrical bundles at 56.25°. The outer bundle
corner at R297.015 leaves 0.985 mm inside R298. The neck then has 3 mm
to ECAL and 2 mm to HCAL before clips, insulation or motion.

| Proposed allocation | u [mm] | Representation |
| --- | --- | --- |
| Collar coolant | 8990–9032 | Outer pipe bends at 8993 and runs radially at 9011 |
| Core coolant | 9050–9092 | Inner pipe bends at 9053 and runs radially at 9071 |
| Collar purge and electrical | 9100–9108 | Reserved only |
| Core purge and electrical | 9112–9120 | Reserved only |

The outer circuit turns first to avoid crossing the axial outer pipe with
the inner radial one. The four bands fit inside 8980–9130 with 18, 8 and 4 mm
between bands. The [native assembly](../../../tools/forward_calorimeter/e600_native.py)
carries both water lines to R5950. The old 7905.9–8055.9 plane lies inside
this deep HCAL. Receivers, valves, disconnects and magnet/muon access
remain open.

## Machine, shielding and supports

The R27.8 pipe ends at 4000. Extending it through the R50 bore leaves
22.2 mm. Additional radial envelopes of 10 or 20 mm leave 12.2 or 2.2 mm.
A 25 mm allowance fails by 2.8 mm. These are sensitivity tests. Shielding
composition, beam heat, radiation and backscatter, vacuum transitions and
the downstream machine aperture require owner inputs.

Reserve four 10 mm tangential by 5 mm radial keys at local φ = 0°, 90°,
180° and 270°. Place them at R290–295 in core sockets at 4850–4900 and
6600–6650. Their outer corner at R295.042 leaves 4.958 mm to the HCAL R300
circle and 5.958 mm to the ECAL R301 bore. Place collar keys in the first
and last 50 mm of the body at R450–455 for F1/F3 or R281–286 for F2.
The keys and continuous neck share radial ranges. The angular check
separates their sectors. These are empty exclusions for an independent
frame. No loads are assigned to the pipe or the LAr closure.

The [existing partial inventory](../DES-039/geometry.json) gives 4.8402 tonnes
for the core and 1.1052 tonnes for the full collar per end. With an assumed
9.81 m/s² these imply 47.48 and 10.84 kN. The [rebuilt narrow collar](collar.md)
gives 401.14 kg or 3.94 kN. External mounts and detailed electronics are
excluded. Load sharing, magnetic and seismic loads, cooldown, deflection
and withdrawal need mechanical review.
