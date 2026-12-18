# Calorimeter: prototype B with a 20.3 mm central ECAL–HCAL gap

User request, verbatim — “We should go with B, let's do a stepped HCAL barrel - the idea is to keep the gap as small as possible”

## Scope and outcome

The clean task worktree started at #169, `11872c8081135401682ef3532e7db7cc10d7f730`.
The [DES-046 proposal](../../docs/design/inputs/DES-046-stepped-barrel.md),
[comparison](../../docs/validation/stepped-hcal/README.md) and
[recipe](../../docs/validation/stepped-hcal/reproduce.md) record the choices,
measurements, commands and limitations. The selected direction is B. A 20 mm
trial clearance and a single half plate give 20.3 mm at the nearest face.
Formal approval, vessel installation, structural loads and service routing
remain open. Added mass is 323.55 t and nominal local heat is 91.64 kW.
The original E/600 + F1 configuration remains available. No showers or
production changes were made.

## Execution and assessment

The coordinator reverified DD4hep 1.38 and ROOT 6.40.04 after setup and
lockfile fingerprint warnings. Geant4 reported stale default dataset paths.
No transport data were required. We reused #169 inputs and libraries except
for the rebuilt HCAL factory and regenerated the parent ECAL and HCAL XML
separately, matching both detector and material files byte for byte.
ROOT reordered Arb8 vertices as before. The six-system prototype passed the
native mother and mass screens, prefix count and synthetic readback. In
the matched scans the upstream ECAL path changed on four exact seam rays.
The 16 nearby controls agreed. We retain the four as navigation failures,
exclude diagnostic azimuths from regular summaries and make no performance
claim. We visually checked both SVG renderings and generated PNG versions.
The GitHub connector returned 403 on draft creation. The authenticated CLI
created #171 and applied the labels. The first project policy check
rejected the plural area in the PR title. We changed it to the required
singular Calorimeter area and refreshed the PR snapshot.

The explicit SysArch and SoftEng assignments examined the parent at 11872c80.
SysArch provided the analytic corner test and identified the blocked radial
handoff. The initial 21-row trial stopped before the whole takeoff band.
Using the finite OD100 bend and 120 mm reservation allows 23 rows. The
coordinator updated the calculation to include the rear cover and the
half-thickness first plate. SoftEng found the system 13/14 restriction
and advised a separate system and readout with local layer numbers.
The coordinator implemented and tested the named system 16 case. PhysVal
independently reproduced the dimensions, channel and mass totals, original
readouts and regular profiles at 6c926a4883db177cdde5000a69d8dcc79c981d42.
Its offline review identified the need to classify the seam rays as invalid.
The coordinator performed the native tests. Roles were explicitly assigned.
Native profile loading and the execution models remain unverified.

## Token accounting

The [recovery inventory](../usage/USAGE-2026-12-18-stepped-hcal.json) selects
the three completed assignment turns by ID and matches them to the app's
visible replies. Counts cover only those turns. Historical events are excluded
from token totals. Observed input 6,643,374 including 6,520,151 cached,
output 15,744 including 9,256 reasoning, total 6,659,118. The active coordinator
turn is unavailable and excluded. No estimates were used.

[Draft PR #171](https://github.com/asalzburger/nodd/pull/171) was published from a separate clean worktree with the authenticated CLI and labelled enhancement, campaign:calorimeters and scope:baseline-design. The captured head precedes the journal commit. The active coordinator counter is unavailable until turn closure.

### STEP-INTERFACES assignment

```json
{
  "id": "STEP-INTERFACES",
  "role": "SysArch",
  "input_revision": "11872c8081135401682ef3532e7db7cc10d7f730",
  "inputs": [
    "docs/validation/service-sector/README.md",
    "docs/validation/combined-calo/interfaces.md",
    "tools/combined_calo/barrel_gap.py",
    "tools/hcal_response/config.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independent interface review of B central inward extension at 43 mm pitch with original 3130 end regions. Find tightest defensible radial & axial reach, explicit constraints incl real services, installation and risks. Send early conclusions. No native tools needed. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Short quantitative guidance and limitations.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### STEP-READOUT assignment

```json
{
  "id": "STEP-READOUT",
  "role": "SoftEng",
  "input_revision": "11872c8081135401682ef3532e7db7cc10d7f730",
  "inputs": [
    "tools/hcal_response/model.py",
    "tools/hcal_response/export.py",
    "tools/combined_calo/assemble.py",
    "tools/combined_calo/audit.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently inspect how to add 10 or 11 inner HCAL layers in a separate barrel system preserving IDs and using native factory. Find concrete pitfalls/test recommendations. No native tools needed. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Concise independent implementation guidance with checks.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### STEP-REVIEW assignment

```json
{
  "id": "STEP-REVIEW",
  "role": "PhysVal",
  "input_revision": "6c926a4883db177cdde5000a69d8dcc79c981d42",
  "inputs": [
    "docs/design/inputs/DES-046-stepped-barrel.md",
    "tools/stepped_hcal/step.py",
    "tools/stepped_hcal/check.py",
    "tools/stepped_hcal/results.py",
    "docs/validation/stepped-hcal/results.json",
    "docs/validation/combined-calo/results.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently assess prototype B dimension screen, mass, readout and signed path comparison, including seam anomalies. Use offline calculations only. Review exact pinned evidence with git show. Report concrete corrections if needed. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Concise findings and limits for the unapproved prototype.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
