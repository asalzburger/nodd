# Calorimeter: Optimise both HCAL faces around the E/600 service bend

User request, verbatim — “Ok, let's go with the CMS-inspired stepped HCAL Barrel/Endcap interface, optimise both faces together and implement this in DD4hep. Please make this the next PR with SVG and PNG drawings, token counting and labelling.”

## Scope and decision

Started from a clean separate worktree at #171, `2b5f0b1e5f8247778511924d6ba487d93fd1ae9a`.
The coordinator used the repository coordination, design-evidence,
review-validation and ACTS Spack workflows. Retained the E/600 F1
prototype, central barrel profile and common HCAL Barrel name. No
production integration, human approval or milestone change.

[Study](../../docs/validation/hcal-interface/README.md) ·
[Design inputs](../../docs/design/inputs/DES-046-paired-faces.md) ·
[Reproduction](../../docs/validation/hcal-interface/reproduce.md)

The shared 400 mm bend bounds the extension on each side of the
service corridor. The selected 52-layer extension leaves 340 mm at
large radius and four truncated endcap periods recover 172 mm at
small radius. The tighter control helps near |η| = 1.28–1.30 but
leaves only 0.647 mm after the access allowance against 30 mm for
the selected pair. The selected pair adds 271.67 t, 723,072 channels
and 67.41 kW at the lowest studied current relative to #171.

## Execution and review

The node preflight warned of changed setup and lockfile fingerprints
and stale Geant4 dataset defaults. Native DD4hep and ROOT were checked
directly. These jobs read no transport datasets. Reused ignored F1
build products and scans from the parent worktree. Re-export verified
the original detector and material XML byte for byte. A shared row list
was replaced with per-layer copies before validation. Running a second
Cling trace definition required a fresh process. Individual native stages
are now separate invocations. Both geometries passed overlap, synthetic
readback and mass checks. Compared 45,210 rays per geometry and 80
off-seam controls. Exact-seam ECAL anomalies remain unresolved. Plotted
regular paths only and checked rendered vector figures.

* SysArch independently confirmed the turn and corner limits, including
  failure of the full-radius advance and deeper collectors.
* SoftEng identified the old flange conflict and checked the 6-bit
  layer limit. Outer flanges now move with the new rows. The XML audit
  compares inherited addresses and poses. Native readback covers each
  new carrier.
* PhysVal independently reproduced the two solutions, native evidence
  hashes, material and channel increments and 48 angular summaries at
  `9e60b5ca51b382439e6a6f2bcde6f5004af5ec87`. The final table adds two
  intermediate η samples per model to cover all points in 1.32–1.42.
  Added depth alone cannot establish a shower improvement.

The roles above were assigned explicitly. Native profile selection and
execution models remain unverified. Remaining work includes the two-plane
manifold and feed, support, extraction, seam investigation, endcap layer
ordering in downstream analyses and matched showers.

## Accounting

The [usage inventory](../usage/USAGE-2026-12-18-hcal-paired-faces.json)
contains only the three matched closed specialist turns. Recorded
4,686,564 input tokens (4,530,182 cached) and 17,601 output tokens
(9,960 reasoning), totalling 4,704,165. No estimate for the live
coordinator. Reviewed the PR snapshot and visible specialist messages.
Local paths were omitted from public evidence.

[Draft PR #172](https://github.com/asalzburger/nodd/pull/172) was published from a separate clean worktree with the authenticated CLI and labelled enhancement, campaign:calorimeters and scope:baseline-design. The captured head precedes the journal commit. The active coordinator counter is unavailable until turn closure.

### PAIR-CLEARANCE assignment

```json
{
  "id": "PAIR-CLEARANCE",
  "role": "SysArch",
  "input_revision": "2b5f0b1e5f8247778511924d6ba487d93fd1ae9a",
  "inputs": [
    "docs/validation/stepped-hcal/exit.md",
    "tools/stepped_hcal/exit_screen.py",
    "docs/validation/combined-calo/interfaces.md",
    "tools/hcal_response/sector_model.py"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently check a coupled geometry, 1 extra barrel row from apothem 3474 to 5720, inner face u5740 outer u6000. Proposed new HCAL Endcap annular front plates at u6168,6211,6254,6297 and stepped outer apothems to follow outside of R400 bend (account for polygon corners, OD100 plus 20 and 50 access). Retain 300 bore. Derive radial limits, best placement and adverse controls. Read-only stdlib, no native. Send quantitative findings promptly. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Numerical signed interface constraints and risks.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### PAIR-READOUT assignment

```json
{
  "id": "PAIR-READOUT",
  "role": "SoftEng",
  "input_revision": "2b5f0b1e5f8247778511924d6ba487d93fd1ae9a",
  "inputs": [
    "tools/hcal_response/export.py",
    "tools/hcal_response/model.py",
    "tools/stepped_hcal/check.py",
    "tools/combined_calo/readback.py",
    "prototypes/hcal_response/HCAL.cpp"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently assess factory, layer IDs, packing and test pitfalls. New barrel rows at both ends of layers 8..59 preserve old carrier IDs by appending rows. Endcap additions on each side with four different outer apothems before existing endcap, system14 local layer IDs 60..63. Inspect code and advise on checks, no native commands. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Short actionable notes including ID and geometry cautions.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### PAIR-REVIEW assignment

```json
{
  "id": "PAIR-REVIEW",
  "role": "PhysVal",
  "input_revision": "9e60b5ca51b382439e6a6f2bcde6f5004af5ec87",
  "inputs": [
    "docs/design/inputs/DES-046-paired-faces.md",
    "tools/hcal_interface/compare.py",
    "tools/hcal_interface/compact.py",
    "tools/hcal_interface/faces.py",
    "docs/validation/hcal-interface/results.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently assess matched DD4hep evidence, verify limits/trade-offs, seams, conclusions offline at exact commit. No new native run or online work. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Short numerical findings and risks.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
