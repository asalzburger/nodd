# Joint tracker and calorimeter Geant4 pilot

**DRAFT / PROTOTYPE · 2026-12-21 · [PR #180](https://github.com/asalzburger/nodd/pull/180)**

The tracker and all six calorimeter readouts ran together in one DD4hep
world. All 384 main events were read back from EDM4hep. Each of the 13
collections in the full prototype recorded hits somewhere in the sample.
The observer and saved files agreed on the count and 64-bit cell addresses
of all **339,895 hits** in the three main samples.

[Protocol and directions](protocol.md) · [Reproduction](reproduce.md) · [Run receipts](results.json) · [Binned projections](projections.json)

## What changed between samples

Each row uses the same 128 primaries at 50 GeV total energy. We sent a
muon, electron, photon and negative pion towards both ends at each of
16 pointings. Geant4 11.4.3 used FTFP_BERT at zero field, a 0.7 mm range
cut and seed 21261221. All three main runs used four workers.

| Case | Content | Sensitive placements | Readouts | Saved hits | ROOT file (MiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| A | Calorimeters | 498,352 | 6 | 104,622 | 164.5 |
| B | A + beam pipe and DES043 tracker | 545,034 | 13 | 116,683 | 167.7 |
| C | B + 392 passive tracker signal pieces | 545,034 | 13 | 118,590 | 166.9 |

The calorimeters include the [later service bend at |z| = 3660 mm](../hcal-entry/README.md),
the [compact HCAL Endcap](../compact-hcal/README.md) and F1. Systems 13
and 16 are both HCAL Barrel. The tracker adds 46,682 sensors, existing
support and service material. C adds the [signal panels and routes](../tracker-panels/README.md).
The passive additions introduce no sensitive placements. The two pixel
endcaps have separate collection names to retain their system identities.

## What the hits look like

[![Four saved-hit projections in the full prototype](events.png)](events.svg)

[Event displays in SVG](events.svg) · [PNG](events.png)

Each panel projects one event onto the positive half of the R–z plane.
Markers combine hits in 10 mm × 10 mm bins separately for each system.
The bin edges start at zero and end at 8500 mm in z and 6000 mm in R.
Marker size uses the summed deposit in MeV. Shaded envelopes give context.
The dots are saved hit positions, including secondaries. No tracks were fitted.

[![Events with hits for each readout and pointing](coverage.png)](coverage.svg)

[Readout coverage in SVG](coverage.svg) · [PNG](coverage.png)

Each cell counts how many of eight primaries produced at least one hit
in that readout. The same event can populate several rows. The paired
directions at |η| = 2.245 sample the concentrated signal route and the
utility slot. Neither hit counts nor empty cells estimate efficiency or
the service material penalty on this fixed grid.

## Validation and controls

- ROOT screened 10,818, 36,331 and 36,332
  distinct mothers for A, B and C respectively. It reported no overlaps
  or extrusions at 0.001 mm. All local transforms passed the rigid-frame checks.
- ROOT emitted no `TGeoArb8::ComputeTwist` messages during the three
  native screens or six corrected transport runs. No Geant4 exception
  or navigator diagnostic appeared.
- All six runs passed native and persisted hit checks. The largest absolute
  hit or collection energy difference was 9.34e-08 GeV. All were within
  the [mixed tolerance](protocol.md). The largest difference between positive
  step deposits and native hits was 2.11e-13 GeV. None exceeded 10⁻⁸ GeV.
- A second A run without the extra HCAL production region reproduced
  128/128 saved-event fingerprints. Two single-worker runs of C, with
  and without the region, each matched the first 16/16 main events.
  The fingerprints cover sorted system IDs, cell IDs, energies and positions.
  These 160 control events are excluded from the main sample.

## HCAL Barrel vertex order

The [previous pilot](https://github.com/asalzburger/nodd/blob/241e33b9b9665725f120269b1d50f7a51fd523dd/docs/validation/joint-transport/results.json)
reported 153 automatic ROOT corrections per load. All came from two
HCAL Barrel systems. The common trapezoid exporter writes corresponding
counterclockwise XY loops at the two local z planes. The
[HCAL adapter](../../../prototypes/hcal_response/Arb8.h) now checks both
faces and passes corners 0, 3, 2, 1 on each to DD4hep when reversal is
needed. This preserves the four connecting edges. Clockwise input passes
unchanged. Opposite winding and non-convex or degenerate faces fail.

| Native templates in the same XML | Compared | Identical |
| --- | ---: | ---: |
| HCAL Barrel system 13 | 97 | 97 |
| HCAL Barrel system 16 | 56 | 56 |

The [before and after check](winding.json) loads each library in a
separate process. The ordered coordinates of all eight vertices, half-length,
material name and volume agree exactly with the earlier ROOT-corrected
solids. The three compact pairs and overlap reports are unchanged.
All 384 main events and 160 controls have identical saved-hit fingerprints
across the change. The [launcher](../../../tools/joint_transport/pilot.py)
and reducer reject future reordering diagnostics even if DDSim exits
successfully.

## Wall time on this node

| Case | Approximate seconds to the first event | DDSim wall time (s) |
| --- | ---: | ---: |
| A | 69.9 | 88.9 |
| B | 588.3 | 610.7 |
| C | 595.2 | 618.2 |

The first-event estimate uses the creation times of the storage log and
the first worker stream, opened at the beginning of an event. File creation
times may be unavailable on another filesystem. The wall time includes
initialization, processing and shutdown. A sample during the original C initialization
showed Geant4 building its production-cut tables before the map hook ran.
The one-worker region control therefore cannot predict four-worker startup.
These timings describe this machine and load. Avoid extrapolating total
wall time per event to a larger campaign.

## Storage observed on this node

The initial pilot started at about 189 GiB free and reached a sampled
low of 170.5 GiB during concurrent geometry checks. The corrected
rerun started at 179.3 GiB, reached **167.5 GiB** on the 30-second monitor
and finished at 178.1 GiB. The joint directory held **3.17 GiB** after
readback, including both sets of raw events, generated geometry,
commissioning files, logs and temporary analysis output. This volume
also serves other processes and system swap.

The corrected main ROOT files totalled 499.0 MiB, or 711.1 MiB with
the three controls. The launcher sampled free space every five seconds
during transport, with a minimum of 176.4 GiB across the six reruns.
The 20 GiB stop threshold never triggered. Run B and C sequentially to
limit memory pressure. The [receipts](results.json) give per-run byte
counts and minima. Raw events and logs stay local.

## Scope of the result

This pilot verifies transport and hit persistence for the sampled prototype.
It leaves the baseline selector unchanged. It excludes the magnetic field,
external ECAL service payload, unresolved cold connections, muon systems,
digitisation and reconstruction. The next study can compare upstream
material and shower response in matched directions with independent
statistics. Calibration, resolution, leakage and engineering acceptance
remain open.
