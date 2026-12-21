# Joint Geant4 showers at tracker services and calorimeter seams

**DRAFT / PROTOTYPE · 2026-12-21 · [Protocol](protocol.md) · [Reproduction](reproduce.md) · [Run records](results.json)**

**Prioritise the F1 split at |η| = 4.0.** In 61 of 64 photon
events aimed directly at the split in C, more than half the incident
energy escaped the simulation world. At the
two adjacent pointings the mean escaped energy was below 0.01 GeV.
The tracker signal bundle also produces a measurable local reduction in
electromagnetic deposits. The HCAL Barrel pion sample leaves the rate of
rare large escapes unresolved.

We followed the [material scan](../joint-material/README.md) with 50 GeV
electrons, photons and negative pions at 19 pointings on each end.
Each table entry gives a mean ± one statistical standard error with
32 independent primaries per end, weighted equally between signs.
Counts refer to the 64 events combined. Values displayed as zero may
include rounding. Select any PNG to open its SVG.

- **A** contains the ECAL, HCAL and F1.
- **B** adds the pipe and DES043 tracker, including its existing services.
- **C** adds 392 passive pieces representing tracker signal routing.

All three worlds share one calorimeter geometry. We matched primary IDs
and seeds across worlds at zero field. The observables are raw deposits
and world-exit kinetic energy excluding neutrinos. They cannot establish
calibrated response, resolution, efficiency or acceptance.

## Forward split

[![World-exit kinetic energy for three particle species along the F1 split and at three control angles](forward.png)](forward.svg)

| Absolute η and species | A seam (GeV) | B seam (GeV) | C seam (GeV) | C at 10° (GeV) | C seam above 25 GeV |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4.0 Electron | 49.47 ± 0.04 | 36.70 ± 2.29 | 36.31 ± 2.27 | 0.00 ± 0.00 | 49/64 |
| 4.0 Photon | 49.69 ± 0.13 | 45.98 ± 1.23 | 46.51 ± 1.05 | 0.00 ± 0.00 | 61/64 |
| 4.0 Negative pion | 45.16 ± 1.59 | 30.03 ± 2.89 | 29.89 ± 2.91 | 0.00 ± 0.00 | 39/64 |
| 5.0 Electron | 14.00 ± 1.81 | 8.09 ± 1.23 | 8.77 ± 1.24 | 0.14 ± 0.03 | 7/64 |
| 5.0 Photon | 27.61 ± 2.60 | 25.47 ± 2.56 | 28.11 ± 2.46 | 0.05 ± 0.01 | 35/64 |
| 5.0 Negative pion | 19.41 ± 2.94 | 13.11 ± 2.61 | 13.00 ± 2.58 | 0.68 ± 0.29 | 16/64 |

The F1 split lies at local φ = 90° on both ends, corresponding to global
90° and 270°. At |η| = 4.0 the effect already appears in A. Adding the
pipe and tracker reduces mean escape on the split but leaves a large
effect in C. At |η| = 5.0 the core split also matters, particularly for
photons. No pointing measures the angular width of either loss.

**Next test.** Scan finely across the aligned collar and core openings
on both ends, including engineering clearances. Compare the present
split to mechanically feasible staggered or overlapping coverage using
the same seeds, controls and world-exit score. Retain the |η| = 5.0
probe to test the core independently of direct collar sampling.

## Tracker services

[![Deposits in the additional signal routing and matched changes in active LAr and total calorimeter deposits](services.png)](services.svg)

| Direction and species | Signal deposit C (MeV) | LAr B − A (MeV) | LAr C − B (MeV) | All calorimeters C − B (MeV) |
| --- | ---: | ---: | ---: | ---: |
| Bundle Electron | 1074.1 ± 48.8 | −576.9 ± 31.3 | −378.8 ± 44.0 | −1120.0 ± 106.7 |
| Utility Electron | 52.8 ± 2.9 | −465.4 ± 27.3 | −21.1 ± 30.8 | −72.7 ± 54.6 |
| Panel Electron | 206.0 ± 15.0 | −173.2 ± 22.0 | −120.6 ± 24.6 | −190.3 ± 40.5 |
| Bundle Photon | 765.4 ± 68.7 | −347.6 ± 34.4 | −275.6 ± 43.7 | −834.0 ± 102.4 |
| Utility Photon | 29.4 ± 3.6 | −307.1 ± 28.9 | −15.6 ± 23.9 | −10.9 ± 45.1 |
| Panel Photon | 141.7 ± 21.0 | −105.6 ± 18.4 | −92.0 ± 21.9 | −153.0 ± 36.6 |
| Bundle Negative pion | 134.9 ± 22.8 | 1033.9 ± 296.7 | 2.5 ± 211.6 | −582.9 ± 275.7 |
| Utility Negative pion | 23.3 ± 6.3 | 457.7 ± 229.8 | 303.5 ± 174.0 | −70.8 ± 346.7 |
| Panel Negative pion | 56.7 ± 11.7 | 625.2 ± 261.8 | 305.4 ± 262.8 | 431.7 ± 323.2 |

At |η| = 2.245 the bundle and utility slot already differ in B.
Subtract B at each angle first. The extra change in active LAr along
the bundle relative to the utility slot, (C − B) at the bundle minus
(C − B) at the slot, is **−357.8 ± 53.7 MeV for electrons**
and **−260.0 ± 49.8 MeV for photons**.
For pions the change is −301.0 ± 273.9 MeV,
too imprecise for the same conclusion. The panel centre uses a different
η. The utility slot still contains material. The signal column counts
energy deposited in the passive fixture itself.

Review the load and azimuthal concentration of the bundle before
freezing the route. Repeat with the remaining ECAL service payload
when it is defined. These contrasts apply to the modelled fixture only.

## F1 collar at |η| = 3.4

[![Saved collar fibre energy and total deposits in F1 and HCAL for four local angles](collar.png)](collar.svg)

| Particle | Collar seam (MeV) | Collar at 10° (MeV) | Zero on seam | HCAL seam (GeV) | HCAL at 10° (GeV) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Electron | 10.94 ± 2.21 | 27.63 ± 1.34 | 19/64 | 24.28 ± 1.28 | 0.00 ± 0.00 |
| Photon | 7.82 ± 1.84 | 25.12 ± 0.57 | 34/64 | 31.58 ± 1.50 | 0.00 ± 0.00 |
| Negative pion | 6.87 ± 1.91 | 16.35 ± 1.90 | 39/64 | 28.59 ± 1.89 | 17.18 ± 1.99 |

Here the shower often continues into the HCAL. For example, 34 of 64
photons have no saved collar deposit on the seam, yet the sample averages
31.58 GeV in HCAL and less than 0.01 GeV escaping the world. The collar
column measures deposited energy in sensitive fibres. A zero in this
column alone cannot identify an escaping shower.

## HCAL Barrel at |η| = 0.94

[![Negative pion deposits and escape at the HCAL Barrel seam, its two flanks and the sector interior in A, B and C](barrel.png)](barrel.svg)

| Global φ | HCAL active (MeV) | HCAL all material (GeV) | Escape (GeV) | Above 25 GeV |
| --- | ---: | ---: | ---: | ---: |
| 11.25° | 216.8 ± 18.4 | 17.13 ± 1.79 | 0.457 ± 0.457 | 1/64 |
| 11.0° | 194.3 ± 18.8 | 14.86 ± 1.71 | 0.075 ± 0.075 | 0/64 |
| 11.5° | 192.1 ± 18.4 | 14.92 ± 1.72 | 0.020 ± 0.020 | 0/64 |
| 5.625° | 230.1 ± 20.9 | 17.08 ± 1.78 | 0.000 ± 0.000 | 0/64 |

In C, the mean active HCAL deposit for negative pions at 11.25° differs
from the average of the 11.00° and 11.50° flanks by
23.6 ± 22.6 MeV.
The corresponding difference in escaped energy is
0.41 ± 0.46 GeV. The single event above
25 GeV on the seam dominates that sample's mean escape. The straight-ray
material minimum warrants a higher-statistics tail study even though
the mean active deposit shows no clear deficit here.

## Execution and checks

| Sample | Events | Saved hits | Flagged events | ROOT GiB | Minimum free GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 3648 | 2,792,016 | 0 | 5.29 | 184.7 |
| B | 3648 | 3,294,281 | 0 | 5.38 | 179.0 |
| C | 3648 | 3,319,490 | 0 | 5.37 | 173.4 |
| Serial A | 114 | 91,472 | 0 | 0.16 | 190.1 |

The 10,944 production events cover 342 signed bins. The serial control
reproduced the first 114 A events in the parallel run and is excluded
from all estimates. Readback found no flagged step-to-hit comparisons
and the transport logs had no monitored errors. The 20 GiB storage
guard never fired. Raw event files remain local.

Use the [signed bins](bins.json), [paired differences](paired.json)
and [angular contrasts](contrasts.json) to inspect individual probes.
The [protocol](protocol.md) defines exact angles, scores and errors.
This study changes no geometry and confers no detector sign-off.
