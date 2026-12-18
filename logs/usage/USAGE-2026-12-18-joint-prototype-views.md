# Tracker and calorimeter prototype usage through PR #178

The [recovery inventory](USAGE-2026-12-18-joint-prototype-views.json) covers
the reduced-gap conversation from the first 1000 / 400 mm question through
the shifted HCAL entry, including its three delegated threads. This is a
conversation total. Some turns served several PRs.

| Thread | Completed turns | Observed tokens |
| --- | ---: | ---: |
| Coordinator | 22 | 237,279,608 |
| System architecture | 15 | 36,908,523 |
| Physics validation | 16 | 33,999,040 |
| Calorimeter layouts | 11 | 32,475,856 |
| **Total** | **64** | **340,663,027** |

Input was 339,801,677 tokens including 334,190,314 cached. Output was
861,350 including 183,560 reasoning tokens. Only input and output add to
the total.

## Three previously missing turns

| Original journal | Subject | Input | Output | Added |
| --- | --- | ---: | ---: | ---: |
| [#164](../design/SESSION-2026-12-16-ecal-reduced-gap-plan.md) | Opening gap question | 324,974 | 2,468 | 327,442 |
| [#166](../design/SESSION-2026-12-17-connected-service-sector.md) | Next steps after the first studies | 1,287,779 | 1,800 | 1,289,579 |
| [#178](../design/SESSION-2026-12-18-hcal-entry.md) | Shifted service entry implementation | 15,252,614 | 27,915 | 15,280,529 |
| **Added** | | **16,865,367** | **32,183** | **16,897,550** |

Recovery used `tools/session_logging/recover_usage.py` with the four explicit
thread IDs in the inventory. We matched each completed thread and turn ID to
the design and Codex journals, checked all five counters on the 61 existing
records, and imported only the three missing records with `session_log.py
import-usage`. The shared #175–177 turn retains one owner. Repeated snapshots
and cumulative totals add no usage. Only completed turns are listed.

The repository then had **4,295,098,583 observed tokens across 742 turns**.
This includes the conversation above. It excludes this still-open reconciliation
turn and makes no estimate for journals lacking counters. Separate conversations
outside these four threads are outside the audit. Execution models for the
three additions could not be verified.
