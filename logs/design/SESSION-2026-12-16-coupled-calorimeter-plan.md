# Joint calorimeter optimisation planning

## Selected conversation

The user asked to plan ECAL and HCAL movement and optimisation together.
The coordinator revised draft PR #164 so one joint choice covers both systems.

## Scope and evidence

The clean starting revision was fb3c84c5d3d8391e23989457112201772402f84c.
The joint plan supersedes the earlier proposal to defer the HCAL decision.
The assignments below use explicit repository role instructions with read-only access.
The coordinator owns all tracked edits. No human acceptance is implied.

## Reproducing the planning table

From the repository root at 3a10d71f1af60bbc65ba403716a55a1abed92bae, run the following Python with bytecode disabled.
Temporary specifications only change the planning inputs. Columns give the gap,
ECAL front and rear, HCAL half-length, front and back, row count, cassette margin,
rear interval, two-ended saving and steel path at eta 0.94 and phi 10 degrees.
Dimensions are in mm. These are envelope and packing calculations with unbuilt services.

```python
import sys, json, tempfile
from pathlib import Path
sys.path.insert(0,'tools/hcal_response')
import compact_screen as screen
base=Path('tools/lar_calorimeter')
for gap,half in [(1000,6260),(400,6260),(400,6000),(660,6000),(400,5740),(400,5660)]:
    hc=json.loads(screen.model.CONFIG.read_text())
    depth=screen.model.validate_config(hc)
    hc['barrel']['half_z_mm']=half
    hc['endcap'].update(front_abs_z_mm=half+500,back_abs_z_mm=half+500+depth)
    screen.model.validate_config(hc)
    layers=screen.model.barrel_layout(hc)
    edge=max(abs(y+l['axial_phase_mm'])+120 for l in layers for y in l['rows_mm'])
    cfg=json.loads((base/('restored-sampling.json' if gap==1000 else 'gap400-prototype.json')).read_text())
    if gap!=1000:
        cfg['front_service_gap_mm']=gap
        cfg['external_routing'].update(hcal_barrel_half_z_mm=half,hcal_endcap_front_z_mm=half+500)
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'study.json'
        f.write_text(json.dumps(cfg))
        _,b,e,s=screen.lar.configs(f)
        budget=screen.services.budget(s)
    assert s['hcal_barrel_half_z_mm']==half and s['hcal_endcap_front_z_mm']==half+500
    print(gap,e['warm_front_z_mm'],e['warm_back_z_mm'],half,half+500,half+500+depth,len(layers[0]['rows_mm']),half-hc['barrel']['end_flange_mm']-edge,half+500-e['warm_back_z_mm'],2*(9350-half-500-depth),round(screen.steel_path(hc,0.94)['total_mm'],2))
```

```text
1000 5100 6260 6260 6760 9350 47 80.0 500 0 2651.57
400 4500 5660 6260 6760 9350 47 80.0 1100 0 2651.57
400 4500 5660 6000 6500 9090 45 80.0 840 520 2412.49
660 4760 5920 6000 6500 9090 45 80.0 580 520 2412.49
400 4500 5660 5740 6240 8830 43 80.0 580 1040 2193.96
400 4500 5660 5660 6160 8750 43 0.0 500 1200 2196.57
```

## Review assignments

```json
{
  "id": "COUPLED-SYSARCH",
  "role": "SysArch",
  "input_revision": "3a10d71f1af60bbc65ba403716a55a1abed92bae",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/validation/lar-gap400/README.md",
    "docs/validation/lar-restored/README.md",
    "docs/validation/lar-gap10k/README.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md",
    "tools/hcal_response/compact_screen.py",
    "tools/hcal_response/model.py",
    "docs/validation/hcal50-edge/README.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Check the coupled axial choices, row and service margins, interfaces and feasibility claims against the source. Identify any material issue in the revised plan. Only review the planning proposal. No edits, publication, simulations or further delegation.",
  "deliverable": "Return only actionable findings or a concise no-blocker statement with exact revision, actual checks and limitations, for coordinator curation.",
  "completion": "Report whether a substantive correction is needed before publishing this planning draft; technical assessment only, no human sign-off."
}
```

```json
{
  "id": "COUPLED-PHYSVAL",
  "role": "PhysVal",
  "input_revision": "3a10d71f1af60bbc65ba403716a55a1abed92bae",
  "inputs": [
    "docs/design/inputs/DES-032-reduced-gap-development-plan.md",
    "docs/design/inputs/DES-032-gap400-prototype.md",
    "docs/validation/lar-gap400/README.md",
    "docs/validation/lar-restored/README.md",
    "docs/validation/lar-gap10k/README.md",
    "docs/design/inputs/DES-046-axial-compaction-screen.md",
    "tools/hcal_response/compact_screen.py",
    "tools/hcal_response/model.py",
    "docs/validation/hcal50-edge/README.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Assess whether joint optimisation, controls, combined response and interpretation of the steel path adequately serve the user request. Identify any material issue in the revised plan. Only review the planning proposal. No edits, publication, simulations or further delegation.",
  "deliverable": "Return only actionable findings or a concise no-blocker statement with exact revision, actual checks and limitations, for coordinator curation.",
  "completion": "Report whether a substantive correction is needed before publishing this planning draft; technical assessment only, no human sign-off."
}
```

## Decisions and outcomes

The comparison includes a 400 mm gap with 43 HCAL rows, two 45-row alternatives,
and reference and translation controls with 47 rows. The 660 mm alternative is
a proposed study point one row pitch away. The coupled layout must satisfy
shared services and combined electromagnetic and hadronic measurements.
No implementation, simulation baseline change or human approval occurred.

## Review handoffs

At 3a10d71f1af60bbc65ba403716a55a1abed92bae, /root/gap_sysarch checked
packing, clearances and interfaces and independently reproduced the three
steel paths to rounding. The reviewer flagged that this journal and its table
recipe needed inclusion in the final branch. Both are supplied here.
At the same revision /root/gap_physval assessed all nine assigned inputs,
including controls, service fidelity, coupled shower measurements, held-out
calibration and independent confirmation. Neither assessment required a
change to the plan. Neither is an engineering or physics acceptance decision.

## Commands and validation

The coordinator ran the Python calculation above and replayed it from this
journal, comparing every output with the retained values and all five table
rows with the plan. All 38 relative links across the three changed documents
resolved with this journal included. Project records passed validation.
The GitHub connector returned 403 on the metadata update. The existing gh
CLI updated the title and description. Connected readback confirmed the open
draft and no comments at capture. The original PR remains
[PR #164](https://github.com/asalzburger/nodd/pull/164).

## Changes and limitations

The paired record lists the revised plan, two design cross-links, tracking
and PR interaction records. Source calculations used existing Python models.
No new native geometry or shower results were produced. Exact coordinator
and specialist token counters were unavailable. Empty usage means unknown.

## Closed counters for PRs 164–167 · 17 December 2026

The [reconciliation](../usage/USAGE-2026-12-17-pr164-167-completion.json) supersedes earlier missing-counter statements. Verified 3 additional completed turn(s) for this session. The canonical session now contains **9,517,484 tokens**. Cached and reasoning subsets are already included.
