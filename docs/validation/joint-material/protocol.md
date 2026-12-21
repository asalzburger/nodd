# What each ray measures

**DRAFT / PROTOTYPE · [Results](README.md) · [Reproduction](reproduce.md)**

## Fixed inputs and directions

The three [pilot worlds](../joint-transport/README.md) share the corrected
HCAL Barrel, the compact HCAL Endcap, F1 and the two LAr sections. A has
only these calorimeters. B adds the beam pipe and the DES043 tracker with
its existing services. C adds only the passive [signal fixture](../tracker-panels/README.md).
There is no additional external ECAL cable load in the air jackets.
None of the samples includes magnet or muon material.

In each world a Geant4 particle gun starts one neutral 1 GeV geantino per
event at the origin, with no field. The only process is transportation.
For each of the 1,000 × 1,000 bin centres over −5 < η < 5 and
0° ≤ φ < 360°, the initial direction is
(cos φ / cosh η, sin φ / cosh η, tanh η). Spacing is 0.01 and 0.36°.
Both ends share global φ. The million directions are uniform in η and φ.
A mean over this grid is a geometric average with no collision or solid-angle
weighting. Quantiles describe angular variation. They give no statistical
error or probability for a particle from a collision.

Another 452 rays per world probe the same 16 pointings as the pilot plus
eight controls on both ends, then 101 offsets at each of two seams per end
(−0.50° through +0.50°, step 0.01°). These rays enter neither the regular
means nor the map bins. Some repeat selected central directions.
See [all pointings and seam curves](targets.json) and the
[grid generator](../../../tools/joint_material/campaign.py).

## Material accounting

For each positive step, add its length divided by the **pre-step** Geant4
material radiation length and nuclear interaction length, respectively.
The full detector total excludes the world alone. Gas and air inside
detector volumes remain in their owners. The world path is kept separately.
Each logical volume belongs to one DD4hep subtree, associated before the
conversion flattens assemblies. Missing or ambiguous ownership stops a run.

| Quantity | Included material |
| --- | --- |
| Pipe + tracker | Bore, Be wall, sensitive planes and passive tracker material in systems 1–7 |
| Signals | System 17 panels and routes only, including effective material |
| ECAL | Systems 10 and 11 including passive material |
| HCAL | Both HCAL Barrel IDs 13 and 16 together, plus Endcap 14 |
| FCAL | Entire F1 system 15, including the hadronic core |
| Before ECAL | Detector path strictly before the first positive sensitive step in 10 or 11, including any passive ECAL and preceding FCAL |

A ray without sensitive LAr has **no upstream value**. It can still cross
FCAL or HCAL. In particular, forward material before LAr can include F1.
Do not attribute that entire depth to tracking. The paired differences
use only common entries for the upstream measurement. Independently compare
B − A with the pipe and tracker sum, and C − B with the system 17 sum, both
over whole paths and before LAr. Count residuals above 10⁻⁶ in either unit
and retain the maxima. This is a numerical diagnostic, with no detector
performance criterion implied.

The coverage diagnostic sums only ECAL, HCAL and FCAL nuclear depth.
A thin direction in this table has less than one interaction length in
the three calorimeters together. This threshold highlights extreme paths
for review. It is independent of whether the ray touches a sensitive
placement. The regular grid can miss narrow seams, so a count of zero
does not exclude cracks between bin centres.

## Navigation and controls

[Scan.cpp](../../../tools/joint_material/Scan.cpp) resolves each unique
converted sensitive path ID against the native DD4hep volume manager.
The converter follows the [DDG4 geometry construction example](https://dd4hep.web.cern.ch/dd4hep/reference/Geant4DetectorGeometryConstruction_8cpp_source.html#l00168)
(SRC-DDG4-GEOMETRY-CONSTRUCTION, lines 168–186).
Every positive sensitive step also requires a known DDG4 touchable ID and
the expected system bits. These are physical placements. An HCAL carrier
can contain many tiles. A crossing need not yield a recorded hit. A distinct
address count describes the sample and does not require an IP ray to reach
every placement. See the [pilot](../joint-transport/README.md) for EDM4hep
hit readback.

Every event must leave the box once, follow a straight line to within
0.0001 mm, and deposit zero energy. Zero steps are counted and ten consecutive
ones abort transport. The Be wall is 0.8 mm thick. Its expected radial
crossing length is 0.8 cosh η mm throughout this scan. The independent
checks require absolute errors below 10⁻⁵ mm on this path, 10⁻⁷ on its
two material integrals and 10⁻⁸ on detector ownership sums. We also screen
the logs for geometry corrections and transport errors. Ordinary DDG4
assembly conversion messages are retained locally.

The main runs group 124 HCAL carrier templates into a separate region with
default cuts. No secondaries are produced. The one-worker C run repeats
the targets with the same grouping. The one-worker A replay uses a single
region, jointly testing the worker and region changes. The reducer compares
all 42 numerical fields of each target directly, without rounding.

## Reading the files

- [Run receipts](results.json) contain provenance, geometry and grid checks,
  counts and unrounded summaries. The per-run navigation counts include
  targets. Sections named `regular` and the paired summaries exclude them.
- [Map data](maps.json) store rows in increasing signed η, then global φ.
  A coarse bin contains 10 × 10 directions. Crossings count rays with any
  positive sensitive path per subsystem. A ray can count in multiple maps.
  The before-ECAL denominator is `entries`. A value of −1 marks no entry.
- Profiles average 5,000 grid directions per Δη = 0.05 interval, with the
  upstream denominator recorded separately. Each material pair is ordered
  X₀ then λᵢ. Service detail shows maxima in 0.02 × 1.8° bins, increasing
  |η| from 1.6 to 2.6, negative end then positive end.
- [Dedicated scans](targets.json) list A, B, C in that order for upstream
  values. The remaining point values and the two seam arrays describe C,
  positive z then negative z. Binned rendering inputs use five decimal places.
