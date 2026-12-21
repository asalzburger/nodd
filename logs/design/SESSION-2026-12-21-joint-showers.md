# SESSION-2026-12-21-joint-showers — 50 GeV showers at the tracker services and calorimeter seams

## Scope and selected conversation

Stage B, M1, TASK-JOINT-SHOWERS, [draft PR #182](https://github.com/asalzburger/nodd/pull/182).
Start at `69b3ef7a316e1329b5a9a4d03f57bbc781dc889c`. The working tree was clean.
The assistant proposed matched 50 GeV electron, photon and pion showers
at the service concentrations and calorimeter seams. The user replied
“Alright, go on with it.” The study uses π⁻ as in the commissioning pilot.
The [protocol](../../docs/validation/joint-showers/protocol.md) defines
the 19 directions, both signs, fresh seed and 32 repetitions before
production. This sample supports comparisons of means. Rare pion losses
and a calibrated resolution measurement require more statistics.

## Implementation and controls

The installed Spack setup and lock fingerprints differed from the
registry. Rechecked setup, packages, imports and all twelve datasets.
DD4hep 1.38, ROOT 6.40.04 and Geant4 11.4.3 matched the earlier pilot.
No shared dependencies changed.

The three explicit read-only assignments below recommended matched
event-level differences and equal weighting of signs, locally mirrored
forward directions, two flanks and a sector interior control, independent
world-exit scoring, and reuse of the existing EDM4hep validation.
I retained separate observer streams for the seven disjoint material
owners and for the native sensitive step and cell audit. The volume lookup
first encountered a generic DD4hep handle at compile time. Switching to
the explicit detector inventory and typed lookups resolved the error.
DDSim executes the steering script without a file variable, so the first
serial launch stopped before transport. The repaired loader uses the
steering argument. That failed attempt stays outside all denominators.

The [launch revision](https://github.com/asalzburger/nodd/commit/547f5067d30d64592999a9c1e86a4bfe4e858ed2)
records the serial control sources and the main production runner.
The preceding control started before that commit with the same hashes.
Follow the [reproduction commands](../../docs/validation/joint-showers/reproduce.md).
The control passed before the three sequential main runs. The launcher
sampled the output filesystem every five seconds with a 20 GiB stop.
Raw worker streams, ROOT products and score rows stay local. The source-only
draft lacked tracking and ledger files until GitHub assigned its number.

## Accounting

The [material resumption receipt](../usage/USAGE-2026-12-21-material-resumption.json)
added 8,280,183 previously unrecorded tokens to the original #181 journal.
The [three initial shower assignments](../usage/USAGE-2026-12-21-joint-showers.json)
account for 7,107,871 input and 7,132 output tokens, totalling 7,115,003.
Recovery selected explicit client thread IDs. The parent assignment
records, turn boundaries and visible responses were matched before
import-usage dry runs, imports and interaction synchronization. Native
profile loading and actual execution models were unverified. Cached input
and reasoning output are subsets. The ongoing parent turn is excluded.

## Specialist assignments

Explicit read-only assignments at 69b3ef7a316e1329b5a9a4d03f57bbc781dc889c. No owned files. Report citations, checks and limitations to the coordinator, then stop.

The pinned inputs were docs/validation/joint-material/README.md, docs/validation/joint-material/protocol.md, docs/validation/joint-transport/protocol.md, tools/joint_transport/Audit.cpp, tools/joint_transport/pilot.py, tools/joint_transport/steering.py, tools/joint_material/Scan.cpp

- SHOWER-PHYS (PhysVal) Assess design and statistics for a 50 GeV e-, photon and pi- matched comparison of the utility slot, bundle, HCAL and F1 seams on both ends. Specify defensible energy, leakage and uncertainty measures, minimum controls and limitations.
- SHOWER-IF (SysArch) Check the proposed material-study seam and panel pointings and role boundaries, including which nearby off-seam rays to use on both ends. Explain risks for attributing changes.
- SHOWER-EXEC (SoftEng) Review the Geant4 transport options to maximize reliability for a compact shower study with per-event energy accounting. Inspect existing JointAudit geometry mapping, DDG4 action hooks, event seeding, worker cost and spillover pitfalls. No execution.

## Independent results check

SHOWER-CHECK assigns PhysVal a read-only review at
`5246baf9f3ec5dbec973997cc6bcbffa3239cce3`. The reviewer owns no files.
Inputs are the shower report, protocol, results, bins, paired differences,
contrasts and the campaign, verify and reduce scripts. Return an independent
numerical check, references, limitations and any necessary corrections.
Stop after reporting. No transport, subdelegation or sign-off.

PhysVal independently recomputed the published means, errors and counts
from the aggregates. All 4,104 paired means and 486 angular contrasts
agreed within rounding. The reviewer checked the nine pinned files
without repeating event-level readback or transport. I retained the
fixed-angle claims and the limits on the HCAL tail measurement.

The [review receipt](../usage/USAGE-2026-12-21-shower-review.json) adds
1,841,684 tokens. The four closed specialist turns for #182 now account
for 8,947,327 input and 9,360 output tokens, totalling 8,956,687.
The project has 4,413,721,264 observed tokens from 757 disjoint turns.
111 of 364 sessions lack counters. This remains a partial count.

## Findings and disposition

[Results and figures](../../docs/validation/joint-showers/README.md)
cover 10,944 production events, 9,405,787 persisted hits and 114
excluded serial controls. All replay comparisons passed. The worker
logs and hit checks were clear. Minimum sampled free space was 173.4 GiB.
The three offline suites passed 31 tests. Regenerated SVG and PNG
figures for all four comparisons and inspected their rendering.

At the aligned F1 seam and absolute η of 4.0, 31/32 positive-end and
30/32 negative-end photons exceeded 25 GeV of world-exit kinetic energy
in C. A finer scan and mechanical assessment of split coverage come
first. Compare the additional fixture at the same angle in B and C
before contrasting service routes. Its extra reduction of active LAr
along the bundle relative to the utility slot was 357.8 ± 53.7 MeV
for electrons and 260.0 ± 49.8 MeV for photons. One large pion escape
at the HCAL Barrel seam leaves its tail probability unresolved.

Checked project records, software inventory, session logs, interaction
links and token build locally. The draft is stacked on #181. No change
to the baseline, detector geometry, validation policy or sign-off.
