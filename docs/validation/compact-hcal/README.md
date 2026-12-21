# Compact HCAL Endcap with the EM exit preserved

**Draft DD4hep prototype · 2026-12-18** · [Design record](../../design/inputs/DES-046-compact-z.md) ·
[Reduced results](results.json) · [Reproduce](reproduce.md)

**Move the rear face from |z| = 8930 to 8304 mm.** This saves 626 mm per
end, or 1252 mm across the HCAL. Eight new inner periods take up 344 mm
of the old front gap. Advancing the Endcap by 24 mm leaves **140 mm**
behind ECAL for access and clearance. The **400 mm warm ECAL opening**
and the HCAL Barrel following the two service bends stay unchanged.

Use the **staggered steel cuts** for shower comparison. The compact stack
with the old cuts loses too much steel on repeated joints. Neither option
changes the [ADR-014 selection](../../decisions/ADR-014-hcal-barrel-bends.md).

This view predates the 3660 mm ECAL bend. See the
[merged tracker and calorimeter views](../../layouts/LAYOUT-002-tracker-3t-lar.md).

[![Signed detector section and details of the service turn and F1 takeoffs](layout.png)](layout.svg)

[Layout SVG](layout.svg) · [PNG](layout.png)

## Where the length comes from

All dimensions are mm. Use u = |z| on either side. The approved
[#175 study](../layout-174/README.md) supplied the eight-period option.
The [two-bend Barrel](../hcal-gradual/README.md), both ECAL assemblies and
F1 fibre positions are fixed. The reduction is in the HCAL and its two
rear takeoffs. The muon system and detector hall have their own envelopes.

| Quantity per end | ADR-014 | Compact with full original turn range | Compact with 24 mm advance |
| --- | ---: | ---: | ---: |
| ECAL Barrel end / Endcap start | 4100 / 4500 | 4100 / 4500 | 4100 / 4500 |
| ECAL rear to first HCAL plate | 508 | 164 | **140** |
| First plate / first full plate | 6168 / 6340 | 5824 / 6340 | 5800 / 6316 |
| Inner / full periods | 4 / 60 | 12 / 46 | 12 / 46 |
| HCAL rear with 10 cover | 8930 | 8328 | **8304** |
| Turn interval after 50 for access | 30 | 30 | **6** |
| F1 far coolant surface | 9074 | 8472 | **8448** |

The middle column is an arithmetic control. The two native compact cases
both use the right column. Each period has 30 of Steel235, a 12 cassette
and 1 installation gap. The new periods have apothem 2800 up to u6144.
The next four reach 3010, 3050, 3100 and 3180. The full package reaches
5710. The 300 bore leaves only 2 to the R298 forward reservation.

**Why stop here?** The outer annulus sees only full plates. Removing 14
rear periods saves 602. The remaining 24 is the largest translation with
eight new periods and the provisional 120 access allowance plus 20
clearance behind ECAL. That 120 is borrowed from the Barrel study and
requires a real Endcap design. The [exit calculation](../hcal-interface/README.md)
also limits motion. The OD100 jacket at R3039.5 turns through R400 and
leaves radially at u6225 for the nominal u5825 turn. The allowed start
range narrows to 5790–5846. The 56 span leaves 6 after 10 for motion and
40 for withdrawal. At the latest start the minimum skin clearance to
the full face is 20, and to the stepped corners 20.337. This is a tight
engineering constraint. A larger reserve would favour the middle column.

F1 core and collar feeds each lose 626 of straight tube. The two rear
bends start at 8427 and 8367 respectively. Their receiving band moves
to 8354–8504 at R5950. This reservation needs confirmation by the receiver.
The [tracker route](https://github.com/asalzburger/nodd/pull/176) and
EM lane overlap in projection. They use different azimuths.

## Depth and the cost of shorter plates

The [depth screen](../hcal50/protocol.md) requires at least eight nuclear
interaction lengths of absorber on nominal full-depth normal rays. The
[prior material audit](../hcal50/README.md) supplies 171.928151 mm in ROOT
and 170.194699 mm in Geant4. Use only Steel235. The second column of
depth values below reuses that Geant4 constant. No new transport was run.

| Normal control | Steel [mm] | ROOT λ | Geant4 λ |
| --- | ---: | ---: | ---: |
| Rejected 45 full periods | 1350 | 7.852 | 7.932 |
| **46 full periods, R4500** | **1380** | **8.027** | **8.108** |
| **58 periods, R1200** | **1740** | **10.121** | **10.224** |
| ADR-014 outer / inner | 1800 / 1920 | 10.469 / 11.167 | 10.576 / 11.281 |

Native normal probes at φ = 10° match on both ends. The minimum
nominal margin is only 4.57 mm of steel by the ROOT convention.
A missing plate, a joint or a change in composition can consume it.

[![Minimum steel depth, mean active path and the exact Barrel crack](depth.png)](depth.svg)

[Depth SVG](depth.svg) · [PNG](depth.png)

For each geometry, trace 45,210 straight rays from the interaction point
in the six-system world. The table selects the 49 regular φ samples on
both signs through |η| = 3. Include the Barrel and Endcap. Report exact
cracks separately. The forward bore dominates at larger |η|.

| Regular sample | Minimum steel λ | Below 8 of 16,758 | Mean sensitive scintillator [mm] |
| --- | ---: | ---: | ---: |
| ADR-014 | 8.417 | 0 | 132.76 |
| Compact, aligned joints | 6.669 | 358 | 123.68 |
| Compact, staggered joints | **8.434** | **0** | 123.68 |

The repeated 20 mm quarter gaps cause the loss near φ = 180° and
neighbouring sector directions. Keep the 16-sided envelope, rings,
cassette positions and four existing 22.5° phases. Change the steel
cut offset every four periods, cycling through −8.4375°, −2.8125°,
+2.8125° and +8.4375°. The 16 split directions per quadrant then
repeat every 16 periods. A further 38,528 samples aimed directly at the
new cuts reach a minimum of **8.415** at |η| = 1.43. Structural support
across the displaced joints and the cassette mounting sequence need review.

**Limits.** At the unchanged exact Barrel seams φ = 11.25° and 191.25°,
some rays still cross zero steel. Even on regular rays, an individual
direction loses up to 3.509 λ relative to ADR-014 at |η| = 1.24.
The average active path falls by 6.8%. These are finite geometric
samples. They cannot establish a continuous angular bound, energy
resolution or shower containment.

## Readout, mass and validation

* Both Endcaps together go from 3303.383 to 2649.168 tonnes of modelled
  material. Retain 86,976 carrier addresses at the same transverse
  positions, shifted 24 toward the IP. Remove 25,872 and add 3136 for
  **90,112 carriers** and **6,488,064 tile channels** versus 8,125,056.
  The physical order is 46–53, 60–63, 0–45. New carriers start at 2048
  within each sector of layers 46–53. No retired key aliases a new one.
  Reconstruction must use the geometry for order and update alignment.
* Native DD4hep checks matched the endcap and F1 mass ledgers, all 94,272
  fibre placements and 40 coolant probes. Six collections returned 7446
  point checks, including 4736 targeted Endcap checks. ROOT found zero
  overlap or extrusion findings at 0.001 mm in either compact.
* Adding the 392 passive signal pieces from [#176](https://github.com/asalzburger/nodd/pull/176)
  to the staggered geometry also gave zero findings at 0.001 mm. This
  overlay omits the full tracker, actual EM harnesses and supports. The
  tracker redistribution is effective material. Pixel capacity remains open.

Before adoption, qualify the plates, collector, access and receiving
interfaces. Run matched pion showers against ADR-014 using the same
energies and directions, including the transition, joints and high-loss
rays. Compare visible response, resolution, last-layer energy and leakage.
Keep a longer stack if containment or installation needs more margin.
