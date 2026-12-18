# Calorimeter: select E/600 with F1 and reconcile usage for PRs 164–167

User request, verbatim — “F1 is the way to go, make this decision explicit, do the token accounting of the last PRs (can be in one decision pr with token accounting), then let's move on to the combined DD4hep geometry eith E/600 and F1.”

[ADR-012](../../docs/decisions/ADR-012-e600-f1-calorimeters.md) records the direct selection at 7f515e526715127d4e82ae878a6f1f20fc431a18, preserving F0 as the control. #167 merged into the open #166, which supplies the branch base. Formal reviews stay open.

## Accounting

Matched completed turn identifiers to local usage metadata and visible app records. Dry runs preceded imports into the six originating journals. Restored 13 turns, retained 11, refreshed GitHub snapshots, synced all four ledgers and checked their totals. [Recovery inventory](../usage/USAGE-2026-12-17-pr164-167-completion.json). The initial baseline question, general roadmap discussion and current work are outside these totals. Cached input and reasoning output are subsets. No recovered tokens are reassigned to this journal.

| PR | Closed turns | Input | Output | Total |
| --- | ---: | ---: | ---: | ---: |
| #164 planning | 8 | 20,508,100 | 51,473 | 20,559,573 |
| #165 material maps and publication | 7 | 35,089,625 | 89,419 | 35,179,044 |
| #166 services and explanation | 5 | 24,421,715 | 72,447 | 24,494,162 |
| #167 forward study | 4 | 25,621,689 | 58,301 | 25,679,990 |
| **Total** | **24** | **105,641,129** | **271,640** | **105,912,769** |

The session, ledger and token validators cover these changes. The combined geometry has its own journal.

[Draft PR #168](https://github.com/asalzburger/nodd/pull/168) was published from a separate clean worktree with the authenticated CLI and labelled enhancement, campaign:calorimeters and scope:baseline-design. The captured head precedes the journal commit. The active coordinator counter is unavailable until turn closure.
