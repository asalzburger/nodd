# SESSION-2026-12-18-hcal-entry — Later ECAL service entry

## Scope and evidence

[PR #178](https://github.com/asalzburger/nodd/pull/178) follows merged
#176 and #177 at `6a2cc67a11e26253ee2dd287b1dbb0300320ca62`. Clean implementation
worktree. The initial feasibility discussion used the #177 branch, with
the tracker inputs from #176. The source revision for the assignments
includes the new [design input](../../docs/design/inputs/DES-046-hcal-entry.md).

## Selected conversation

User (verbatim) — “Last refinement on the HCAL, is there a way to insert the service at a highter z e.g. +/- 3700 mm and thus gain a bit of HCAL coverage of the short layers in the center ?”

Assistant (summary) — Try the 3660 mm first bend to extend the 11 inner
layers by 560 mm at each end while retaining the warm gap.

User (verbatim) — “Got you, let's do this, prepare a PR with this adaption.”

Assistant (summary) — Implement the new entry as a separate DD4hep
prototype, check the occupied hardware and compare it to #177.

## Decisions and outcomes

The later bend adds 3200 carriers and 170,112 tile channels, about
58.294 t in the model. The [port review](../../docs/validation/hcal-entry/ports.md)
found a 24.54 mm vacuum corner clearance at 3660 and an intersection
at 3700. Existing wet hardware needs relocation or new terminations.
The [native comparison](../../docs/validation/hcal-entry/README.md)
confirms gains on both signs and unchanged Endcap controls. Exact cracks
remain. No formal approval or production selection.

## Commands and validation

The ACTS Spack setup and lock fingerprints changed. Rechecked the node,
DD4hep, ROOT and Python imports. Default Geant4 datasets were unavailable.
No shower transport. The geometry load reports inherited Arb8 reordering.
Reproduced the earlier graded compact against its hash checks.
The first reduction started before the joint receipt existed. Reran it
successfully after the overlap stage finished. Both worlds gave zero
findings. See the [commands](../../docs/validation/hcal-entry/reproduce.md)
and paired JSON. All 16 new and 135 existing offline checks passed.
Visually reviewed the three figures. The validation portals record
native solids, finite ray comparisons and limitations separately.

## Changes and revision links

See the paired JSON for the branch, changed paths and result revisions.
Git history locates the enclosing accounting commit. The previous
[shared coordinator turn](SESSION-2026-12-18-interface-coordination.md)
has a separate canonical account. GitHub discussion capture covered
the three preceding approvals and the new draft.

## Token accounting

Matched the closed feasibility turn and three completed specialist turns
by exact ID to the [filtered recovery](../usage/USAGE-2026-12-18-hcal-entry.json).
Used recover_usage.py and session_log.py import-usage with a dry run,
then synchronized the per-PR interactions. Total 8,141,563 observed
tokens including 7,983,096 cached inputs. Exclude this open coordinator
turn until it closes. Execution model and complete client history unknown.

### ENTRY-PORT assignment

```json
{
  "id": "ENTRY-PORT",
  "role": "SysArch",
  "input_revision": "b8cadbebf69add0d3610b13c658b5e63f7542478",
  "inputs": [
    "docs/design/inputs/DES-046-hcal-entry.md",
    "docs/validation/hcal-gradual/README.md",
    "docs/validation/compact-hcal/README.md",
    "tools/hcal_response/sector_model.py",
    "tools/hcal_gradual/profile_hcal.py",
    "tools/hcal_response/sector_ports.py",
    "tools/lar_calorimeter/barrel_services.py"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/hcal_entry/ports.py",
    "tools/hcal_entry/test_ports.py",
    "docs/validation/hcal-entry/ports.md"
  ],
  "task": "Implement reproducible analytical cold-side port / hardware and wall window screen for u3660 first bend and u3100,3700 controls. Include board slots, end bath, rings, pipes and cryostat corner limitations. Do not edit geometry or sector source. Standard library module ports.py with report() returning compact JSON-serializable dict, no file writes other than assigned files. Explain revised allocation, limitations and required interventions. Can import tools/hcal_response/sector_model.py from script using sys.path. Include focused tests. Timing target under 6 minutes. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Code, tests and concise linked ports.md, report results and keys. I will store ports.report() under results.json['ports'].",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### ENTRY-COVER assignment

```json
{
  "id": "ENTRY-COVER",
  "role": "PhysVal",
  "input_revision": "b8cadbebf69add0d3610b13c658b5e63f7542478",
  "inputs": [
    "docs/design/inputs/DES-046-hcal-entry.md",
    "docs/validation/hcal-gradual/README.md",
    "docs/validation/compact-hcal/README.md",
    "tools/hcal_response/sector_model.py",
    "tools/hcal_gradual/profile_hcal.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently assess expected active and steel gains and limitations of the u3660 proposal relative to #177. Investigate angular ranges, possible failure modes and suggest specific physics checks. Standard-library calculation only. No edits. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Independent compact assessment with numerical evidence.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### ENTRY-ROUTE assignment

```json
{
  "id": "ENTRY-ROUTE",
  "role": "SoftEng",
  "input_revision": "b8cadbebf69add0d3610b13c658b5e63f7542478",
  "inputs": [
    "docs/design/inputs/DES-046-hcal-entry.md",
    "docs/validation/hcal-gradual/README.md",
    "docs/validation/compact-hcal/README.md",
    "tools/hcal_response/sector_model.py",
    "tools/hcal_gradual/profile_hcal.py",
    "tools/tracker_panels/model.py",
    "prototypes/tracker_panels/Panels.cpp",
    "tools/tracker_panels/export.py"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/hcal_entry/routes.py",
    "tools/hcal_entry/test_routes.py"
  ],
  "task": "Build a native external EM routing witness using nODDTrackerPanels generic primitive factory. Implement module routes.py with detector() returning xml.etree.ElementTree Element for DD4hep detector named EntryRoutes id=18 type=nODDTrackerPanels with Air torus and tube pieces using full physical radii. Both signs and all 16 stations, use all lines sector_model.routes(kind) and actual R400 path shifted barrel +560 (3560 handoff, 3660 bend, shorter straight to fixed 5825); unchanged endcap and outer exit. Clip away everything before jacket clears the unmodified ECAL cryostat by 20 mm, for both sources. Check entire shifted geometry including barrel arcs externally. Only standard library, own imports, avoid module collisions. No native execution, geometry builds or change to Tracker. Add focused tests and report to me offsets, count and qualifications. I integrate into overlap checks. Timing target under 5 minutes. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Working module and tests on assigned paths. Please send function contract and expected counts promptly.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

## Usage reconciliation on 2026-12-18

The implementation turn that was still open at publication has now closed. Added 15,280,529 observed tokens once to this journal. See the [prototype audit](../usage/USAGE-2026-12-18-joint-prototype-views.md) for scope and counters.
