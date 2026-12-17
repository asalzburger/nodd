# Combined F1/F0 calorimeter spatial and ownership checks

**DRAFT / PROTOTYPE · 2026-12-17 · COMBINED-INTERFACES**

Source `24a6e0b15c5ae0bc3c536766c73390105e459973`.
This independent stdlib [interface screen](../../../tools/combined_calo/interfaces.py)
supports [ADR-012](../../decisions/ADR-012-e600-f1-calorimeters.md). It checks
analytical enclosing surfaces and ownership for F1 and its matched F0 control;
native construction/overlap/navigation and identifier checks remain separate.
Existing dimensions are model facts; calculated separations are inferences.

## Frozen objects and navigation world

Use outward u=abs(z) in mm. Reflect every negative-end object by proper Rx(pi),
so global z=−u and local phi reverses; determinant remains+1. Preserve local
sampling/readout order. Cylindrical radii and HCAL polygon apothems are distinct.

| Component | Bounds / scope |
| --- | --- |
| ECAL barrel | Warm R1700–2641.7, u0–4100; actual restored400 solids and local services |
| ECAL endcaps | Warm R301–2949, u4500–5660; sampling4610–5260 |
| HCAL barrel | Apothem3130–5720, u0–5740,43 rows; maximum corner5832.061 |
| HCAL endcaps | Inner/outer apothem300/5710, u6340–8930,60 layers |
| Forward core, F1 and F0 | Physical R50–290,u4850–6650, including source passive hardware/local cooling |
| F1 collar | Physical R50–450,u3950–4390; sampling3960–4060; collector4390–4440 |
| F1 external coolant | R444 takeoff to R294 neck; turns at8993,radial leg9011 toR5950 |
| Core external coolant | R284; turns at9053,radial leg9071 toR5950; present in both cases |

**Proposed nODD design choice:** a common navigation box with half lengths
13000/13000/20000. Conservative installed-coolant bounds are R5953 andu9074,
giving7047 mm transverse and10926 mm axial world margins. The forward receiving
allocation through9130 also fits. A historical9000 mm axial half-world fails the
coolant bound by74 mm. These are containment allowances, not a detector envelope
or proposed civil-engineering volume. Freeze the common world medium explicitly:
the standalone FCAL factory sets its mother material and must not silently
override a different combined-world contract.

## Nominal separation and adverse controls

| Interface | Nominal [mm] | Interpretation |
| --- | ---: | --- |
| ECAL barrel/endcap warm axial gap |400| Distinct from700 mm between axial sampling bounds |
| ECAL barrel warm radius → HCAL barrel apothem |488.3| Includes uninstalled service allocations |
| ECAL endcap outer radius → HCAL barrel apothem |181| Radial corridor, not all free space |
| ECAL rear → HCAL barrel end / HCAL front |80 /680| Last600 is the radial exit window |
| F1 collar rear / collector allocation → ECAL front |110 /60| Independent of ECAL barrel/endcap gap |
| Core outer radius → ECAL / HCAL bore |11 /10| Conservative minimum HCAL circular bore |
| Collar physical coolant R291–297 → ECAL / HCAL |4 /3| Native tube bound; not the larger R298 reservation |
| R298 neck reservation → ECAL / HCAL |3 /2| Clip/insulation/motion budgets remain unresolved |
| R284 versus R294 OD6 tubes at common phi |4| Outer collar turns first to avoid crossing |
| Core coolant after HCAL back |123 at turn start /141 at radial leg /144 at far face| 9053/9071/9074 minus8930 |

The executable screen retains failed controls: a25 mm shield/support addition
outside the hypothetical R27.8 pipe exceeds the R50 bore by2.8; a296 mm HCAL bore
intersects the R297 physical neck tube by1; moving the F1 collector65 mm
downstream exceeds its ECAL-front allocation by5; restoring the historical
4400–4840 collar overlaps the ECAL package axially by340 at shared radii. The
selected envelopes remain distinct in both signs. These tests demonstrate guard
sensitivity, not tolerance or engineering acceptance.

## Material and service ownership

| Item | F1 | F0 | Owner / boundary |
| --- | --- | --- | --- |
| Existing ECAL solids and local services | Included once | Identical | CaloTech ECAL; no cold-header, wall or board intervention |
| ECAL external sweeps, necks and cutouts | Omitted | Omitted | Conflicting/unqualified [port interventions](../service-sector/ports.md) remain open |
| Existing HCAL cassettes and Ti/water branches | Included once | Identical | CaloTech HCAL; no duplication with the service fixture |
| HCAL series joins, flange bores, headers,90/80 trunk and supports/access boxes | Omitted | Omitted | [Sector reservations](../service-sector/hcal.md) are not installed solids |
| Complete forward core hardware and its cooling | Included once | Identical | CaloTech forward; common source identity |
| Complete collar hardware, collector and dedicated cooling | Included once | Omitted | The intentional F1/F0 difference |
| Purge, cables, receivers, valves and external support keys | Omitted | Omitted | Forward/shared-service ownership; no material credit |
| Tracker, beam pipe, shielding, solenoid/field, common frame, muons | Omitted | Omitted | Envelope context only; no full-detector fit or physics claim |

F0 removes the collar and its dedicated coolant, retaining the common core and
core coolant; no orphan collar neck or shared-manifold credit remains. The
forward namespace needs the ADR-012 prototype remap to unused system15 because
historical forward system10 collides with ECAL barrel10. Preserve ECAL10/11 and
HCAL13/14, side/component/sector/ring/population/fibre ownership and a reversible
mapping. Actual readout validation belongs to combined export/native checks.

The [forward fixture](../e600-forward/README.md) previously checked coolant with
conservative bore guards, not this combined detector. The
[E600 service screen](../service-sector/README.md) retains unresolved cryogenic,
hydraulic and support assumptions. Neither result is transferred as combined
native validation. This note runs no ROOT, DD4hep, Geant4 or shower calculation.
