# ADR-013 — Combined calorimeter working baseline

- Status: DRAFT / PROTOTYPE, working baseline selected 2026-12-18
- Human direction: [selection request](../../logs/design/SESSION-2026-12-18-hcal-baseline-172.md)
- Human owner and formal technical review: pending
- Prepared with Codex in [#172](https://github.com/asalzburger/nodd/pull/172)
- Parent: [ADR-012](ADR-012-e600-f1-calorimeters.md). Retain E/600 and F1. Replace its HCAL profile for new combined studies.
- [Machine-readable selection](../../detector/config/combined-calorimeter-adr013.json) · [Reproduce](../validation/hcal-interface/reproduce.md)

> Historical control. [ADR-014](ADR-014-hcal-barrel-bends.md) replaces the Barrel lengths for new studies.

## Decision

**NODD DESIGN CHOICE.** Use the **selected** DD4hep geometry from
`cf495ff55c44663893af12eced1c8a714034be10` for new combined calorimeter
studies in LAYOUT-002. Build it with the default
[HCAL interface exporter](../../tools/hcal_interface/compact.py).
Keep the tighter pair, [#171](../validation/stepped-hcal/README.md) and
the original [F0 and F1](../validation/combined-calo/README.md) as controls.
The chosen geometry has a single HCAL Barrel technology and a stepped
Barrel/Endcap interface on both ends. Use the baseline hashes when
attributing new results.

[![Selected R–Z profile and service bend](../validation/hcal-interface/layout.png)](../validation/hcal-interface/layout.svg)

## Geometry and evidence

**FACT about the pinned model.** The [native receipts](../validation/hcal-interface/results.json)
and [design inputs](../design/inputs/DES-046-paired-faces.md) fix the following
dimensions in mm. Axial coordinates use absolute z. Polygon radii are apothems.

| Component | Working geometry |
| --- | --- |
| Restored LAr ECAL | Warm barrel ends at 4100, endcap at 4500–5660, warm gap 400 |
| HCAL Barrel | 11 central layers from 2662 to 3130 through 3140, giving 20.3 radial clearance to ECAL. Eight longer layers end at 5740. The outer 52 start at 3474 and end at 6000. Outer face at 5720. |
| HCAL Endcap | Four periods start at 6168, 6211, 6254 and 6297 with outer apothems 3010, 3050, 3100 and 3180. Full stack at 6340–8930 with apothems 300–5710. |
| F1 forward system | Full collar at 3950–4390 and core at 4850–6650 as in ADR-012 |

**INFERENCE.** E/600 describes the inherited service reservation. The
sector-face opening between the two HCAL envelopes is 557 mm at
3130–3180, 600 mm at 3180–3474 around the turn and 340 mm at 3474–5710.
External routing remains a clearance model. The [comparison](../validation/hcal-interface/README.md)
shows why preserving 30 mm of turn range after the access test takes
priority over the extra sampling near |η| = 1.28–1.30 in the tighter
pair, which retains only 0.647 mm. Relative to #171 the selection adds
271.67 t, 723,072 channels and 67.41 kW at the lowest studied current.

## Scope and review gates

This selection covers the combined ECAL, HCAL and FCAL compact. The
[tracker plus ECAL export](../../tools/calorimeter_baselines/README.md)
has a different scope and retains its own November configuration.
Neither a full detector export nor production sign-off follows from this
decision. Keep historical geometry, calibration and sample identities.

- Read all six collections, including system 16 as part of HCAL Barrel.
  The physical endcap order is 60–63 followed by 0–59.
- Use the native overlap and readback checks as geometry evidence.
  Investigate exact-seam navigation and run matched six-collection
  showers. The [#170 pilot](../validation/combined-showers/README.md)
  tested the earlier five-collection geometry. Its results cannot qualify
  these faces.
- Check the two-plane manifold, central service feed, additional load,
  extraction, supports, thermal budgets and forward interfaces. Reopen
  the geometry choice if these checks fail.

Human engineering and physics reviewers, review dates and sign-off
remain unassigned. The user selected the working geometry only.
