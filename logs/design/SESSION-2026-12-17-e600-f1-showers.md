# Calorimeter: compare combined E/600 Geant4 showers with and without the F1 collar

User request, verbatim — “Ok, run the combined Geant4 shower validation on the not-yet approved prototype”

## Scope and results

Started in a clean worktree from #169 at `0180539e50833dfb1f644d6ad40aa5bd696e13ed`. The request explicitly covers the unsigned E/600 F1 prototype. F0 removes the collar and its dedicated coolant. Neither case changes the maintained detector. The [study](../../docs/validation/combined-showers/README.md), [protocol](../../docs/validation/combined-showers/protocol.md) and [recipe](../../docs/validation/combined-showers/reproduce.md) give the physical scope, records, figures, commands and open questions. No approval or performance qualification was requested or recorded.

The coordinator verified the actual ACTS Spack runtime after setup and lock fingerprints changed. Geant4 reported missing data at its default path. We used existing matching 11.4.3 datasets through process-local variables for all twelve packages. No downloads, new dependencies or shared installation changes. The original geometry build and compact receipts were reused. The known HCAL Arb8 vertex reordering messages persist.

The [pilot launcher](../../software/analysis/combined_calo/transport.py) at e662a7a0 ran 5,184 showers before any geometry or scoring changes. The protocol was recorded during the run before comparing signals. Serial, step and cut controls added 432 showers. The five collections contain 4,318,914 saved hits across the two pilot arms. F1 increases off-seam silica deposit and reduces HCAL scintillator deposit at 3.4. The exact seam shows negligible change in silica. Sampling shifts at 3.2 and 4.0 preclude a uniform response claim. World escape, limited statistics, idealised active media and unresolved interfaces limit interpretation.

## Review and corrections

SysArch checked the E/600 and world definitions. SoftEng contributed the five-collection reader and synthetic tests. Both assignments began at the #169 head. PhysVal independently reproduced the original eight jobs' event, seed, error, sign and paired statistics and control checks at e18e00e4. That offline review covered neither additional native readback nor the later diagnostic and mirrored probes. The coordinator performed the native runs and readback.

The initial independent replay at 4ba74477 registered two stepping actions because successive DDSim step assignments append. This doubled observer counters in all events. Every saved cell fingerprint still matched. We excluded that replay from all results, registered exactly one step action and repeated both arms at ff2b39e6. The diagnostic matches placed names using compact daughter indices because the error log appends a copy suffix to each logical name. Native layer sums differed at floating-point roundoff in the initial check. The final comparator keeps exact saved-hit fingerprints and allows 10⁻¹² GeV variation in the maximum native layer rounding residual. A preliminary comparison attempted before the corrected run was available produced no result. The final replay reproduced every pilot fingerprint and all native step counts. Four rejected midpoints explain the losses to a maximum residual of 5.24 × 10⁻¹³ GeV. No scoring correction was applied.

The F1 sign split prompted a fresh 240-electron local-azimuth control at 48c021ac. The matched local angles at 3.4 gave compatible end means. This exploratory check stays separate from the original comparison. The 13 offline shower tests and five base geometry regressions passed. The first PR snapshot lacked the new task and interaction ledger, which failed the tracking and accounting gates. The bookkeeping commit supplies both and refreshes the software inventory.

## Token accounting

The [counter inventory](../usage/USAGE-2026-12-17-e600-f1-showers.json) and app observations match three closed specialist turns. A dry run and canonical import added SysArch 2,843,428, SoftEng 1,602,639 and PhysVal 4,236,913 tokens. Observed input 8,660,625 plus output 22,355 gives **8,682,980**. Cached input and reasoning output are subsets. No counters from earlier assignments were reused. The coordinator's active turn and exact model names are unavailable. The PR interaction record includes visible specialist summaries with local paths omitted.

[Draft PR #170](https://github.com/asalzburger/nodd/pull/170) was published from a separate clean worktree with the authenticated CLI and labelled enhancement, campaign:calorimeters and scope:baseline-design. The captured head precedes the journal commit. The active coordinator counter is unavailable until turn closure.

### SHOWER-READBACK assignment

```json
{
  "id": "SHOWER-READBACK",
  "role": "SoftEng",
  "input_revision": "0180539e50833dfb1f644d6ad40aa5bd696e13ed",
  "inputs": [
    "docs/decisions/ADR-012-e600-f1-calorimeters.md",
    "docs/validation/combined-calo/README.md",
    "docs/validation/coupled-calorimeters/protocol.md",
    "docs/validation/combined-calo/results.json",
    "software/analysis/hcal_response/transport.py"
  ],
  "mode": "write",
  "writable_paths": [
    "software/analysis/combined_calo/readback.py",
    "software/analysis/combined_calo/test_readback.py"
  ],
  "task": "Implement Python saved-hit readback for this combined DDG4 Geant4 simulation. Follow software/analysis/hcal_response/transport.py with ROOT/podio or uproot as appropriate. Use all 5 collections system IDs 10,11,13,14,15. Verify primary IDs, momentum and direction against sample and five saved summed energies/counts vs native. Retain zero events. Check decoded cell IDs, finite positions, HCAL longitudinal and LAr layers and separate core/collar silica. Run dry tests. No native transport or environment changes. I will send summary schema shortly. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Executable python readback.py RUN_FOLDER SAMPLE_FOLDER F1 (or F0), write RUN_FOLDER/readback.jsonl sorted by event, one compact row with event, saved_GeV[5] and channels, diagnostics; native files RUN_FOLDER/audit/events-*.jsonl; events.root, sample/primaries.json (list of event,pdg,eta,phi_deg,energy_GeV,momentum_GeV scalar,px,py,pz in GeV).",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### SHOWER-INTERFACES assignment

```json
{
  "id": "SHOWER-INTERFACES",
  "role": "SysArch",
  "input_revision": "0180539e50833dfb1f644d6ad40aa5bd696e13ed",
  "inputs": [
    "docs/decisions/ADR-012-e600-f1-calorimeters.md",
    "docs/validation/combined-calo/README.md",
    "docs/validation/coupled-calorimeters/protocol.md",
    "docs/validation/combined-calo/results.json",
    "software/analysis/hcal_response/transport.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Read only assess interface and explicitly missing hardware implications for the actual F1/F0 B=0 shower pilot, leakage measure, geometry / readout pitfalls. Inspect earlier studies and recommend specific cross-checks. No native runtime. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Brief assessment to coordinator, no files.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### SHOWER-REVIEW assignment

```json
{
  "id": "SHOWER-REVIEW",
  "role": "PhysVal",
  "input_revision": "e18e00e41274119cabaa2a030991eceac17a418a",
  "inputs": [
    "docs/decisions/ADR-012-e600-f1-calorimeters.md",
    "docs/validation/combined-calo/README.md",
    "docs/validation/coupled-calorimeters/protocol.md",
    "docs/validation/combined-calo/results.json",
    "software/analysis/hcal_response/transport.py",
    "docs/validation/combined-showers/README.md",
    "docs/validation/combined-showers/protocol.md",
    "docs/validation/combined-showers/results.json",
    "docs/validation/combined-showers/bins.json",
    "docs/validation/combined-showers/reproduce.md",
    "software/analysis/combined_calo/Audit.cpp",
    "software/analysis/combined_calo/transport.py",
    "software/analysis/combined_calo/readback.py",
    "software/analysis/combined_calo/reduce.py",
    "software/analysis/combined_calo/midpoints.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently review actual raw build/showers pilot/serial/step/cut event summaries and scientific interpretation against the new report and protocol. The additional diagnostic replay is ongoing and outside this review. Use only read-only offline checks, no native runs or writes. Check pairing, statistical conclusions, attribution, weaknesses and important omissions. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Brief report with independently checked numbers, interpretation and any blocking concerns.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
