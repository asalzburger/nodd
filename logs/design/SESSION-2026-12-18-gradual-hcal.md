# Calorimeter: Grade HCAL Barrel lengths around both service bends

User request, verbatim — “One more refinement - a bit nitpicking:
Can we make the two steps of the HCAL barrel also gradual by slowly increasing the longitudinal length, still to such that the cable bends will fit.”

## Scope and result

Started from a clean worktree on main at 4d294582ab1ce5b2bfa0cbe93523a825a985a2a7.
GitHub showed #171 merged before #172 entered its closed parent branch.
Merged be1176082ea53eeb32df9446379dae0546902f8f into the task branch,
producing 8b217d9b79cbbb8256718abc890a1a1fd3805ac6. Verified that this
tree matched #172. The [design inputs](../../docs/design/inputs/DES-046-gradual-barrel.md)
preceded implementation. [Study](../../docs/validation/hcal-gradual/README.md) ·
[Reproduction](../../docs/validation/hcal-gradual/reproduce.md).

The recommended local grades follow both bends, retain all installed
cassettes, add 38,784 channels and 31.12 t, and leave a 2200 mm change
where the service bus runs axially. Limiting every rise to 260 mm clears
the same route but removes 270,528 channels net and loses a median
28.76 mm active path at |η| = 1.24. Keep both as comparisons.
ADR-013 remains selected. No production decision or technical approval.

## Execution and assessment

The ACTS Spack preflight flagged setup and lockfile changes. Reverified
DD4hep 1.38, DDG4 and ROOT 6.40.04. Geant4 11.4.3 has twelve stale
default dataset paths. The geometry and path checks read none of them.
Reused the ADR-013 artifacts, verified hashes, and built native variants
with unchanged factories. The inherited Arb8 vertex reordering persisted.
Separated the forward and HCAL Python model imports for the figure generator.
Checked the SVG renders and PNG exports, physical inventories, readout,
all retained addresses and the two material scans. Exact seam discrepancies
remain. No shower performance claim.

SysArch independently checked both offset arcs and the complete exit sweep.
The initial common-phase estimate was corrected to actual per-layer
stagger. Long layers 5 and 6 can take 45 rows and layer 7 can take 43.
PhysVal separately matched scan hashes, all medians, extrema and counts,
both manifests, unchanged systems and 648 nearby controls per geometry.
Roles were explicitly assigned, without claims of native profile loading.
Review collector connections, support, thermal expansion and seams before
adoption. The limiting inner margin is only 0.59 mm above the trial allowance.

## Token accounting

[Closed specialist turns](../usage/USAGE-2026-12-18-gradual-hcal.json)
contribute 1,950,699 input tokens (1,857,342 cached) and 14,311 output
tokens (6,965 reasoning), totalling 1,965,010. At initial publication the coordinator turn was still active.
The [closed coordinator turn](../usage/USAGE-2026-12-18-gradual-hcal-close.json)
adds 15,599,708 input and 27,497 output tokens, giving 17,592,215
across all three turns for this comparison. [The previous shared coordination turn](../usage/USAGE-2026-12-18-hcal-baseline-close.json)
closed with 10,323,532 input and 20,713 output tokens. Its 10,344,245
tokens are counted once in the #172 baseline journal and referenced from
#171. The two approvals are public PR reviews. Neither grants engineering
approval. Refreshed snapshots, matched visible messages and synchronized
the three ledgers.

[Draft PR #173](https://github.com/asalzburger/nodd/pull/173) was published from a separate clean worktree with the authenticated CLI and labelled enhancement, campaign:calorimeters and scope:baseline-design. The captured head precedes the journal commit. The follow-up selection is accounted for separately.

### GRADE-BENDS assignment

```json
{
  "id": "GRADE-BENDS",
  "role": "SysArch",
  "input_revision": "8b217d9b79cbbb8256718abc890a1a1fd3805ac6",
  "inputs": [
    "tools/hcal_response/sector_model.py",
    "tools/hcal_interface/faces.py",
    "tools/stepped_hcal/step.py",
    "docs/decisions/ADR-013-combined-calorimeter-baseline.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently verify inner S-bend and outer turn clearance limits for monotonically lengthened layer apothems, fixed R400 and 120 collector, OD100 plus 20, full 5790–5870 sweep. Inner layer fronts [2662,2690..3077 pitch43], H=[3140,3180,3230,3260,3280,3300,3330,3360,3400,3460,3540]. Outer R3130+43k H=[5740,5790,5840,5890,5940,5960,5970,5980,6000] then 6000. Alternative full grade across bus by cutting back layers 0..10 to [3800,4060,4320,4580,4840,5100,5360,5620,5880,5960,5980]. No online or native work. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Key margins and any geometry or service caveats. Short read-only report.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### GRADE-REVIEW assignment

```json
{
  "id": "GRADE-REVIEW",
  "role": "PhysVal",
  "input_revision": "c711516d5a5fe456bf4cc4f331c7726ffc8b1cde",
  "inputs": [
    "tools/hcal_gradual/compare.py",
    "tools/hcal_gradual/check.py",
    "docs/design/inputs/DES-046-gradual-barrel.md",
    "docs/validation/hcal-gradual/results.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Review the DD4hep sampling evidence and limitations for two gradual HCAL options, including the cost of eliminating the residual abrupt step, and navigation controls. Local read-only check at exact commit using available build/gradual-study/{retain,gradual}/F1 and build/paired/F1. No new native execution, delegation or web. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Concise numerical checks, risks and any corrections, then finish.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
