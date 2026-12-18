# HCAL Barrel

**DRAFT / PROTOTYPE · E/600 + F1 · 18 December 2026**

The [DES-046 amendment](../../design/inputs/DES-046-stepped-barrel.md)
reduces the closest central ECAL–HCAL gap from **488.3 to 20.3 mm**.
It keeps the long barrel and both end regions of [#169](../combined-calo/README.md).
The user selected the stepped layout. Both regions use the same steel
absorber, scintillator cassettes and SiPM readout. They form one **HCAL Barrel**
with 71 layers centrally and 60 toward each end. The plate thickness, assembly allowance
and service scheme remain engineering proposals.

[Vector R–Z drawing](layout.svg) · [PNG](layout.png) · [Numerical results](results.json) · [Reproduction](reproduce.md)

![Original and stepped barrels with proposed service envelopes](layout.png)

[Can an inclined service exit help?](exit.md) compares the CMS angle with
the space available between the HCAL Barrel and HCAL Endcap.

## How close can the HCAL come?

All dimensions are in mm. Measure at a sector face. The warm ECAL barrel
has radius 2641.7. With 16 flat HCAL sectors the radial difference reaches
about 72.5 at the ideal polygon corner. The actual seams interrupt the steel.
For |z| above 3140 the HCAL starts at 3130, retaining 488.3 alongside the
rest of the ECAL barrel and 181 alongside the ECAL endcap. The 400 axial
break, 600 service exit and outer HCAL apothem of 5720 stay fixed.

| Short stack, including 10 rear cover | Face | Central gap | Trial disposition |
| --- | ---: | ---: | --- |
| 10 full periods | 2690 | 48.3 | Fallback for more installation space |
| 11 full periods | 2647 | 5.3 | Below the proposed 20 allowance |
| **11 periods, first steel plate halved** | **2662** | **20.3** | **Smallest passing gap in this set** |
| 12 periods, first plate halved | 2619 | −22.7 | Intersects the warm vessel |

The 468 mm addition comprises 15 + 10 × 30 steel, 11 × 12 cassettes,
11 × 1 installation spaces and 10 aluminium backing. The half plate
keeps the cassette positions and affects the first sampling fraction.
The rear cover touches the existing long barrel at 3130 in the model.
No allowance for independent installation at that joint is included.
The 20 mm front target is a trial choice. Even 1 mm more would rule out
the selected version under that screen.

## What the added layers cost

| Increment over the original F1 | Native or source result |
| --- | ---: |
| Installed non-air mass, including 282.1 t steel | 323.55 t |
| Carriers, including narrow edge variants | 16,928 |
| Boards / sensitive channels | 29,072 / 894,240 |
| Local heat at 2, 100 and 1000 µA per device | 91.64 / 95.32 / 129.12 kW |
| Median added interaction lengths at η = 0 | 2.174 |
| Median extra active scintillator path at η = 0 | 31.18 mm |

The [source model](../../../tools/stepped_hcal/step.py) counts the existing
local cooling, electronics, guides and flanges. Heat uses the three DES-036/046
load assumptions. A separate structural support, collector, power cables,
plumbing and external cooling capacity are still uncosted. The 2 mm guides
cannot be credited with carrying the new loads.

## Services and installation

The 23 staggered rows fit between flanges at ±3140. The [original side
bend](../service-sector/ports.md) passes inside the warm vessel at the
start of the takeoff. Its OD100 jacket clears the proposed 120 mm
collector reservation by **23.16 mm** in the conservative annular screen.
The limiting corner is at (|z|, R) = (3260, 2662). With 25 rows the
reservation would reach 3520, beyond the 3266.36 limit for 20 clearance.
The dashed projections and hatched strip are excluded from the mass and
path scans. Existing port and branch conflicts still need resolution.

1. Design a dedicated axial exit for the short-layer cooling, power and
   data. A radial trunk at 3140 would cross 60 long layers. Prove a path
   into the 600 window with bends and disconnects alongside the ECAL
   stations. The 140 mm ECAL lane is already reserved.
2. Qualify the supports and insertion sequence. The bare ECAL barrel fits
   nominally. A 2949-radius endcap cannot pass through a 2662-apothem bore.
   Install the endcaps from their respective ends and connect projecting
   ports after insertion, or develop a split assembly. Check alignment,
   sag, thermal motion and survey access at both radial joints.
3. Resolve navigation at the seam, then compare matched showers through
   the central layers, the step and the unmodified ends. Include the
   additional hit collection and reassess sampling weights and leakage.

## What the native tests establish

The two system IDs are internal address ranges of the HCAL Barrel.
The rebuilt [HCAL factory](../../../prototypes/hcal_response/HCAL.cpp)
accepts the additional named system 16 with its own tile table.
`HCALBarrelStepHits` layers 0–10 precede `HCALBarrelHits` layers 0–59
radially. A single six-bit layer field cannot hold all 71. The original
five systems retain their definitions. The six-system geometry passed
the 0.001 mm ROOT screen across 10,732 mothers. All 2,685 original
synthetic probes retained their raw and segmented IDs. The HCAL Barrel
accounts for 296 probes after ROOT I/O, 267 in the long layers and 29
in the additional central layers. Physical carrier counts and exclusive masses agree
with the source ledger. These are sampled readout checks.

[Vector material maps](paths.svg) · [PNG](paths.png)

![Difference in nuclear interaction lengths and scintillator path versus signed eta and phi](paths.png)

The two scans each cover 45,210 signed ray entries. The maps use 49 regular
azimuths. Paths through the added volume shorten around |η| ≈ 0.88–1.00.
All fields agree for |η| ≥ 1.02. The curves describe material and active
path length only. No showers were run for the selected profile.

**Invalid seam comparisons.** Four of the separate diagnostic rays at
φ = 11.25°, η = ±0.50 and ±0.84 lose the upstream ECAL sampling path
(30.78 or 37.51 X₀ to zero). This is inconsistent with the unchanged ECAL.
All 16 probes displaced by ±0.001° and ±0.01° reproduce the original ECAL
path exactly. The [record](results.json) retains all four discrepancies.
Treat the exact boundary as unresolved in navigation. No physical coverage
loss or improvement can be inferred there.
