# Connected ECAL and HCAL service sectors

## Scope and selected conversation

User, verbatim — “Let's start with PR 1, the connected ECAL/HCAL service-sector prototype for C, D and E. Please include the 500, 550 and 600 mm exit options, figures in SVG and PNG, token counting and labelling.”

The assistant started from clean main c938c9a2625ad4adee386809ff17a74e418e9537 after #164 and #165. The separate worktree preserved unrelated changes. [Draft PR #166](https://github.com/asalzburger/nodd/pull/166) contains the [study](../../docs/validation/service-sector/README.md). The GitHub connector returned 403 on creation. The authenticated CLI published the draft and applied enhancement, campaign:calorimeters and scope:baseline-design.

## Decisions and outcomes

The coordinator proposed a common 400 mm turn, separate utility sectors, a 120 mm collector zone and an additional 50 mm axial stress case. Keep the 500 mm failures. At 550 mm all nominal turn intervals are nonempty, but D/E fall short under stress. At 600 mm the stressed intervals remain positive. The uniform cold-side tolerance has no feasible setback. No engineering approval or layout change.

The role assignments below were prepared with the project workflow. Native profile loading and model identity were unverified. CaloTech quantified wall and board interventions. SysArch constructed the HCAL endpoint graph and revised 22 direct feeds per end after the coordinator identified trunk contacts. PhysVal independently reproduced exit arithmetic, route lengths, masses and probe counts at e99ecdbd. That snapshot lacked the overlap scan. The coordinator subsequently added the native overlap check, corrected direct-feed lengths and repeated the checks. The later edits are outside the pinned independent review.

## Commands and validation

The changed node setup and lock triggered a runtime recheck. ROOT 6.40.04 and DD4hep imported. The sandbox limited shell discovery and the Geant4 dataset location was missing. No transport was required. The first PyROOT run lost registered geometry objects and crashed. Explicit ROOT ownership resolved this. The rerun reported zero flagged overlaps at 0.01 mm within the isolated fixture and 13,500 successful probes. Six standard-library regressions passed. Five SVG figures were rendered and inspected alongside the PNG exports. See the study for commands, evidence boundaries and follow-up.

## Token accounting

The [usage inventory](../usage/USAGE-2026-12-17-connected-service-sector.json) retains three completed specialist turns. The recovery tool read usage metadata for these threads and the app confirmed turn identity, role and completion. The session_log.py import-usage dry run and import added three disjoint records. Input 13,108,921 plus output 39,339 gives **13,148,260 observed tokens**. Cached input 12,355,088 and reasoning output 17,357 are subsets. The active coordinator turn is excluded until a final counter exists. No estimate or earlier study usage is included.

| Assignment | Tokens |
| --- | ---: |
| SECTOR-HCAL | 6,759,794 |
| SECTOR-PORTS | 3,784,530 |
| SECTOR-REVIEW | 2,603,936 |

## Revision links and follow-up

The paired JSON lists scientific commits and changed files. The PR evidence snapshot precedes its accounting commit. Resolve support, pressure, termination and electrical questions with subsystem owners. Future work includes independent forward-interface checks before any physics pilot.

### SECTOR-HCAL assignment

```json
{
  "id": "SECTOR-HCAL",
  "role": "SysArch",
  "input_revision": "c938c9a2625ad4adee386809ff17a74e418e9537",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/validation/coupled-calorimeters/interfaces.md",
    "tools/hcal_response/config.json",
    "tools/lar_calorimeter/gap400-prototype.json",
    "tools/hcal_response/model.py",
    "tools/hcal_response/edge_units.py",
    "docs/design/DES-036-hcal-common-readout-module.md",
    "docs/design/DES-046-hcal-sector-edge-coverage.md"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/hcal_response/sector_hcal.py",
    "docs/validation/service-sector/hcal.md"
  ],
  "task": "Develop the HCAL side of the isolated service-sector PROTOTYPE: connect real last-row common and edge cassette cooling takeoffs through the flange to a representative collector and radial receiving trunk and allocate support, connector and access volumes. Use all 60 layers to quantify spacing, ports, inventory, heat/flow incl stress and constraints, both ends C/D H6000 and E H5740. Provide physical geometry and dimensions in local tangential x, radial apothem r, outward u=abs(z) coords via pure Python sector_hcal.build(half) -> JSON-serialisable dict, include 'depth_mm' for maximum occupied u-H in front of flange (target 120 mm as proposed fixture, document rationale), and representative geometry, clearances, capacity, consequences and limitations. No inventing installed materials or unsupported fit; keep design choices explicit. I handle ECAL sweep clearance conservatively against the entire HCAL radial face r>=3130 up to H+depth, adverse depths and drawings. Write design note before code. Do not change existing config. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "One importable stdlib module and concise evidence note with handoff dimensions and checks. Send interface/schema early.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### SECTOR-PORTS assignment

```json
{
  "id": "SECTOR-PORTS",
  "role": "CaloTech",
  "input_revision": "c938c9a2625ad4adee386809ff17a74e418e9537",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/validation/coupled-calorimeters/interfaces.md",
    "tools/hcal_response/config.json",
    "tools/lar_calorimeter/gap400-prototype.json",
    "tools/lar_calorimeter/barrel_services.py",
    "tools/lar_calorimeter/endcap_services.py",
    "tools/lar_calorimeter/services.json"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/hcal_response/sector_ports.py",
    "docs/validation/service-sector/ports.md"
  ],
  "task": "Develop the ECAL cold-side interfaces of the isolated service-sector PROTOTYPE. My barrel S-bend starts at (u=abs(z)=3100,R=2547) reaches R3039.5 via two 400 mm radii. Endcap radial feed turns through 90deg starting at R2639.5,u=warm rear minus 275, radius 400 then axial to bus. Each circuit sweeps its own constant azimuth. Write stdlib sector_ports.build(routes) taking a list of dicts with keys 'source' ('barrel'/'endcap'), 'name', 'radius_mm' (envelope radius), 'phi_rad' (relative to sector centre). Compute cold-wall, vacuum and warm-wall penetration windows and swept conflicts at boards, H-rings, pipe ends and support geometry on these routes and a proposed intervention incl retained board capacities. Check the thin approach at the cold N2 jacket. Quantify rear corner/wall issues. Use local u for z, endcap u relative to warm rear. Full board envelopes and physical capacity bounds. Document needed headers/seals, displaced material and limits honestly. Return compact JSON-serialisable dict; give me the schema early and any constraints. I handle external routing, tests and plots. Write design note before code. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "One importable stdlib module and concise dimensioned ECAL intervention design note. Include a summary for all cases with routes supplied by coordinator.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### SECTOR-REVIEW assignment

```json
{
  "id": "SECTOR-REVIEW",
  "role": "PhysVal",
  "input_revision": "e99ecdbdbffa8c332bc5b3e22d4129e70b8ab964",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/validation/coupled-calorimeters/interfaces.md",
    "tools/hcal_response/config.json",
    "tools/lar_calorimeter/gap400-prototype.json",
    "docs/design/inputs/DES-032-connected-service-sector.md",
    "tools/hcal_response/sector_model.py",
    "tools/hcal_response/sector_native.py",
    "tools/hcal_response/sector_ports.py",
    "tools/hcal_response/sector_hcal.py",
    "docs/validation/service-sector/results.json",
    "docs/validation/service-sector/native.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Read-only independent review of paired service prototype. Check exit-window geometry, margins and native interpretation. HCAL branch/trunk contacts are being checked separately. Return material issues promptly. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Return concise findings and checks. Do not rerun native or modify files.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

## Closed counters for PRs 164–167 · 17 December 2026

The [reconciliation](../usage/USAGE-2026-12-17-pr164-167-completion.json) supersedes earlier missing-counter statements. Verified 2 additional completed turn(s) for this session. The canonical session now contains **24,494,162 tokens**. Cached and reasoning subsets are already included.

## Usage reconciliation on 2026-12-18

The question about next steps led to the service-sector study. Added 1,289,579 observed tokens once to this journal. See the [prototype audit](../usage/USAGE-2026-12-18-joint-prototype-views.md) for scope and counters.
