# SESSION-2026-12-18-tracker-panels — Implement tracker signal patches and outward service routes through the preserved EM gap

## Scope and evidence

Independent proposal on fb6f1be60f59cf6ced66a00810ce5448c43adbfc from a clean worktree. The user approved the preceding study as input. This authorization covers implementation and leaves hardware approval open. Public messages and local checks are partial evidence.

## Selected conversation

User (verbatim)

> I see this is coming together - take  #175  as aproved, and start with a new Tracker PR implementing the patch panels and their routing.
>
> Keep the EM gap to route the services of EM and Tracker out
>
> New Calorimter PR to close the HCAL gap and reduce the HCAL size in z to still keep the required nuclear interaction depth, however, strip off what's possible to keep the design compact

Assistant (paraphrase) Implement the tracker portion separately and preserve the ECAL opening.

## Decisions and outcomes

The passive prototype connects three service handoffs through material-equivalent redistribution to 14 routes per end. Upstream pixel capacity fails. No production selection.

## Commands and validation

See the paired JSON and reproduction guide for commands and limits. A multi-threaded ROOT shutdown failed. Retrying with one worker passed the fixture checks. The seven offline tests pass. The Spack setup changed and default Geant4 dataset paths were missing. Native geometry imports were checked independently. No transport.

## Changes and revision links

See the paired JSON file list and Git history. The enclosing accounting commit cannot cite itself.

## Token accounting

Recovered closed turns with tools/session_logging/recover_usage.py and matched visible messages by exact thread and turn. Imported the reviewed subset using session_log.py import-usage after a dry run. See logs/usage/USAGE-2026-12-18-tracker-panels.json. One PATCH-IMPL turn, 7,330,982 total tokens. Exclude the shared live coordinator until closure and never split a counter. Model and comprehensive prior history unavailable. Assignment records follow.

### PATCH-IMPL assignment

```json
{
  "id": "PATCH-IMPL",
  "role": "TrackTech",
  "input_revision": "fb6f1be60f59cf6ced66a00810ce5448c43adbfc",
  "inputs": [
    "docs/validation/layout-174/README.md",
    "tools/layout_interfaces/screen.py",
    "docs/design/DES-043-short-strip-service-redesign.md",
    "detector/config/tracker.json"
  ],
  "mode": "write",
  "writable_paths": [
    "docs/design/inputs/DES-043-signal-panels.md",
    "tools/tracker_panels/model.py",
    "tools/tracker_panels/export.py",
    "tools/tracker_panels/validate.py",
    "tools/tracker_panels/figures.py",
    "tools/tracker_panels/test_panels.py",
    "tools/tracker_panels/inputs.json",
    "docs/validation/tracker-panels/README.md",
    "docs/validation/tracker-panels/reproduce.md",
    "docs/validation/tracker-panels/results.json",
    "docs/validation/tracker-panels/layout.svg",
    "docs/validation/tracker-panels/layout.png",
    "docs/validation/tracker-panels/material.svg",
    "docs/validation/tracker-panels/material.png",
    "prototypes/tracker_panels/Panels.cpp",
    "prototypes/tracker_panels/CMakeLists.txt"
  ],
  "task": "Implement the user's Tracker PR physics content in this isolated worktree. First write DES-043-signal-panels.md, then implement actual passive panels and routed material along the selected 14 slots through the preserved 400 mm EM gap to R5950 on both ends as a DD4hep prototype (e.g. existing nODD tracker sector factory or standalone plugin). Include finite upstream connections from the distinct tracker handoffs where possible, signal payload accounting versus #175, overlap, endpoints, length and material tests, both SVG and PNG layout, report and reproduction commands. Preserve failing upstream capacity, no production change. Use ignored build/ files as needed, optional listed files. Native environment preflight reports changed setup/lock, geant4-config missing default datasets. Verify DD4hep geometry only via software/env/run.sh. I handle all journals, project records, inventory, git and PR, do not edit those. Complete in reasonable time, send updates if needed. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Implemented code, study and validation in designated files, actual native and offline outcomes with reproduction instructions. No commits.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
