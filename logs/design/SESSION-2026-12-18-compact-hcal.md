# SESSION-2026-12-18-compact-hcal — Close the inner HCAL gap and trim longitudinal size subject to nuclear depth

## Scope and evidence

Independent proposal on fb6f1be60f59cf6ced66a00810ce5448c43adbfc from a clean worktree. The user approved the preceding study as input. This authorization covers implementation and leaves hardware approval open. Public messages and local checks are partial evidence.

## Selected conversation

User (verbatim)

> I see this is coming together - take  #175  as aproved, and start with a new Tracker PR implementing the patch panels and their routing.
>
> Keep the EM gap to route the services of EM and Tracker out
>
> New Calorimter PR to close the HCAL gap and reduce the HCAL size in z to still keep the required nuclear interaction depth, however, strip off what's possible to keep the design compact

Assistant (paraphrase) Keep the EM services gap. Test the shortest full stack with signed native depth and seam controls.

## Decisions and outcomes

Retain the 140 mm EM rear reservation. Move 24 mm and remove 14 full rear periods. Recheck F1 and shift only the steel quarter cuts after the original aligned joints failed the regular-ray screen. No production selection.

## Commands and validation

See the paired JSON and reproduction guide for commands and limits. The aligned control gave 358 regular samples below eight through |η| = 3. The staggered geometry reduced that to zero. Exact Barrel cracks remain. The passive tracker overlay omits the full tracker. The Spack setup changed and default Geant4 dataset paths were missing. Native geometry imports were checked independently. No transport.

## Changes and revision links

See the paired JSON file list and Git history. The enclosing accounting commit cannot cite itself.

## Token accounting

Recovered closed turns with tools/session_logging/recover_usage.py and matched visible messages by exact thread and turn. Imported the reviewed subset using session_log.py import-usage after a dry run. See logs/usage/USAGE-2026-12-18-compact-hcal.json. SHORT-SPACE and SHORT-DEPTH, 3,804,914 total tokens. Exclude the shared live coordinator until closure and never split a counter. Model and comprehensive prior history unavailable. Assignment records follow.

### SHORT-SPACE assignment

```json
{
  "id": "SHORT-SPACE",
  "role": "SysArch",
  "input_revision": "fb6f1be60f59cf6ced66a00810ce5448c43adbfc",
  "inputs": [
    "docs/design/DES-045-hcal-restored-ecal-pion50.md",
    "docs/validation/layout-174/README.md",
    "docs/decisions/ADR-014-hcal-barrel-bends.md",
    "tools/hcal_interface/compact.py",
    "tools/hcal_response/export.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Check compact endcap strategy against service/cable clearances, F1 coolant route, IDs and construction, axial reductions. User wants close HCAL gap by replacing rear plates with smaller fronts preserving nuclear depth. Test 8 extra first 2800 apothem plates from u5824, 4 retained and trim >=8 full layers at rear. Look for mitigation at bore, conservative depth strategy, and further reasonable shortening. No native or web. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Brief independent constraints and recommendations with source locators. No edits.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### SHORT-DEPTH assignment

```json
{
  "id": "SHORT-DEPTH",
  "role": "PhysVal",
  "input_revision": "fb6f1be60f59cf6ced66a00810ce5448c43adbfc",
  "inputs": [
    "docs/design/DES-045-hcal-restored-ecal-pion50.md",
    "docs/validation/layout-174/README.md",
    "docs/decisions/ADR-014-hcal-barrel-bends.md",
    "tools/hcal_interface/compact.py",
    "tools/hcal_response/export.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Determine a defensible required nuclear-depth benchmark from project evidence for the user's #175 follow-up. Independently evaluate max removal assuming eight new plates at u5824 apothem 2800, four existing noses, keep full outer barrel. Assess direction, angular losses, crack and active-depth caveats. Read local baseline rays if useful. Offline only. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Defensible numeric targets and recommendation with locators for the implementation. No edits.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
