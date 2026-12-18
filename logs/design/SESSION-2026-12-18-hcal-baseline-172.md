# Combined calorimeter baseline and merge preparation

User request, verbatim — “Record this as new baseline, resolve conflicts in #171, include token accountings in #172 and prepare for merge.”

## Selection

[ADR-013](../../docs/decisions/ADR-013-combined-calorimeter-baseline.md)
records the selected E/600 F1 geometry with the HCAL Barrel and Endcap
around the service bend. The clean starting revision for this update,
`cf495ff55c44663893af12eced1c8a714034be10`, is the geometry reference.
[The selection](../../detector/config/combined-calorimeter-baseline.json)
pins the model, case, generator and hashes. The earlier tracker plus ECAL
selector retains its own dimensions. No new transport or technical approval.

The [#171 resolution](SESSION-2026-12-18-hcal-merge-171.md) carries
the #169 and #170 history to main for review. Its resolved head
`fb4ee225f40ecbcfef76b4af2fe5fe1c24d935ee` was merged into the #172
branch. Joined tasks and PRs by ID, retained both software evidence lists
and regenerated the inventory. The connector returned 403 for a PR update.
The authenticated CLI handled the base and PR descriptions. Merge #171
first and ensure #172 targets main after that merge. No merge to main
was requested.

## Checks

Verified the three local DD4hep artifact hashes against the selection.
Replayed the selected drawing and regular maps from retained evidence.
The combined interface test caught a changed hash after inserting a link
into ADR-012. Restored that input byte for byte and linked the new decision
through the register. All 69 offline tests passed across the six suites.
No fresh simulation was required for a baseline record. The technical
limitations and the previous specialist assessments are in the
[study journal](SESSION-2026-12-18-hcal-paired-faces.md).

## Closed-turn reconciliation

[Recovery inventory](../usage/USAGE-2026-12-18-pr168-172-closure.json).
Matched coordinator turn IDs to the visible user inputs and responses in
the app and to the persisted counters. Five additional closed turns
contribute 81,823,911 input and 177,082 output tokens, or 82,000,993
total. The existing 14 turns retain their original owners. The decision
and the first combined geometry were one turn. Its owner is #168 and
#169 carries a reference. The initial gap inquiry and general planning
preceded this series. The live merge-preparation turn is excluded.

| Canonical PR owner | Closed turns | Input | Output | Total |
| --- | ---: | ---: | ---: | ---: |
| #168, including the shared #169 turn | 1 | 19,056,228 | 46,217 | 19,102,445 |
| #169, other work | 4 | 31,356,090 | 46,947 | 31,403,037 |
| #170 | 4 | 32,847,456 | 77,086 | 32,924,542 |
| #171 | 6 | 27,007,799 | 66,697 | 27,074,496 |
| #172 | 4 | 18,974,267 | 53,460 | 19,027,727 |
| **Distinct total** | **19** | **129,241,840** | **290,407** | **129,532,247** |

Of the input, 127,285,256 tokens were cached. The #172 study comprises
4,704,165 tokens from three specialists and 14,323,562 from the closed
coordinator turn. The original journals describe what was available
when first published. These totals supersede their partial counts.
Public discussion snapshots include review approvals on #168 and #170
and no substantive new comment text. Replaced redundant curated prompt
copies with the corresponding visible turn evidence. Historical messages
can contain earlier proposals and partial totals. Reviewed local path
redactions and synchronized all five PR ledgers.
