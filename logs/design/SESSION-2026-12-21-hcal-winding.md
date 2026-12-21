# SESSION-2026-12-21-hcal-winding — HCAL Barrel face order

## Scope

[PR #180](https://github.com/asalzburger/nodd/pull/180) remained a draft
at `241e33b9b9665725f120269b1d50f7a51fd523dd` when this correction started.
It concerns the DES-045 HCAL adapter and the DES-046 sector geometry in the joint
transport prototype. It preserves the design, routing, readouts and recorded compact
bytes. The main agent implemented and checked this tightly coupled change.

## Selected conversation

User (summary) — How should the 153 vertex-order diagnostics be resolved?

User (verbatim) — “Go ahead, let's fix this first.”

Assistant (summary) — Correct the pairing at the DD4hep boundary and
compare native shapes and saved events before starting physics studies.

## Decisions and outcomes

Inspect the signed turns of both XY loops. Preserve clockwise input and
apply the permutation (0, 3, 2, 1) on each counterclockwise face. Reject
mixed winding, degenerate and non-convex faces. A direct check on ROOT
6.40.04 established the native permutation. System 13 contributes 97
templates and system 16 contributes 56. The two mirrored rail profiles
are covered by the same adapter.

## Commands and validation

The ACTS Spack preflight warned of changed setup and lock fingerprints.
Reverified DD4hep 1.38, ROOT 6.40.04, Geant4 11.4.3, DDG4, EDM4hep,
podio and 12 installed datasets. Used the dedicated HCAL build in the
[recipe](../../docs/validation/joint-transport/reproduce.md). The older
e600 build cache pointed at a different worktree, so it remains intact
as the control. The comparison loaded both libraries in separate ROOT
processes. All 153 ordered vertex arrays, capacities, materials and
half-lengths match. ROOT reported 153 reorders before and zero after.

## Token accounting

Imported only the newly closed original implementation turn into the
[original journal](SESSION-2026-12-21-joint-transport.md) after a dry run. The proposal and
three specialist turns were already accounted for. This follow-up uses
a separate session. The active correction turn has no final count yet.

## Follow-up on past PRs

The user requested a check of prior token accounting and resolution of
the remaining open calorimeter PR conflict. The #179 merge conflicted in the
documentation index and the collection time for #178. Retained the two
index entries and the later timestamp, and recorded the merged #179 head,
merge commit and date from GitHub. No detector input changed in this merge.

The 64 distinct previously reconciled turns on #164–178 matched their five
recorded counters. The #179 prototype closeout added 9,244,747 tokens
and the original #180 implementation added 38,018,224. Both were imported
into their own journals after dry runs and synchronized with their PRs.
Including the four previously recorded pilot turns gives 398,542,405
tokens across 70 distinct completed turns. The active follow-up and the
separate material study are outside that total.

## Final winding results

At 3553d412 the A control, A main and the two single-worker C runs
completed successfully. The B and C main samples ran at 5eb5900f
with identical binary and input hashes for the corresponding systems.
The [comparison](../../docs/validation/joint-transport/winding.json)
records six identical before/after populations, 544 matched fingerprints
and zero reordering diagnostics across all corrected runs. The three
overlap reports are byte-identical. Both SVGs regenerated unchanged.

The HCAL, stepped Barrel and service-entry suites passed 50 tests, plus
15 joint tests and the standalone C++ winding test. The added Linux CI
job initially caught last-bit differences in the analytical direction
and momentum calculations. A small floating-point allowance for those
derived quantities fixed portability. Saved-hit comparisons remain exact.

The separate storage monitor recorded 179.3 GiB at startup, 167.5 GiB
at its lowest sample and 178.1 GiB after readback. The minimum during
the six DDSim runs was 176.4 GiB. Raw samples and logs remain local.
The user subsequently requested the material campaign, tracked separately.

## Accounting after the reboot checkpoint

On resumption the client exposed the completed parent turn through
12:12 UTC. The [receipt](../usage/USAGE-2026-12-21-winding-material-checkpoint.json)
covers 274 requests with 40,997,793 input and 85,713 output tokens,
41,083,506 total. The correction, conflict resolution, earlier accounting
and [material work through the pause](SESSION-2026-12-21-joint-material.md) shared this
turn. The winding session is the single owner. Both PR interaction
records reference it. Its full duration extends beyond the winding
work itself. Do not sum PR references or add cache and reasoning subsets.
The separate specialist turns and the active resumption are excluded.
The import used session_log.py import-usage after an exact-ID dry run.
