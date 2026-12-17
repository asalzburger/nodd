# ADR-012 — Use E/600 and F1 for the combined calorimeter prototype

- Status: DRAFT / PROTOTYPE
- Created: 2026-12-17
- Human direction: E/600 and F1 explicitly selected for the next prototype
- Human owner and technical sign-off: pending
- Related work: [#166](https://github.com/asalzburger/nodd/pull/166) and [#167](https://github.com/asalzburger/nodd/pull/167)
- Related decisions: [ADR-009](ADR-009-layout002-lar-calorimeter.md) and [ADR-010](ADR-010-common-forward-calorimeter.md)
- Supersedes: none

## Decision

**NODD DESIGN CHOICE.** Build **E/600 with F1** as the primary combined
DD4hep calorimeter geometry. Keep E/600 with F0 as a matched control that
omits the collar and its dedicated services. The user explicitly selected
F1 after choosing E. This fixes the study configuration for the
[combined geometry step](../design/inputs/DES-032-reduced-gap-development-plan.md).
The maintained detector export and formal approval states stay unchanged.

| Interface | Frozen prototype dimensions [mm] |
| --- | --- |
| LAr ECAL | Warm barrel end at 4100, 400 gap, warm endcap at 4500–5660 |
| HCAL | 43 barrel rows, half-length 5740, 600 exit, 60-layer endcap at 6340–8930 |
| F1 full collar | R50–450, body at 3950–4390, sampling at 3960–4060, collector at 4390–4440 |
| Shared forward core | R50–290, body at 4850–6650, sampling at 4870–6070 |
| Forward services | R294 collar turns at 8993 before R284 core at 9053, both reach R5950 |

Use absolute z on both ends with proper rotations. The 400 ECAL gap, 600
HCAL exit and 60 collector-to-ECAL clearance describe different interfaces.

## Evidence and alternatives

**INFERENCE** from [the service study](../validation/service-sector/README.md)
and [the forward scan](../validation/e600-forward/README.md) at
`7f515e526715127d4e82ae878a6f1f20fc431a18`. E/600 saves 840 mm between
the two HCAL rear faces versus A. It retains 40 mm of trial turn budget
after 10 mm motion and 40 mm withdrawal. The 550 exit would be short by
10 mm in that test. These allowances require mechanical review.

In 4,018 regular rays across 3.20 ≤ |η| ≤ 3.60, F0 misses EM sampling on
3,332 rays. F2 saves about 704 kg per end but misses on 2,548. F1 and F3
both have zero misses in that sample. F3 requires a new vessel and removes
up to 21.88 radiation lengths of existing ECAL sampling. F1 moves the
full collar 450 mm upstream, preserves the ECAL vessel and introduces
additional upstream material. At |η| = 5 the core still samples rays
that miss the translated collar.

## Implementation boundary and validation

Produce separate opt-in F1 and F0 compacts from the same sources. Preserve
finite sensors, material compositions, sensitive volumes and readout
semantics. Resolve the standalone FCAL system 10 collision with the ECAL
barrel in an explicit prototype-only identifier map. Use a common low
eight-bit system field and an unused system 15 for the forward package,
retaining side, component, sector, ring, population and fibre index.
Document the reversible mapping. Verify native placements, navigation,
material and cell identities against independent controls before transport.

The [service interventions](../validation/service-sector/ports.md) remain
open. Do not place conflicting ECAL takeoffs through an intact cryostat or
add a second copy of existing HCAL cooling branches. Account for omitted
hardware explicitly. The [forward machine interface](../validation/e600-forward/interfaces.md)
still needs the downstream pipe, shielding, frame, access and tolerance
budgets. The aligned seam at φ = 90° misses both forward matrices. Keep
this adverse probe and test energy sharing, losses and seam response
before any baseline or physics acceptance. A failed integrated check
reopens the affected interface. Human reviewers retain adoption authority.
