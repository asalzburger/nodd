# Combined ECAL, HCAL and forward shower pilot

**DRAFT / PROTOTYPE** · 17 December 2026 · [Protocol](protocol.md) · [Reproduce](reproduce.md) · [ADR-012](../../decisions/ADR-012-e600-f1-calorimeters.md)

**The F1 collar intercepts showers at the forward transition, but the 90° seam remains.**
At |η| = 3.4 and φ = 10°, all 24 electrons and all 24 photons at 50 GeV
deposited energy in the collar. On the seam, 22 of 24 electrons and all
24 photons deposited **zero** there. The downstream core and HCAL still
see energy. The observed gap is specific to forward sampling.

We transported 2,592 primaries in each [combined E/600 geometry](../combined-calo/README.md).
F0 includes the forward core. F1 adds the collar and its cooling. Both use a 400 mm ECAL warm gap and a 600 mm HCAL exit reservation. Their
dimensions are fixed here. This comparison cannot determine an optimal exit.
Both designs remain unsigned.

![FCAL and HCAL deposits at three azimuths](seam.svg)

[PNG](seam.png) · [SVG](seam.svg) · [All 108 bins](bins.json)

## What changes at the transition

Mean deposits in MeV at 50 GeV and |η| = 3.4. Silica includes **core plus
collar**. The uncertainty on the paired change is one statistical standard
error with equal weights for the two ends. Each row uses 12 primary pairs
per end. Zero means no positive saved deposit, without a readout threshold.

| Global φ | Particle | Silica F0 → F1 | Silica change | HCAL scintillator F0 → F1 | Zero F1 collar |
| ---: | --- | ---: | ---: | ---: | ---: |
| 10° | e⁻ | 1.45 → 48.96 | +47.50 ± 1.45 | 220.88 → 0.19 | 0/24 |
| 10° | γ | 1.11 → 51.42 | +50.31 ± 1.72 | 258.36 → 0.03 | 0/24 |
| 10° | π⁻ | 4.58 → 27.47 | +22.89 ± 4.54 | 399.68 → 225.20 | 8/24 |
| 90.21° | e⁻ | 1.49 → 37.95 | +36.46 ± 3.94 | 214.84 → 65.55 | 6/24 |
| 90.21° | γ | 1.32 → 46.09 | +44.77 ± 0.93 | 229.83 → 9.46 | 0/24 |
| 90.21° | π⁻ | 12.29 → 33.00 | +20.71 ± 5.14 | 318.89 → 235.43 | 9/24 |
| 90° | e⁻ | 1.29 → 1.41 | +0.12 ± 0.36 | 220.82 → 213.95 | 22/24 |
| 90° | γ | 0.93 → 0.92 | −0.004 ± 0.203 | 228.80 → 238.13 | 24/24 |
| 90° | π⁻ | 4.63 → 4.20 | −0.44 ± 1.87 | 422.01 → 400.31 | 21/24 |

At 10 and 80 GeV the electron silica changes at 10° are +7.65 ± 0.60
and +77.71 ± 2.11 MeV. At 90° they are −0.11 ± 0.13 and +1.07 ± 1.20 MeV.
The 90.21° probe shows how rapidly response can vary. Two nearby directions
cannot measure a crack width or a solid-angle average.

## Where the shower goes

![Pointing scan for 50 GeV electrons and pions](angular.svg)

[PNG](angular.png) · [SVG](angular.svg) · [Mean longitudinal profiles](profiles.json)

* At |η| = 3.2 and 10°, mean electron LAr deposit drops from 3.81 GeV to
  0.021 GeV as the upstream collar intercepts the shower. Silica rises
  from 3.36 to 44.24 MeV. These media have different sampling fractions.
* At |η| = 4 and 10°, even **total silica decreases** for electrons,
  from 106.61 to 30.44 MeV (−76.17 ± 3.03 MeV). The F1 core contributes
  only 0.21 MeV on average. The new upstream material changes where sampling
  occurs. A uniform improvement in electromagnetic response cannot be inferred.
* The π⁻ mean change in kinetic energy escaping the air world at |η| = 3.4,
  10° is +0.07 ± 0.20 GeV. At |η| = 5 it is +1.01 ± 0.95 GeV. The latter
  needs more events to resolve its tail. The world boundary sits far outside
  the calorimeters, so these numbers cannot measure local shower leakage.

![Forward silica by end at the same global azimuth](ends.svg)

[PNG](ends.png) · [SVG](ends.svg)

At |η| = 3.4 and 10°, the F1 electron silica means are **73.89 MeV at −z**
and **24.03 MeV at +z**. The [negative assembly](../combined-calo/forward.md)
is rotated around x by π. The same global φ samples different local azimuths
and fibre positions. Small error bars at a fixed direction omit
the variation across directions.

### Does the difference follow the end or the local angle?

![Independent F1 check at matched local azimuths](mirror.svg)

[PNG](mirror.png) · [SVG](mirror.svg) · [Mirrored results](mirror.json)

A separate exploratory run used 240 new F1 electrons at 50 GeV and a
fresh seed. It crossed both signs with global φ = ±10° at five absolute η
values. At |η| = 3.4, comparing opposite global angles gives the following
means in MeV for matching local directions.

| Local φ | −z | +z | −z minus +z |
| ---: | ---: | ---: | ---: |
| −10° | 72.45 | 71.06 | +1.39 ± 3.30 |
| +10° | 26.40 | 25.38 | +1.03 ± 1.82 |

The large split follows **local azimuth** at this pointing. No end difference
is resolved here. The test samples only two local angles and cannot establish
uniformity or exclude smaller end effects. All 22,329 saved hits passed
readback. There were no step-to-cell discrepancies above 10⁻⁸ GeV.

## Validation status

[Run records and controls](results.json) cover all 5,184 pilot events and
432 additional numerical controls. Geant4 completed all eight jobs without
a logged G4Exception. ROOT repeated the known HCAL Arb8 automatic vertex
reordering messages during construction. We kept those solids unchanged.

* Both volume managers covered 442,456 F0 and 488,080 F1 sensitive placements.
  All five collections were read for every event, including empty collections.
  All 2,194,594 F0 and 2,124,320 F1 saved hits passed channel membership and
  count checks. The largest absolute event/collection difference between
  native and saved sums was 1.95 × 10⁻⁷ GeV or less, within float tolerance.
  All 225,627 forward hit positions matched their assigned fibre centres.
  These positions carry no longitudinal shower information.
* **Step-to-cell closure failed in four events.** LAr endcaps lost 1.7312 MeV
  in three F0 events and 0.2221 MeV in one F1 event. These events are retained
  with their original hits. No case at |η| = 3.4 was affected.
* A single worker reproduced every saved cell fingerprint in both 72-event
  prefixes. Reducing the active step from 5 to 1 mm or range cut from 0.7 to
  0.35 mm changed every fingerprint. In F1 the mean absolute event shifts
  in silica were 7.4 and 12.5 MeV respectively, with signed means of −1.3
  and +2.3 MeV. These mixed-species controls measure sensitivity to rerunning
  the cascades. One shower per sign, particle and direction cannot bound
  numerical bias within a bin.

### Why four deposits were lost

The [diagnostic replay](midpoints.json) reproduced the saved hit fingerprints
of all 5,184 events. In each failed step the pre-step point lies on the
inner cylinder within numerical precision, and the post-step point lies
in the wheel. The straight chord's arithmetic midpoint falls below the
inner radius by more than the [10⁻⁸ mm segmentation guard](../../../prototypes/calorimeter/LArEndcap.cpp).
DDG4 rejects the midpoint before creating the cell contribution. The
observed local points and volume IDs match both sets of DDG4 errors.
This is the [previously observed turbine problem](../lar-gap10k/README.md).

| Case | Event | Primary | η | Wheel | Midpoint inside bore [µm] | Missing [MeV] |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| F0 | 1280 | 80 GeV π⁻ | −2.5 | 1 | 1.12055 | 0.904979 |
| F0 | 1714 | 80 GeV γ | −3.2 | 0 | 0.88766 | 0.773369 |
| F0 | 2182 | 50 GeV γ | +3.2 | 0 | 0.00055 | 0.052871 |
| F1 | 1715 | 80 GeV π⁻ | −3.2 | 0 | 0.37223 | 0.222145 |

After accounting for the four steps, the largest residual in any event
and collection is 5.24 × 10⁻¹³ GeV. Their missing energy amounts to 0.514 parts per million
of the pilot LAr endcap deposit in F0 and 0.076 in F1. The small aggregate
fractions do not establish a local inefficiency bound or a difference in
failure rate between designs. No hit was added and no guard was relaxed.

The first diagnostic attempt registered the stepping observer twice.
Its step counts doubled, so we discarded its results. The corrected replay
registers one action and checks step counts against the original. Neither
attempt contributes to the pilot statistics.

## What remains open

This is raw energy deposition with zero field and no optical transport,
digitisation, calibration or reconstruction. The isolated world omits the
tracker, beam pipe, machine shielding and unresolved external services
and supports listed in the [interface record](../combined-calo/interfaces.md).
There is no detector acceptance or performance sign-off.

1. Resolve the LAr midpoint policy separately and rerun the affected seeds
   with regression checks against unchanged channels.
2. Extend the mirrored scan to both sides of each seam and the |η| = 3.2–4.0 transition at mirrored
   local φ with finite angular spreads. Measure leakage at an assembly boundary,
   repeat the cut and step variations with statistics and resolve the pion tails.
3. Define the optical response, common reconstruction method and regional
   acceptance margins. Train geometry-specific calibrations on fresh events
   and reserve independent confirmation data as in the
   [coupled validation plan](../coupled-calorimeters/protocol.md).
