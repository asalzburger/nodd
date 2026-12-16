# SESSION-2026-12-16-ecal-reduced-gap-plan — Reduced LAr gap development plan

## Scope and evidence

Documentation-only planning requested on 2026-12-16. Starting source is
`d2b7e382c993804b0654f6ec88e16449ae6455da`, freshly fetched main, on dedicated
branch `codex/ecal-reduced-gap-plan-20261216`. The worktree was initially clean.
Current default selection and design/validation records were also read with the
connected GitHub tools. No geometry, material, simulation, exporter or baseline
selection is changed. Native runtime was not activated.

Applied the repository's nodd-coordinate, nodd-design-evidence and
nodd-review-validation skills. Explicit generic-agent role assignment was used;
native profile loading is not claimed. Coordinator owns all tracked writes.

## Selected conversation

User, exact request: “Let's develop a step-by-step plan to establish a reduced gap:
- what's needed
- what studies we are missing
- which decisions ought to be taken
- what consequences this will have
We can start from the 400 mm design record and move forward.”

Assistant, paraphrased outcome: prepare a staged plan from the restored 400 mm
prototype, with source-pinned interface and physics contributions, prospective
decisions, material/response controls and a bounded first follow-up package.

## Decisions and outcomes

- The warm gap is a candidate dimension, distinct from active/projective depth.
  Preserve the restored 1000 mm control and default while developing the proposal.
- Sequence requirements → routing and forward-interface options → connected
  representative assembly → native/material validation → matched response →
  human baseline selection. Optional HCAL compaction is separate.
- The missing route must cross real board/support and pressure/vacuum interfaces.
  Empty service lanes and ECAL-only overlaps do not establish connectivity.
- Separate A=restored1000, B=restored400/current material, C=restored400/connected
  material. Add a credible routed1000 comparison where needed for physical-design
  adoption. Freeze acceptance criteria before confirmatory results.
- The older800→40010k sample is not evidence of restored1000→400 performance.
  The latest FCAL50 evidence is standalone and omits the collar and neighbors.
- With fixed HCAL the rear interval becomes1100mm but the exit window remains
  500mm; the490mm bend screen has10mm nominal slack. Gap reduction alone does
  not shorten the HCAL envelope. The1040mm compaction saving remains a proposal.
- First follow-up: requirements/comparison identities, dense material/depth map,
  worst-sector connected route and collar/beam-pipe alternatives. Future study
  execution and implementation require their own bounded tasks.

## Specialist contributions

`/root/gap_sysarch`, GAPPLAN-SYSARCH-01, explicit SysArch role, examined
`d2b7e382c993804b0654f6ec88e16449ae6455da`. Read-only source assessment:
prioritize connected service paths, restored board/H-ring fit, both vessel
boundaries, rear access and forward interface; retain fixed HCAL first and
separate any compaction. Confirmed recorded400/700mm distinction,1100/500mm
rear/exit distinction, collar conflict and standalone FCAL scope. No files
changed, native checks or new engineering calculations. Findings are a technical
contribution, not engineering sign-off or reproduction of retained runtime data.

`/root/gap_physval`, GAPPLAN-PHYSVAL-01, explicit PhysVal role, examined the same
source. Read-only source assessment: locate the restored transition/shoulder,
separate translation from service-material cost, use targeted fixed-energy
photons/electrons and relevant combined hadron studies, predeclare margins and
precision, retain zeros/tails and whole-primary covariance. Added binomial
bounds for unseen rare tails, numerical sensitivity and separate accepted-step/
native-cell/saved-hit closure, with current audit of the historical midpoint
assignment issue. No files changed, tests rerun or simulations executed.

## Commands and validation

- Fetch current main and create a dedicated worktree; both succeeded.
- Read source-pinned designs, historical/current validation, relevant ADR003/010,
  current selector and the optional HCAL compaction screen. Source-reading
  command batches included two missing historical/schema paths; corrected to
  existing source documents/schema. No source was invented.
- Prepare two explicit read-only role prompts with workflow.py; passed.
- First project-record validation rejected a new task/stream role mismatch;
  corrected the task to the calorimeter workstream's technician role.
- Local document links:14 resolve. Eight role/three skill validation passed.
- Session-log validation passed337records before closeout.
- Final record/interaction checks and publication receipt are recorded below
  after execution. No detector or response tests are claimed for this plan.

## Changes and revision links

Added `docs/design/inputs/DES-032-reduced-gap-development-plan.md`, linked it from
the original400mm record, and added a bounded completed planning task to
`project/tracking.json`. Completed planning does not complete the future service,
interface or response programme. The paired session records and own PR interaction
record retain the review/publication evidence. No new scientific literature or
normative parameter is introduced; existing repository records are explicitly
identified as recorded model evidence or proposed choices.

## Token accounting

No exact client-reported per-turn input/output counters or stable client
thread/turn identifiers were exposed for this task or its specialists. `usage`
is empty; observed task token totals are unknown, not zero. No estimates, private
client archive reads or copied historical accounts are included. Session summary
coverage is recorded at closeout.

## Follow-up

Human review should select the intended use case, acceptance requirements, service
concept and forward-interface scope before authorizing the first prototype/study
package. Later maintained simulation selection is distinct from engineering
certification. No human approval or design lifecycle advancement is recorded.

## Specialist contracts recorded before dispatch

Explicit role assignment through the generic collaboration tool; native profile loading is not claimed. Coordinator owns all tracked writes.

```json
{
  "id": "GAPPLAN-SYSARCH-01",
  "role": "SysArch",
  "input_revision": "d2b7e382c993804b0654f6ec88e16449ae6455da",
  "inputs": [
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/validation/lar-gap400/README.md",
    "docs/layouts/LAYOUT-002-tracker-3t-lar.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md",
    "docs/design/DES-039-common-forward-calorimeter.md",
    "docs/validation/fcal50/README.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Assess a staged plan to establish a physically credible reduced LAr ECAL barrel-endcap gap from the restored 400 mm prototype. Identify missing connected service routing, boards/H-rings, warm/cold penetrations, supports/tolerances/access, forward collar/beam-pipe and ECAL-HCAL interfaces. Account for newer standalone FCAL evidence without treating it as integrated. Distinguish fixed-HCAL gap reduction from optional HCAL compaction. Recommend dependency order, alternatives, explicit human decisions and consequences. Planning only; no native runtime, implementation or further delegation.",
  "deliverable": "Return a cited, prioritized interface contribution and decision gates to coordinator for the design plan and paired session record.",
  "completion": "Name examined revision, exact source locators, existing evidence versus missing studies, interfaces/owners, consequences, actual checks and limitations."
}
```

```json
{
  "id": "GAPPLAN-PHYSVAL-01",
  "role": "PhysVal",
  "input_revision": "d2b7e382c993804b0654f6ec88e16449ae6455da",
  "inputs": [
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/validation/lar-gap400/README.md",
    "docs/layouts/LAYOUT-002-tracker-3t-lar.md",
    "docs/validation/lar-gap10k/README.md",
    "docs/validation/lar-restored/README.md",
    "docs/validation/fcal50/README.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently define missing physics studies and decision gates for establishing a reduced gap from the restored 400 mm prototype. Distinguish older 800-to-400 mm 10k study from restored 1000-to-400 geometry and 24-event smoke. Recommend staged geometry/material acceptance and matched restored response controls, local transition eta/phi and energy scans, photons/electrons/pions, systematics, calibration identity, statistics/acceptance criteria that must be fixed prospectively. Keep resource effort proportional to simulation relevance; no invented numerical performance acceptance, new simulation, file edits or further delegation.",
  "deliverable": "Return a cited requirements-to-observables and study-sequencing contribution to coordinator for plan and paired session record.",
  "completion": "Name examined revision, evidence already present versus missing, recommended benchmarks/controls/criteria decisions, actual checks and limitations."
}
```
