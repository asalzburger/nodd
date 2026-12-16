# Coupled ECAL and HCAL layout and material screen

## Scope and selected conversation

User request, quoted from the active task: “Let's start with steps 1–3 for the coupled ECAL/HCAL system. Please produce the R–Z layouts and material/depth maps for all five configurations so we can compare them.”

The earlier user direction to optimise ECAL and HCAL together is the basis of the five-row plan. The coordinator started from clean planning head 7221ea21b2c928ea45f8720045b4397e2154e8f4 in a dedicated worktree. The assistant produced the [comparison](../../docs/validation/coupled-calorimeters/README.md), eight figures and a reproducible local geometry study. The original reference and production selection remain unchanged.

## Decisions and outcomes

The paired paths are sums of separate native components with disjoint envelopes. The common directions, straight paths, stress scales and diagnostic flags are study choices. The ECAL overlap gain comes with earlier loss of forward path. HCAL compaction costs transition depth. Retain C/D as the controlled engineering comparison, E as the compact trial and A/B as controls. No human acceptance was recorded.

The explicit role mandates below came from the repository workflow. Native role loading was not independently verified. Each writer owned disjoint files. MAPS-SYSARCH checked station loads, elbow, collar and handoff arithmetic and supplied interfaces.md. MAPS-CALOTECH checked the planned envelopes and row packing against the current model and supplied coupled_rz.py and the two dimensioned figures. MAPS-PHYSVAL supplied protocol.md, including independent finite steel intersections and pilot criteria. These three assignments used the starting revision. The coordinator cross-checked them against the generated inventories, projections and scans and edited the evidence notes.

MAPS-RESULTS-REVIEW assessed b24966f25e3760cdd85255949da731a5c1e5c557 read-only after the numerical results were committed. PhysVal independently reproduced the five nominal and fifteen stress summaries, 175 profile medians, three steel references, 21 raw scan checksums and four script fingerprints. No material correction was identified. This specialist contributed the earlier protocol and reviewed the subsequent maps without rerunning native generation. The coordinator inspected all figures separately.

## Commands and validation

The [reproduction recipe](../../docs/validation/coupled-calorimeters/reproduce.md) records exact build, export, scan, comparison and plot commands. Environment preflight flagged setup and lockfile changes. Direct DD4hep, PyROOT, factory and material checks succeeded. Shell process-inspection restrictions, Geant4 dataset warnings and native HCAL vertex reordering are documented. Transport was outside scope. Early attempts to read live files during generation encountered incomplete rows. Final processing used completed scans, with all axes and values checked. The first plots exposed crowded forward labels. Adjusted margins and added separate structural and local-service paths, then repeated the native scans.

Replayed 405 ECAL and 88 HCAL controls, checked 12 independent plate paths and reviewed all eight plots. Regeneration of figures and JSON gave a clean diff. All three committed-evidence tests passed. Verified 77 local link targets across the report, plan and supporting notes. Inspected staged changes and new objects. The largest new blob is the 1,013,191-byte sensitive-depth figure. Full compacts and ray payloads remain ignored. The paired JSON lists additional checks.

## Changes and revision links

The paired record lists changed files. Scientific commit b24966f25e3760cdd85255949da731a5c1e5c557 was pushed to the task branch. Automatic approval review rejected creation of a new GitHub draft PR because external publication lacked explicit user authorization. No second publication attempt was made. The planning PR is unchanged. A new PR interaction record awaits a PR number.

## Token accounting

The available session summary covered 678 observed turns with 3,938,410,742 input and 16,024,814 output tokens across the repository. Of 339 sessions, 113 had no recorded usage. No exact counters were available for the active task or specialist work. Their usage remains unknown.

## Follow-up

Obtain explicit publication approval before further remote changes. Engineering tolerances, connected routes, receiver capacity, collar and beam-pipe integration, acceptance limits and response studies remain open.

## Specialist assignments

### SysArch assignment

```json
{
  "id": "MAPS-SYSARCH",
  "role": "SysArch",
  "input_revision": "7221ea21b2c928ea45f8720045b4397e2154e8f4",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md",
    "docs/design/inputs/DES-039-fcal-layout-interfaces.md",
    "tools/hcal_response/model.py"
  ],
  "mode": "write",
  "writable_paths": [
    "docs/validation/coupled-calorimeters/interfaces.md"
  ],
  "task": "Develop the step 3 dimensioned sector, service and forward interface options for all five A\u2013E pairs, including ordinary vs utility loads, mechanical handoffs, tolerances, collar and beam pipe conflicts, explicit options and open items. Include dimensioned tables or text diagrams. Distinguish credible reservations and engineering gaps. Use A\u2013E in plan order. No commits, publication, other edits or delegation.",
  "deliverable": "One concise, self-contained technical note in the assigned path with relative evidence links. Return findings and checks for curation.",
  "completion": "Verify numbers and local links. Report limitations and exact input revision. No design sign-off."
}
```

### PhysVal assignment

```json
{
  "id": "MAPS-PHYSVAL",
  "role": "PhysVal",
  "input_revision": "7221ea21b2c928ea45f8720045b4397e2154e8f4",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md",
    "docs/design/inputs/DES-039-fcal-layout-interfaces.md",
    "tools/hcal_response/model.py"
  ],
  "mode": "write",
  "writable_paths": [
    "docs/validation/coupled-calorimeters/protocol.md"
  ],
  "task": "Develop step 1 comparison criteria and pilot protocol for all five pairs, with proposed decision rules and missing limits, matched runs, adverse offsets, joint signals, uncertainty and realistic coverage. Explicitly distinguish proposals from approval. Independently identify reference rays and checks for the material maps. Send those checks promptly to coordinator. Use A\u2013E in plan order. No commits, publication, other edits or delegation.",
  "deliverable": "One concise, self-contained technical note in the assigned path with relative evidence links. Return findings and checks for curation.",
  "completion": "Verify numbers and local links. Report limitations and exact input revision. No design sign-off."
}
```

### CaloTech assignment

```json
{
  "id": "MAPS-CALOTECH",
  "role": "CaloTech",
  "input_revision": "7221ea21b2c928ea45f8720045b4397e2154e8f4",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md",
    "docs/design/inputs/DES-039-fcal-layout-interfaces.md",
    "tools/hcal_response/model.py"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/hcal_response/coupled_rz.py",
    "docs/validation/coupled-calorimeters/figures/layouts.png",
    "docs/validation/coupled-calorimeters/figures/interfaces.png"
  ],
  "task": "Draw polished, legible scientific R\u2013Z layouts for A to E in plan order, common scale, layer and envelope distinctions, overlaid comparison, service/access space, optional forward and elbow detail in second image. Work from existing dimensions with consistent detector colours. No other edits, delegation, publication or commits.",
  "deliverable": "Deterministic Matplotlib script and two readable PNG figures. Use MPLBACKEND=Agg MPLCONFIGDIR=/private/tmp/rz-mpl $PLOT_PYTHON tools/hcal_response/coupled_rz.py . Keep each figure under 1 MB. Check images visually.",
  "completion": "Verify coordinates against plan and model, send short summary of limitations and results."
}
```

### PhysVal material review

```json
{
  "id": "MAPS-RESULTS-REVIEW",
  "role": "PhysVal",
  "input_revision": "b24966f25e3760cdd85255949da731a5c1e5c557",
  "inputs": [
    "docs/validation/coupled-calorimeters/README.md",
    "docs/validation/coupled-calorimeters/results.json",
    "docs/validation/coupled-calorimeters/reproduce.md",
    "tools/hcal_response/coupled_scan.py",
    "tools/hcal_response/coupled_maps.py",
    "tools/hcal_response/coupled_geometry.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Assess scientific validity of the new native material maps, reported numbers and claims. Check fresh evidence and highlight only substantive corrections. No edits, publication, further delegation or new native campaigns.",
  "deliverable": "Concise review of the maps and their interpretation with checks and limits.",
  "completion": "Report findings against this exact commit. Technical assessment only."
}
```

## Accounting correction · 2026-12-16

After the study closed, the user explicitly requested publication, token accounting and labelling. [Draft PR #165](https://github.com/asalzburger/nodd/pull/165) is stacked on the planning branch. The earlier publication block is resolved. The [publication journal](../codex/SESSION-2026-12-16-coupled-maps-publication.md) records the follow-up.

The [selected inventory](../usage/USAGE-2026-12-16-pr165-coupled-study.json) replaces the earlier unknown measurement for this study. Its five verified closed turns comprise 21,504,766 input and 69,252 output tokens, for **21,574,018 total**. Cached input (21,138,254) and reasoning output (13,130) are subsets. Planning and the active publication request are excluded.

| Completed work | Observed tokens |
| --- | ---: |
| Coordinator, native scans and comparison | 9,208,141 |
| SysArch, interfaces | 4,289,756 |
| PhysVal, acceptance criteria and pilot | 3,118,155 |
| CaloTech, R–Z figures | 2,660,836 |
| PhysVal, independent results review | 2,297,130 |
