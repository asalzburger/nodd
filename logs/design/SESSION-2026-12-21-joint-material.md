# SESSION-2026-12-21-joint-material — Measure the joint prototype material budget and sensitive navigation

## Scope and evidence

Stage B, M1, TASK-JOINT-MATERIAL, [#181](https://github.com/asalzburger/nodd/pull/181).
Starting revision `cba64bb3c3e0bf339d426f6a5267e253420d346c` on the corrected joint pilot.
No uncommitted user changes. The six scanner and analysis files were
prepared as local scratch work and copied at branch creation.

## Selected conversation

The user asked, “Afterwards, please continue with a material budget campaign”.
The user also asked for prior token accounting and conflict resolution.
The [pilot follow-up](SESSION-2026-12-21-hcal-winding.md) records those
changes separately. The assistant kept the proposed A, B and C worlds
and one million regular directions per world. Dedicated seam, service
and acceptance probes supplement the grid. The PR remains a draft.

## Decisions and outcomes

Before the run three read-only assignments at
`3553d412ba6c3afaa33fc1c2f5aeaca6752ba042` examined DD4hep ownership
(MAT-ROLES, SysArch), sampling and interpretation (MAT-PHYS, PhysVal)
and geantino transport (MAT-EXEC, SoftEng). The role mandates were
provided explicitly. Native profile loading and execution model are
unverified. The [interaction record](../../interactions/pr-0181.json)
links the separate completed turns. These were technical checks only.

The coordinator used native subtree ownership and DDG4 mapping to
retain passive material through assembly flattening. A dedicated
transportation-only application avoids hit filtering and large EDM files.
The first positive sensitive LAr step defines the entrance. Separate
full-path and entrance sums keep forward overlap and misses visible.
The signal fixture contains effective material. The external ECAL
payload, unmodelled connections, magnetic field and shower response
remain outside this result. See the [study](../../docs/validation/joint-material/README.md)
for findings and the [protocol](../../docs/validation/joint-material/protocol.md)
for assumptions and checks.

## Commands and validation

The runtime was rechecked after ACTS Spack fingerprint drift. Existing
pilot inputs passed native screening. A short commissioning job and
serial targets preceded the [production and control sequence](../../docs/validation/joint-material/reproduce.md).
Free space was checked every five seconds per child with a 20 GiB stop
and independently sampled every 30 seconds before reboot. Only reduced data, figures
and provenance enter Git. An initial interactive preview imported the
pilot's plotting module after importing the launcher. Loading the study
renderer first or running its script directly resolved the name collision.
The first source-only draft failed PR tracking and ledger CI because the
new PR number was absent. The follow-up supplies both records.
The user requested a safe reboot point during B. A directory reservation
stopped the launcher before C. The intentional FileExistsError came after
B finished and before C transport began. The reservation was moved aside.
After the user said “Go on”, we rechecked the installed Spack versions,
all twelve datasets and the saved hashes of A, B and both controls before
starting C. The scanner executable was unchanged. The paired JSON lists
local checks and file changes.

## Changes and revision links

The [executed sources](https://github.com/asalzburger/nodd/commit/1cc3f26f0f62c50c162ee1dcdb2fd884570de277)
are on `codex/joint-material-budget`. Subsequent changes extend reduction,
graphics, offline tests and records. No detector geometry changed.

## Token accounting

Three closed specialist turns recovered from explicit client thread
counters were dry-run checked and imported using
`session_log.py import-usage --id SESSION-2026-12-21-joint-material`.
[Receipts](../usage/USAGE-2026-12-21-joint-material.json) give 2,413,898
input and 9,029 output, totalling **2,422,927**. Cached input and
reasoning output are subsets. The [shared parent](SESSION-2026-12-21-hcal-winding.md)
through the reboot checkpoint is recorded once in the winding session.
Its 40,997,793 input and 85,713 output tokens cover both PRs, including
the winding correction and the resumed accounting for earlier PRs.
Both ledgers reference that same turn. The current resumption turn
is still open and excluded. No per-PR split is inferred.

The project summary includes 4,379,397,975 input and 17,086,419 output
across 752 observed turns. Of 363 sessions, 111 have no recorded counters.

## Follow-up

Review thin seam directions and the modelled panel material in matched
shower tests. Neither a transport run nor merging the PR constitutes
design approval.

## Closed resumption turn

The [PR #182 follow-up](https://github.com/asalzburger/nodd/pull/182)
matched the completed resumption to its exact thread, turn and visible
messages. After a dry run, the [receipt](../usage/USAGE-2026-12-21-material-resumption.json)
added 8,265,119 input and 15,064 output tokens to this journal. These
8,280,183 tokens are separate from the earlier shared parent. No current
shower production estimate is included.
