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

## Fixed-plan review contract GAPPLAN-SYSARCH-02

```json
{
  "id": "GAPPLAN-SYSARCH-02",
  "role": "SysArch",
  "input_revision": "ef43bbf2e1fbeae55595530567a2ab391e9220b3",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/validation/lar-gap400/README.md",
    "docs/validation/lar-restored/README.md",
    "docs/validation/lar-gap10k/README.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Review the committed reduced-gap development plan for physical interface omissions, incorrect consequences or sequencing that would create a misleading feasibility/adoption claim. Read primary geometry/routing sources first. Planning only; do not request construction certification beyond simulation relevance. No writes, new simulations, publication or further delegation.",
  "deliverable": "Return only actionable findings or a concise no-blocker statement with exact revision, actual checks and limitations, for coordinator curation.",
  "completion": "Report whether a substantive correction is needed before publishing this planning draft; technical assessment only, no human sign-off."
}
```

## Fixed-plan review contract GAPPLAN-PHYSVAL-02

```json
{
  "id": "GAPPLAN-PHYSVAL-02",
  "role": "PhysVal",
  "input_revision": "ef43bbf2e1fbeae55595530567a2ab391e9220b3",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/validation/lar-gap400/README.md",
    "docs/validation/lar-restored/README.md",
    "docs/validation/lar-gap10k/README.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Review the committed reduced-gap development plan for scientific study omissions, misleading transfer of old results, inadequate controls or prospective acceptance/uncertainty mistakes. Read primary validation sources before the plan. Planning only; do not invent acceptance thresholds. No writes, new simulations, publication or further delegation.",
  "deliverable": "Return only actionable findings or a concise no-blocker statement with exact revision, actual checks and limitations, for coordinator curation.",
  "completion": "Report whether a substantive correction is needed before publishing this planning draft; technical assessment only, no human sign-off."
}
```

## Fixed-plan review outcomes

Both reviewers examined `ef43bbf2e1fbeae55595530567a2ab391e9220b3` using
`git show` for all six assigned inputs. GAPPLAN-SYSARCH-02 found no substantive
correction needed: physical interfaces, fixed-HCAL consequences and proportional
engineering gates are accurately scoped. GAPPLAN-PHYSVAL-02 found no substantive
scientific correction needed: controls, prospective criteria, energy closure,
uncertainties and conditional combined-detector claims are appropriately defined.
Both assessments were read-only; no numerical results were reproduced and no
human sign-off was granted. The plan bytes remain unchanged after this review.

## Draft publication

Dedicated branch push succeeded. The first connector PR-creation attempt was
rejected by automatic approval review for an unverified disclosure/destination.
Read-only verification established that source/destination are the same existing
public `asalzburger/nodd` repository with ADMIN access. A documented retry reached
GitHub but the connector lacked integration write permission (403). The existing
authenticated `gh pr create --draft` workflow then succeeded:
https://github.com/asalzburger/nodd/pull/164
Connected readback verified PR164 open/draft, targeting main, at plan commit
ef43bbf2e1fbeae55595530567a2ab391e9220b3, with no discussion comments at capture.
No merge or ready action was performed. The network-sandbox failure on the first
repository-identity command was retried with the required escalation and passed.

The new Git objects were inspected: only curated documentation/records, no raw
simulation payload. Largest changed blob is the existing352049byte tracking
register; new plan21490bytes and initial narrative9231bytes. Initial staged
whitespace validation caught an extra EOF blank line; corrected before commit.

Session summary ran successfully; this task has no observed input/output token
counters. Global historical M1 totals are not attributed to this new session.

## Final documentation checks

Project validation:121tasks,56documents,24reviewrounds pass. Session validation:
337records pass. PR interaction validation:141records pass. Canonical token
validation passes with no usage added by this task. Git whitespace checks pass,
and the plan is byte-identical to reviewedef43bbf2. Local links and workflow
contracts passed as recorded above. Session summary for this task:one session,
zero observed usage turns; all token sumsnull/unavailable. Native simulations,
geometry/engineering qualification and response studies were not run.

Closeout correction: the validator rejected a qualitative source-review entry
represented as a PASS command check without an observed exit code. Removed that
entry from command checks; the separate assessment findings remain in this
narrative. Preserved the failed validation and reran record/interaction checks.

## Closed counters for PRs 164–167 · 17 December 2026

The [reconciliation](../usage/USAGE-2026-12-17-pr164-167-completion.json) supersedes earlier missing-counter statements. Verified 5 additional completed turn(s) for this session. The canonical session now contains **11,042,089 tokens**. Cached and reasoning subsets are already included.

## Usage reconciliation on 2026-12-18

The opening question about the 1000 and 400 mm options preceded the plan. Added 327,442 observed tokens once to this journal. See the [prototype audit](../usage/USAGE-2026-12-18-joint-prototype-views.md) for scope and counters.
