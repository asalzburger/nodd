# Calorimeter: build the combined E/600 and F1 DD4hep prototype with an F0 control

User request, verbatim — “F1 is the way to go, make this decision explicit, do the token accounting of the last PRs (can be in one decision pr with token accounting), then let's move on to the combined DD4hep geometry eith E/600 and F1.”

## Scope and results

The user selected F1 and requested the combined prototype after accounting. [ADR-012](../../docs/decisions/ADR-012-e600-f1-calorimeters.md) and the prior PR totals are in #168. This worktree began at 24a6e0b15c5ae0bc3c536766c73390105e459973, then fast-forwarded to the completed decision branch 99c490dc658743f7db29742d9625bf0a3fa3c468. The [study](../../docs/validation/combined-calo/README.md) and [recipe](../../docs/validation/combined-calo/reproduce.md) give inputs, commands, checks and limitations.

The coordinator assembled two common worlds, preserved distinct aluminium densities and isolated the forward auxiliary definitions. The combined factory avoids the standalone FCAL world override. Native F1/F0 checks covered proper frames, 10,708/10,699 mothers, mass ledgers, all forward placements, five synthetic ID collections and 45,210 rays per case. Inspected both SVG renderings. A 3 mm bare tube clearance and 68/68 aligned seam misses remain. Missing services and detector neighbours limit claims. No transport, acceptance or baseline replacement.

## Review and corrections

SysArch checked the signed envelopes and adverse cases. SoftEng built the forward exporter and factory and verified both standalone assemblies. PhysVal reviewed the preserved forward scans, direct silica counts, inventory difference and reference-length controls at 04862c2dfc729c79fc89b8dbd1de9b233ed8feb5 with working-tree corrections. The coordinator corrected silica indices in the reduced array and included coolant bridges in the forward material group. Independent review identified the need to include barrel period pieces in the new central sampling column. Rerunning both cases changed only that column in 8,448 central records each. All 30,910 forward rows per case remained identical. The historic reference-length residual was below 4 × 10⁻⁹. The independent review did not rerun native jobs.

The ACTS Spack setup and lock fingerprints differed from the local reference. Verified the active imports and native jobs again. Stale Geant4 data paths and ROOT Arb8 reordering warnings are recorded in the recipe. Early standalone overlap teardown failed with multithreading. Single-thread ROOT and explicit cleanup succeeded. The first combined overlap helper used an unavailable matrix method. Computing the determinant directly fixed compilation. The adverse-world regression now checks the reported negative margin, and assembly rejects an insufficient world.

## Token accounting

Matched three closed turns to the app and [counter inventory](../usage/USAGE-2026-12-17-combined-e600-f1.json). A dry run and canonical import added SysArch 4,148,032, SoftEng 7,907,660 and PhysVal 3,837,280 tokens. Input 15,868,205 plus output 24,767 gives **15,892,972**. Cached input 15,569,099 and reasoning output 6,633 are subsets. Earlier study records remain with their original sessions. Local paths in assignment evidence are abbreviated.
## Final material verification

Corrected the inherited solid phase tag for forward water in the combined compact only. Composition, density and dimensions are unchanged. Repeated overlap, readback, audit and scan in sequence in a fresh detector process for each option. Both exited successfully. Their ray tables, material lengths, overlap reports, native audits and synthetic ID readback counts were byte-identical to the preceding run. The new forward component plus swept bridge mass cross-check gave maximum errors per material of 1.86 × 10⁻⁹ g for F0 and 5.82 × 10⁻¹⁰ g for F1. The five combined regressions, 112 existing calorimeter tests and ten inventory tests passed locally.


[Draft PR #169](https://github.com/asalzburger/nodd/pull/169) was published from a separate clean worktree with the authenticated CLI and labelled enhancement, campaign:calorimeters and scope:baseline-design. The captured head precedes the journal commit. The active coordinator counter is unavailable until turn closure.

### COMBINED-FORWARD assignment

```json
{
  "id": "COMBINED-FORWARD",
  "role": "SoftEng",
  "input_revision": "24a6e0b15c5ae0bc3c536766c73390105e459973",
  "inputs": [
    "docs/decisions/ADR-012-e600-f1-calorimeters.md",
    "docs/validation/e600-forward/README.md",
    "docs/validation/service-sector/README.md",
    "tools/forward_calorimeter/e600_native.py",
    "tools/fcal_response/export.py",
    "prototypes/fcal_response/FCAL.cpp"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/combined_calo/forward.py",
    "prototypes/combined_calo/Forward.cpp",
    "prototypes/combined_calo/CMakeLists.txt",
    "docs/validation/combined-calo/forward.md"
  ],
  "task": "Implement DD4hep forward subsystem for combined E/600 F1 and F0. Reuse existing FCAL builder/recorder and passive/sensitive roles, both signs including collar, core, real torus water and walls through R5950 matching e600_native.py. Use private isolated C++ plugin and exporter. Low-bit system:8,side:2,component:1,sector:4,ring:2,population:1,fibre:22 system 15. Supply python3 -B tools/combined_calo/forward.py F1 build/combined/F1/forward (also F0) creates detector.xml with readouts and detectors, materials.xml and cell JSON with global centres/expected packed IDs (specify schema). CMake target nODDCombinedForward, invoke own compiles only in build/forward-test for local verification. Use existing software/env/run.sh, acts-spack workflow, geometry only. Reverification passed, existing dataset warnings. No changes to original FCAL code or outputs. Send schema early and finish in ~7 minutes. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Implement/test the exporter and factory plus brief note on identifier map and coverage. I will integrate, build and audit combined detector.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### COMBINED-INTERFACES assignment

```json
{
  "id": "COMBINED-INTERFACES",
  "role": "SysArch",
  "input_revision": "24a6e0b15c5ae0bc3c536766c73390105e459973",
  "inputs": [
    "docs/decisions/ADR-012-e600-f1-calorimeters.md",
    "docs/validation/e600-forward/README.md",
    "docs/validation/service-sector/README.md",
    "tools/forward_calorimeter/e600_native.py",
    "tools/fcal_response/export.py",
    "prototypes/fcal_response/FCAL.cpp",
    "docs/validation/e600-forward/interfaces.md",
    "docs/validation/service-sector/hcal.md",
    "tools/hcal_response/e600_export.py"
  ],
  "mode": "write",
  "writable_paths": [
    "docs/validation/combined-calo/interfaces.md",
    "tools/combined_calo/interfaces.py"
  ],
  "task": "Produce independent cross-system spatial and service ownership checks for F1/F0 combined DD4hep geometry. Include world bounds, signed envelopes, nominal clearances, adverse tests, omitted/conflicting services. No native needed. Actual ECAL 400 solids unchanged, HCAL E/600 endcap, full FCAL including cooling as PR167. No ECAL external sweeps or HCAL service reservations installed. Use stdlib. Timebox to 4 minutes. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Provide interfaces.py with check() returning compact JSON dict plus short note, validate both cases.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### COMBINED-REVIEW assignment

```json
{
  "id": "COMBINED-REVIEW",
  "role": "PhysVal",
  "input_revision": "04862c2dfc729c79fc89b8dbd1de9b233ed8feb5",
  "inputs": [
    "docs/decisions/ADR-012-e600-f1-calorimeters.md",
    "docs/validation/e600-forward/README.md",
    "docs/validation/service-sector/README.md",
    "tools/forward_calorimeter/e600_native.py",
    "tools/fcal_response/export.py",
    "prototypes/fcal_response/FCAL.cpp",
    "tools/combined_calo/scan.py",
    "tools/combined_calo/reduce.py",
    "tools/combined_calo/audit.py",
    "tools/combined_calo/readback.py",
    "tools/combined_calo/overlaps.py",
    "tools/combined_calo/assemble.py",
    "tools/combined_calo/forward.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently check combined E/600 F1 vs F0 raw ray evidence in build/combined/{F0,F1}/rays.dat against build/e600/{ecal,hcal,core,F1}.dat, signs and counts, constants, seam, silica and readout limitations. Inspect overlap/audit reports as available. No new native runs. Read-only, bounded review. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Report any defects and independent numerical checks. Use plain Python or the local plotting interpreter for NumPy.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
