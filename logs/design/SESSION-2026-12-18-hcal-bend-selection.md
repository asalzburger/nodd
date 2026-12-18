# SESSION-2026-12-18-hcal-bend-selection — Select the HCAL Barrel profile at both service bends

## Scope and evidence

Contemporaneous follow-up to [#173](https://github.com/asalzburger/nodd/pull/173).
Clean start at `2caa6eb2d72006cb8516f3371481ea647458adb5`. DES-046, LAYOUT-002 and ADR-014.

## Direction recorded in the matched app turn

User (verbatim)

> Yes, I do not want the fully gradual bend, that does not make sense. Make the first option with inner / outer bend to be the new baseline, update the full detector r-z view, do the token accounting and wrap up for sign-off.

Assistant (summary). Use the first option as the default export and retain
the alternative solely for reproducibility. Show the full signed layout
and two bend details. Keep human sign-off pending.

## Decisions and outcomes

[ADR-014](../../docs/decisions/ADR-014-hcal-barrel-bends.md) selects
`retain` for E/600 F1. The default export verifies both the archived
parent and selected hashes. `--both` reproduces the rejected comparison.
The full detector [R–Z view](../../docs/layouts/LAYOUT-002-tracker-3t-lar.md)
shows DES043 bounds and the conditional solenoid alongside the six-collection
compact. The [unsigned review record](../../docs/signoff/DES-046-signoff.md)
targets `80b621dc7e47440a0fa28bfcabd76df250e9d27f`.
The later accounting and review paperwork leave the design unchanged.

## Checks and limitations

Re-exported the selected compact and verified all four files, the raw ray
file hash and the 272,688 retained placements. Ran 64 geometry and layout
tests. Inspected the rendered SVG and PDF, extending the inner inset to
show the full cover and allowance. No new DD4hep or transport run was
needed to identify this previously tested compact. The earlier SysArch
and PhysVal assessments are in the [comparison journal](SESSION-2026-12-18-gradual-hcal.md).
PubDoc checked eight source hashes, 71 layers, four front plates, the
compact hash, clearances and numerical claims at the proposed revision.
The SVG matched byte for byte and the PNG was inspected. No material
discrepancy was reported. The role used explicit fallback instructions.
This documentation review grants no approval.

The outer bend has no surplus over the 20 mm allowance at the limiting
turn. Cable routing, loading, tolerances, exact-boundary navigation and
matched showers remain open. The GitHub connector denied the metadata
update with HTTP 403. The authenticated CLI updated the existing draft
and refreshed its public snapshot at the review revision. Labels retained
were enhancement, campaign:calorimeters and scope:baseline-design.

## Accounting follow-up after closure

[Recovered coordinator](../usage/USAGE-2026-12-18-hcal-bend-selection-close.json)
adds 5,644,430 input and 23,265 output tokens. The final total for #173
is 24,139,406 tokens across five turns. No part is allocated to #174.

## Token accounting at publication

The [previous coordinator](../usage/USAGE-2026-12-18-gradual-hcal-close.json)
adds 15,627,205 tokens to the comparison journal. Its original two
specialist turns bring that session to 17,592,215.
The [closed PubDoc turn](../usage/USAGE-2026-12-18-hcal-bend-selection.json)
adds 877,892 input tokens (855,418 cached) and 1,604 output tokens
(79 reasoning), giving 879,496 for this session. The four completed
turns therefore total 18,428,299 input and 43,412 output, or **18,471,711**
for #173. Subsets are included once. The live coordinator is excluded
until closure. Execution models and exact session start are unavailable.
The [interaction ledger](../../interactions/pr-0173.json) links visible
messages to the matching closed turns and records the selection prompt.

### BEND-REVIEW assignment

```json
{
  "id": "BEND-REVIEW",
  "role": "PubDoc",
  "input_revision": "80b621dc7e47440a0fa28bfcabd76df250e9d27f",
  "inputs": [
    "docs/decisions/ADR-014-hcal-barrel-bends.md",
    "docs/validation/hcal-gradual/results.json",
    "docs/layouts/LAYOUT-002-ADR014.json",
    "tools/hcal_gradual/full_rz.py",
    "detector/config/combined-calorimeter-baseline.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Review claim consistency of the signed R–Z composite, current baseline selection and decision against pinned primary records. Tight read-only scope, no native execution, no web, short report. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Report material discrepancies and checks at this exact revision.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
