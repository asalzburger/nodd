# SESSION-2026-12-18-joint-prototype-views — Tracker and calorimeter prototype views

## Scope and evidence

[PR #179](https://github.com/asalzburger/nodd/pull/179) started clean at
`a5244df885ce59811be33c832567c2b0a3d69f49` after #178 merged.
The source receipts come from #176, #177 and #178. No detector files,
simulation settings or approvals changed.

## Selected conversation

User (verbatim, whitespace normalized) — “Habemus tracker + calorimeter prototype!

Collect all the tokens, make a PR to merge those in, update the prototype views where necessary.

After this, we will start joint Geant4 campaigns.”

Assistant (summary) — Reconcile the completed conversation and its three
specialist threads. Show the two HCAL bends and the actual service azimuths,
preserve ADR-014 as the selected control and defer joint transport.

## Decisions and outcomes

The new [layout](../../docs/layouts/LAYOUT-002-tracker-3t-lar.md) combines
tracker sensitive bounds with the calorimeter and service studies. Its
end views separate lanes that coincide in R–Z. The conditional solenoid
and active tracker are context for the passive overlap check.
The pinned ADR-014 figure remains reproducible. See #174 and DES-032,
DES-033, DES-043 and DES-046.

## Commands and validation

- Recovered closed usage with explicit thread IDs after directory-wide
  discovery encountered an empty thread. Compared all five counters by
  thread and turn. Refreshed public discussion and synced the affected
  PRs with `tools/interactions/ledger.py`. Validation requires a full
  commit hash, so the base check used the source SHA above.
- Ran the drawing generator and its `--check` replay. Converted to PNG
  and PDF with librsvg. Inspected both pages via Poppler, moved the F1
  label off the route and checked both views again.
- 135 Python tests and both Node dashboard suites passed. The paired
  record lists the suites. Software inventory, project, session, ledger
  and dashboard checks form the publication checks. No native geometry
  or simulation was run in this refresh.

## Changes and revision links

The paired JSON inventories the commits and changed files. Git history
identifies the final bookkeeping commit. Project tracking includes #178's
merge and TASK-JOINT-PROTOTYPE-VIEWS.

## Token accounting

The [audit](../usage/USAGE-2026-12-18-joint-prototype-views.md) covers
64 completed turns and 340,663,027 observed tokens. Dry-run and real
`session_log.py import-usage` calls added three previously missing turns
to their original owners. This journal has no separate charge while its
coordinator turn remains active. The repository summary covers 742 turns,
4,278,212,419 input and 16,886,164 output tokens. At collection, 112 of
360 journals lacked usage, including this one. Missing usage is unknown.

## Follow-up

Review the drawings and accounts. Prepare the combined sensitive world,
readouts and service material treatment before joint Geant4 campaigns.

## Follow-up accounting on 2026-12-21

The [closed coordinator turn](../usage/USAGE-2026-12-21-prototype-closeout.json)
adds 9,221,702 input and 23,045 output tokens, or 9,244,747 in total.
The original 64-turn reconciliation remains unchanged. This journal
owns the additional turn once.
