# SESSION-2026-12-18-layout-174 — Tracker and calorimeter interfaces

## Scope and evidence

A contemporaneous study of [issue #174](https://github.com/asalzburger/nodd/issues/174)
and its annotated image, on a clean dedicated branch from the merged
[ADR-014](../../docs/decisions/ADR-014-hcal-barrel-bends.md) at
`8b480f59a5d3de4fb9e93dc19315b573e445503a`. The [design input](../../docs/design/inputs/DES-003-layout-174.md)
records the image digest and assumptions. The [report](../../docs/validation/layout-174/README.md)
and both figure pairs are in [draft #175](https://github.com/asalzburger/nodd/pull/175).

## Selected conversation

User (verbatim) — “Please tackle Issue #174”

Assistant (summary) — Trace installed hardware first, then test the
signal-only route, both local steps and the directional path consequences
in one study because they share space.

## Decisions and outcomes

Keep the current working geometry. Trial passive patches at R850 and
u3600–3700 with separate angular slots. Gross signal material dominates
panel material. Test the over-capacity upstream pixel path before adopting
the proposal. A translated constant-thickness section can lose paths.
Eight extra HCAL periods require new IDs and add gross steel without
shortening the detector. No native construction, transport, production
change, engineering qualification or human approval.

## Checks and specialist findings

TrackTech identified three separate handoffs and the inherited pixel
capacity failure. SysArch checked the F1 and solenoid restrictions,
side bus and remaining turn range. The tracker tray inventory resolves
the apparent absence of services in the brown region of the sensitive-only
drawing. CaloTech distinguished the occupied rear cryostat from the
508 mm external gap. PhysVal independently checked the coordinator's
calculation at `6c68782c98a13fe658216f1a1134f4240abfc508`,
including four material and clearance controls and five path scans.
That reviewer previously provided the CaloTech reading in the same
thread. It did not author the screen. The later gross steel calculation
uses the local polygon and Steel235 model, with a regression test.
Assignments used explicit role instructions. Native profile loading
was not verified.

Seven study tests and eight ADR-014 tests passed. The first corner test
used unsigned distance even when the arc entered the vessel. Corrected
the independent oracle to detect intrusion. The signed result was unchanged.
Inspected SVG renders and generated PNG versions. Normalized Matplotlib
line endings after the whitespace check. The GitHub connector denied PR
creation with 403. The authenticated CLI created draft #175 with enhancement,
campaign:calorimeters and scope:baseline-design labels. The public snapshot
includes issue #174 and precedes this journal commit.

## Token accounting

[Four closed specialist turns](../usage/USAGE-2026-12-18-layout-174.json)
contribute 5,053,692 input tokens including 4,896,780 cached and 24,900
output including 13,048 reasoning. Total 5,078,592. Exact session start
and execution models are unknown. Exclude the live coordinator until
closure. The [previous selection turn](../usage/USAGE-2026-12-18-hcal-bend-selection-close.json)
adds 5,667,695 only to #173, now 24,139,406 in five turns. Updated both
public snapshots and matched visible records. No turn is split or repeated.

## Specialist assignments

### L174-TRACK assignment

```json
{
  "id": "L174-TRACK",
  "role": "TrackTech",
  "input_revision": "8b480f59a5d3de4fb9e93dc19315b573e445503a",
  "inputs": [
    "docs/layouts/LAYOUT-002-ADR014.json",
    "docs/decisions/ADR-014-hcal-barrel-bends.md",
    "docs/design/DES-043-short-strip-service-redesign.md",
    "docs/design/DES-010-tracker-service-corridors.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Trace actual maintained tracker exits/patches, signal counts/material models, and limits on possible brown-box passive panels at |z|~3450–4050 R~700–1000 in issue 174. Look for realistic route constraints and any project BOM with radiation lengths. Offline source inspection only. Read build/layout174/issue.png if useful. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Concise cited findings, quantitative candidate/consequences to coordinator. No edits.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### L174-SPACE assignment

```json
{
  "id": "L174-SPACE",
  "role": "SysArch",
  "input_revision": "8b480f59a5d3de4fb9e93dc19315b573e445503a",
  "inputs": [
    "docs/layouts/LAYOUT-002-ADR014.json",
    "docs/decisions/ADR-014-hcal-barrel-bends.md",
    "docs/validation/service-sector/README.md",
    "docs/validation/service-sector/ports.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Trace actual and reserved services in issue 174 brown panel region |z|3450–4050 R700–1000, cyan ECAL 4100–4500 and magenta 5660–6168. Bound possible routing, stepping and shifting conflicts including solenoid/forward/service paths. Read build/layout174/issue.png if useful. Offline only. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Short independent trace with precise source locators and recommended envelope bounds. No edits.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### L174-CALO assignment

```json
{
  "id": "L174-CALO",
  "role": "CaloTech",
  "input_revision": "8b480f59a5d3de4fb9e93dc19315b573e445503a",
  "inputs": [
    "docs/layouts/LAYOUT-002-ADR014.json",
    "docs/decisions/ADR-014-hcal-barrel-bends.md",
    "docs/validation/hcal-interface/README.md",
    "docs/validation/combined-calo/README.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "For issue #174 evaluate front and rear stepping and z reduction with X0 and interaction length preservation. Check native ECAL local service/cryostat and HCAL materials and mechanical constraints in the two gaps, especially rear service depth and practical step dimensions. Offline source checks. Image build/layout174/issue.png. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Short technical note with exact source locators and numeric bounds, no edits.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### L174-PHYS assignment

```json
{
  "id": "L174-PHYS",
  "role": "PhysVal",
  "input_revision": "6c68782c98a13fe658216f1a1134f4240abfc508",
  "inputs": [
    "docs/design/inputs/DES-003-layout-174.md",
    "tools/layout_interfaces/screen.py",
    "docs/validation/layout-174/results.json",
    "docs/layouts/LAYOUT-002-ADR014.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Review pinned calculations independently for major errors or caveats affecting the patch material, routing and depth screen. Restrict to offline arithmetic and cited records. No native or web. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Concise report to coordinator, numerical check and any fixes needed. No edits.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
