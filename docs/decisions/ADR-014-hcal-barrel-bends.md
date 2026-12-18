# ADR-014 — Follow the inner and outer service bends with the HCAL Barrel

- Status: DRAFT / PROTOTYPE, working baseline selected 2026-12-18
- Human direction: [selection request](../../logs/design/SESSION-2026-12-18-hcal-bend-selection.md)
- Human owner and formal technical review: pending
- Prepared with Codex in [#173](https://github.com/asalzburger/nodd/pull/173)
- Supersedes the HCAL Barrel lengths in [ADR-013](ADR-013-combined-calorimeter-baseline.md). Retain its Endcap, E/600 and F1.
- [Machine-readable selection](../../detector/config/combined-calorimeter-baseline.json) · [Reproduce](../validation/hcal-gradual/reproduce.md)

## Decision

**NODD DESIGN CHOICE.** Use the first option (`retain`) at
`2caa6eb2d72006cb8516f3371481ea647458adb5` for new combined
calorimeter studies in LAYOUT-002. Increase the half-length of the HCAL
Barrel around the inner and outer bends on both ends. Keep the straight
service run and its 2200 mm change in half-length at apothem 3130 mm.
Keep a single HCAL Barrel technology. The fully gradual option is rejected.

[![Full signed-z working layout with both bends](../layouts/figures/LAYOUT-002-ADR014-rz.png)](../layouts/figures/LAYOUT-002-ADR014-rz.svg)

## Geometry and alternatives

**FACT about the model.** Read the [layer table](../validation/hcal-gradual/results.json)
from smaller to larger apothem. Dimensions are mm. The cover up to 3130
follows the last inner layer. Each face includes its 20 mm flange.

| Group | Barrel half-lengths |
| --- | --- |
| 11 layers starting at R2662 | 3140, 3180, 3230, 3260, 3280, 3300, 3330, 3360, 3400, 3460, 3540 |
| 8 layers starting at R3130 | 5740, 5790, 5840, 5890, 5940, 5960, 5970, 5980 |
| 52 layers starting at R3474 | 6000 |

Keep the 20.3 mm central ECAL–HCAL clearance, the 400 mm warm ECAL gap,
the four HCAL Endcap front periods starting at |z| = 6168 and the full
stack from 6340 to 8930. The outer axial opening remains 340 mm.
The [ADR-013 control](../../detector/config/combined-calorimeter-adr013.json)
uses three constant lengths. It avoids additional mass but leaves space
unused at both bends. Rebuild that parent first for a controlled comparison.

**INFERENCE from the [comparison](../validation/hcal-gradual/README.md).**
Forcing gradual growth across the straight would remove 5920 existing
carriers and shorten active paths on 1685 regular rays. The selected
profile preserves all 272,688 existing carriers, adds 768 carriers and
38,784 channels, and adds 31.12 t of non-air mass. No regular ray in the
sample loses scintillator path. Material paths alone cannot establish
shower response.

## Sign-off scope and open work

The [bend calculation](../design/inputs/DES-046-gradual-barrel.md) allows
120 mm beyond each face and 20 mm around the OD100 route with 400 mm
bend radius. Minimum collector-to-jacket distances are 20.59 mm inside
and 20.00 mm outside over the turn sweep. At the limiting outer location
the entire allowance is used. Confirm real cable radii, collector and
header connections, tolerances, extraction, supports and loading before
engineering release.

The selected compact passed the native overlap screen at 0.001 mm and
12,896 endpoint address probes. Resolve the 98 exact-seam ECAL
discrepancies and run matched Geant4 showers on this revision before
drawing response conclusions. The full R–Z composite adds tracker and
conditional solenoid context to the calorimeters. Integration remains open.

Only the working choice is recorded here. Human sign-off under
[ADR-002](ADR-002-review-and-signoff-policy.md) is pending.

| Role | Assigned human | Reviewed revision | Date | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| Design sign-off | Pending | Pending | — | Pending | Pending |
