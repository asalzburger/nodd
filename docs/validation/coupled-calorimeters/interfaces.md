# Coupled calorimeters: sector, service and forward-interface options

**DRAFT / PROTOTYPE study input · 2026-12-16 · MAPS-SYSARCH**

Input revision: `7221ea21b2c928ea45f8720045b4397e2154e8f4`. This note develops
Step 3 of the [joint ECAL–HCAL plan](../../design/inputs/DES-032-reduced-gap-development-plan.md).
It defines dimensioned alternatives and the evidence needed to choose between
them. No connected route, new forward assembly or engineering approval is
established here. CaloTech owns both calorimeter endpoints; SysArch owns shared
space and coordinates the machine, magnet, muon and common-mechanics endpoints.
Identified human interface owners remain unassigned.

Numbers labeled **model facts** describe the pinned project prototypes, not
qualified hardware. **Inferences** below are arithmetic from those inputs.
New placements are **proposed nODD design choices**, with approval open. Source
links retain their existing provenance; no new experimental claim is introduced.

## Five paired layouts and the space they actually reserve

**Model facts / proposed comparison points:** A–E follow the order of the plan.
All lengths are mm, `u = abs(z)`; mirror longitudinal ordering and feedthrough
ends deliberately on the negative side. Cylindrical radii and polygon apothems
are different quantities. ECAL warm barrel radius/half-length are 2641.7/4100;
the warm endcap spans R301–2949. HCAL barrel/front apothem is 3130 and its endcap
depth is 2590. The [packing model](../../../tools/hcal_response/model.py)
retains 60 layers and the current finite cassettes.

| Pair | ECAL warm endcap u | HCAL barrel end H | HCAL endcap u | Barrel rows | ECAL rear → H | Radial exit window | ECAL rear → HCAL front |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A — reference | 5100–6260 | 6260 | 6760–9350 | 47 | 0 | 6260–6760 | 500 |
| B — ECAL translation control | 4500–5660 | 6260 | 6760–9350 | 47 | 600 | 6260–6760 | 1100 |
| C — intermediate HCAL | 4500–5660 | 6000 | 6500–9090 | 45 | 340 | 6000–6500 | 840 |
| D — intermediate pair | 4760–5920 | 6000 | 6500–9090 | 45 | 80 | 6000–6500 | 580 |
| E — first compact pair | 4500–5660 | 5740 | 6240–8830 | 43 | 80 | 5740–6240 | 580 |

**Inference:** only the last 500 mm in each rear interval permits the modeled
outward turn across HCAL radii. The preceding 0/600/340/80/80 mm lies beside the
HCAL barrel and cannot be counted as another radial exit. Thus B has more room
for endcap rear interfaces, while D/E have only 80 mm before H; none has a proven
connector/manifold allocation. A's zero offset is not a zero cassette margin.
For every listed H, the displaced cassette edge lies 80 mm before the inner
flange: `H − 20 − [(rows−1)/2 × 260 + 60 + 120] = 80`. This is retained packing
slack, not an installed-access tolerance. At H=5660 with 43 rows it becomes zero.
See the [compaction screen](../../design/inputs/DES-046-axial-compaction-screen.md).

## Representative service sector

**Proposed comparable reservation:** investigate the same annular side-egress
lane in A–E, centred at R3039.5, height 140, with 16 stations per end. This is the
[400 mm policy](../../design/inputs/DES-032-gap400-prototype.md), extended as an
explicit comparison hypothesis. A's historical front-S-bend/default R3029 route
remains a separate control; its unconstructed reservation does not establish
fit of this common side-egress alternative.

```text
One signed-end sector, local radial/tangential frame; dimensions in mm

ECAL endcap R2949 |20.5| lane R2969.5 ... 3109.5 |20.5| HCAL apothem 3130
                                  centre R3039.5
ordinary: 700 arc width ×140 radial height; utility: 1100×140
sector pitch 22.5°; arc widths 13.195° /20.735° at centre radius

barrel cold headers/readout
  → pre-end neck u3000–4000, from N2 reference R2547 toward R3039.5
  → sealed cold/warm penetrations through the R2641.7 warm package
  → axial lane alongside the endcap and HCAL barrel
endcap rear headers/readout → separate rear feedthroughs → same assigned lane
  → outward turn in [H,H+500] → named receiving envelope outside HCAL
```

The neck is a spatial hypothesis crossing populated boards and H-rings at
u3250/3750. The largest screened S-bend occupies 878.542 of the 1000 mm band,
including two 20 mm face allowances; its actual 400 mm bend radius is retained.
This does not establish the path from every distinct header origin. The 100 mm
jacket's rear bound is `400 + 100/2 + 2×20 = 490`, leaving 10 mm in the exit
window before new connector, support, valve or access requirements are added.

### Ordinary and utility demand

**Model facts:** [service inputs](../../../tools/lar_calorimeter/services.json)
retain 3,000,000 barrel and 650,000 channels per endcap, 512 channels/board,
8 boards/aggregator and 40% packing fill. These planning counts remain unchanged
by the rigid ECAL shifts. **Inferences**, reproduced from
[the budget formulas](../../../tools/lar_calorimeter/services.py):

| Per station | Barrel, 32 total | Endcap, 16 per end |
| --- | ---: | ---: |
| Required boards / aggregators | 184 /23 | 80 /10 |
| Data pairs / fibres | 92 /92 | 40 /40 |
| HV / power / ground / control cables | 12 /4 /2 /4 | 20 /4 /2 /4 |
| Ordinary pipe jackets | 2×80 N2 +2×25 warm-water | 2×80 N2 +2×25 warm-water |
| Additional utility jackets | 4×100 LAr services | 4×100 LAr services |
| Ordinary packed footprint [mm²] | 31,103.73 | 30,198.56 |
| Utility packed footprint [mm²] | 109,643.55 | 108,738.38 |

The shared lane carries barrel and endcap bundles together. The 14 sectors with
two ordinary bundles need 61,302.29 mm² in 98,000 mm². Put barrel utility in
sector 0 and endcap utility in sector 8: each mixed sector needs 139,842.11 mm² in
154,000 mm², leaving 14,157.89 mm² of nominal packed-area margin. Coincident
utility bundles require 218,381.92 mm² and fail. The narrowest angular-face screen
is 45.725 mm for the utility lane, versus 240.856 mm for ordinary lanes. These
are annular-area/face screens, not individual bundle routing proofs. Cable OD
choices are 2.5/2/3/12/8/3 for data/fibre/HV/power/ground/control respectively.

Do not allocate that area margin automatically to HCAL. Its collectors, coolant,
power and supports need their own origin-to-handoff inventory for each repacked
barrel. The existing [HCAL service/heat ledger](../hcal50-edge/README.md) has a
2.126 MW nominal local heat hypothesis before repacking; this is not a qualified
external cooling network. The [recomputed local inventories](README.md#engineering-consequences)
cover all five pairs. External routing remains open. For ECAL, the retained 20/40/60 mW per
planning channel gives 86/172/258 kW; the 200 kW cooling allocation is short by
58 kW in the adverse case before unresolved bath/static loads. Supply/return,
vent/relief, redundancy, hydraulics and warm/cold conversion choices stay open.

## Forward alternatives for A–E

**Model facts:** the [DES-039 interface dossier](../../design/inputs/DES-039-fcal-layout-interfaces.md)
has an explicit collar body R50–450 at u4400–4840 and collector R290–450 at
u4840–4890. Its older prospective reservation ends 4850. The main FCAL body is
R50–290 at u4850–6650. Keep these three different boundaries distinct.

**Inferences:** with the historical collar unchanged, the following axial
intersections occur at shared ECAL radii R301–450:

| Pair | Body intersection with ECAL | Collector intersection | Older reservation intersection | Status |
| --- | ---: | ---: | ---: | --- |
| A | none, 260 mm to ECAL front | none, 210 mm to ECAL front | none | Envelope control only; mounts/routes absent |
| B | 4500–4840,340 mm | 4840–4890,50 mm | 4500–4850,350 mm | Conflict |
| C | 4500–4840,340 mm | 4840–4890,50 mm | 4500–4850,350 mm | Conflict |
| D | 4760–4840,80 mm | 4840–4890,50 mm | 4760–4850,90 mm | Conflict |
| E | 4500–4840,340 mm | 4840–4890,50 mm | 4500–4850,350 mm | Conflict |

**Proposed option F1 — translate the complete collar and collector upstream.**
The following trial keeps the 440+50 mm package, with a deliberately chosen
60 mm collector-to-ECAL allowance in reduced-gap cases. That allowance is a
study value, not a qualified installation minimum. Sampling/readout order moves
with the collar; extending its service connection to the fixed core is new work.

| Pair | Trial collar body u | Trial collector u | Shift toward IP | Collector → ECAL front |
| --- | ---: | ---: | ---: | ---: |
| A | 4400–4840 | 4840–4890 | 0 | 210 |
| B | 3950–4390 | 4390–4440 | 450 | 60 |
| C | 3950–4390 | 4390–4440 | 450 | 60 |
| D | 4210–4650 | 4650–4700 | 190 | 60 |
| E | 3950–4390 | 4390–4440 | 450 | 60 |

This removes the listed *bounding-envelope* intersections, but establishes no
combined fit. B/C/E extend 150 mm upstream of the ECAL barrel end; the small-radius
collar must be checked against actual tracker services, conditional solenoid,
beam pipe, supports, access and upstream showers. Recompute angular coverage and
the new collar-to-core service bridge; translation alone is not a coverage proof.

**Proposed option F2 — redesign the inner forward transition.** Keeping a new
collar inside R281 would leave 20 mm to the ECAL R301 warm bore, but cannot retain
the R450 body, R430 sampling edge, optical layout or historical coverage claim.
The collector and core connection also need redesign. Alternatively amend the
LAr inner-front region to admit a shaped collar, with explicit losses of LAr
sampling, walls and readout. These are substantive DES-033/039 alternatives,
not operations that remove overlap while retaining the old physics model.

**Control F0 — omit the collar explicitly.** Useful for diagnosing the residual
forward loss, but it does not meet a forward-coverage requirement merely by
removing the conflicting part. The [standalone FCAL shower study](../fcal50/README.md)
has no collar or neighboring detector and cannot decide between F0/F1/F2.

### Main FCAL body, beam pipe and downstream services

The R290 FCAL body has nominal 11 mm to the ECAL R301 bore and 10 mm to the HCAL
minimum R300 circular bore. Its existing R290–298 service neck reduces the latter
clearances to 3 and 2 mm; these are not free tolerance or mounting budgets.
The polygon face/corner and finite mounting keys must be checked in 3D. A shift
of HCAL changes how much of the fixed body lies inside its bore, even when this
radial envelope arithmetic remains unchanged.

**Model fact:** the configured pipe ends at u4000 with outer radius27.8. A
hypothetical same-radius continuation inside the R50 aperture leaves 22.2 mm
radially; its supports, vacuum transitions, shielding and actual machine envelope
are undefined. This is a clearance control, not an approved downstream pipe.

**Proposed updated egress:** applying the dossier's existing rule—start a 150 mm
radial handoff 50 mm beyond the HCAL back—gives:

| Pair | New FCAL/collar radial handoff u | Tail from fixed FCAL rear6650 to turn front |
| --- | ---: | ---: |
| A | 9400–9550 | 2750 |
| B | 9400–9550 | 2750 |
| C | 9140–9290 | 2490 |
| D | 9140–9290 | 2490 |
| E | 8880–9030 | 2230 |

The historical 7905.9–8055.9 handoff is inside every deep-HCAL candidate; its
R4850 receiving edge also lies inside the current HCAL outer apothem 5720.
The [current configuration](../../../tools/hcal_response/config.json) uses a
R5950 handoff marker. Investigate a distinct FCAL route to that receiving region,
without assuming ECAL/HCAL spare capacity: the maximum HCAL barrel corner is
5832.061, and the retained 50 mm service radius plus 20 mm clearance leaves only
47.939 mm to R5950. Magnet/return, muon, shielding and access endpoints must be
allocated. A 150 mm plane is not proof that arbitrary bend/connectors fit.

## Interface decisions before selecting a pair

| Handoff and proposed owners | Required decision / next evidence |
| --- | --- |
| Cold ECAL circuits/readout → neck; CaloTech ECAL and cryogenic/mechanical owner | Real distinct origins; closed pressure/vacuum interfaces; board capacity after repacking; swept bends, heat leak and contraction. Do not consume historical spare-board counts without the restored ledger. |
| Neck/endcap rear → common axial lane; CaloTech ECAL and SysArch | Individual mixed utility layout at both ends, reinforcement and load path, insulation, connectors and sector separation. Retain full channel/service demand. |
| Lane → HCAL rear window → receiving envelope; CaloTech ECAL/HCAL and SysArch | Joint collector/support occupancy and independent face tolerances. For A/B use 6260–6760, C/D 6000–6500, E 5740–6240. Enlarge the window or reserve a local HCAL passage if the 490 mm elbow plus hardware fails. A passage requires hadronic inactive-material validation. |
| HCAL cassettes/plates → common supports; CaloTech HCAL and common-mechanics owner | Repacked inventory, plate load path, flanges, motions and accessible disconnects. A 2 mm edge guide is not an inherited qualified structural support. |
| Collar/core → ECAL and machine bore; CaloTech forward/ECAL, SysArch and machine owner | Choose F0/F1/F2 with actual coverage/material, finite mounts and beam-pipe continuation. FCAL/collar loads go to an independent common-calorimeter frame, not the pipe or LAr closure. |
| Forward tails → outer services; CaloTech forward, SysArch, magnet/muon owners | Use the pair-specific downstream planes; allocate radial route, receiving capacity, removable supports and outward access. Keep the central bore and other service inventories intact. |

For every nominal gap, retain a budget for fabrication/alignment, cooldown,
pressure/load motion, supports, insulation and installation/removal. The current
20/20.5/80 mm values are model allowances to challenge, not verified minimum
clearances. Resolve accuracy at the level needed for material, fit and response;
detailed certification is separate unless the claimed feasibility depends on it.

## Checks and limitations

Inspected all assigned inputs with `git show` at the revision above, plus the
linked service/configuration and historical forward inputs at that same revision.
Recomputed the A–E offsets/windows, collar/body/collector intersections, F1 shifts,
downstream planes, row-margin formula, service counts/areas and radial/angular
screens with standard-library arithmetic. Checked local links and whitespace.
No native solids, overlap/navigation run, pressure/load/hydraulic solution or
shower calculation was executed for this note. Reservations are unmaterialised;
the coupled physics/maps and eventual combined fit must retain that limitation.
