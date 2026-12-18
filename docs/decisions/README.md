# Architecture decisions

Use an ADR for cross-cutting or difficult-to-reverse decisions: upstream import strategy, coordinates, technology selection, coverage, effective-material policy, tool support, validation, or review policy. Component designs belong in [DES documents](../design/TEMPLATE.md).

## Creating and reviewing an ADR

1. Inspect this register, existing files, and open issues/PRs; allocate the next unused `ADR-NNN` ID.
2. Copy [TEMPLATE.md](TEMPLATE.md) to `ADR-NNN-short-name.md` and add it to this register.
3. State context, alternatives, proposed decision, consequences, evidence, and unresolved questions. Label substantive claims using the repository provenance categories.
4. Link the issue and assign human reviewers. Begin at `DRAFT` and track applicable review stages from [PROJECT.md](../../PROJECT.md).
5. Record human approval evidence for an exact revision before treating the proposal as governing implementation. AI cannot sign off or accept an ADR.

For policy-only ADRs, reviewers should explain which implementation and validation stages apply. Detailed minimum review requirements remain proposed in ADR-002.

## Supersession

Preserve historical decisions and evidence. A replacement ADR must link the prior decision, explain the change and consequences, and obtain human approval. After approval, maintain reciprocal supersession links; do not silently rewrite accepted policy.

## Register

| ID | Decision | Status | Human owner |
| --- | --- | --- | --- |
| [ADR-001](ADR-001-upstream-baseline.md) | Upstream baseline and import strategy | DRAFT | TBD |
| [ADR-002](ADR-002-review-and-signoff-policy.md) | Review and sign-off policy | DRAFT | TBD |
| [ADR-003](ADR-003-validation-and-artifact-policy.md) | Validation and artifact policy | DRAFT | TBD |
| [ADR-004](ADR-004-session-logging-and-traceability.md) | Session logging and project traceability | DRAFT | TBD |
| [ADR-005](ADR-005-reference-reading-pilot.md) | Reusable reference reading pilot | DRAFT | TBD |
| [ADR-006](ADR-006-global-envelope-and-field-hypotheses.md) | Global envelope and field hypotheses | DRAFT | TBD |
| [ADR-007](ADR-007-itkpix-pixel-baseline.md) | RD53i pixel-module baseline | DRAFT | TBD |
| [ADR-009](ADR-009-layout002-lar-calorimeter.md) | LAYOUT-002 LAr alternative, larger service/HCAL envelopes and later FCal | DRAFT / PROTOTYPE | TBD |

| [ADR-008](ADR-008-software-source-layout.md) | Project software source ownership | DRAFT | TBD |
| [ADR-010](ADR-010-common-forward-calorimeter.md) | Common forward calorimeter | DRAFT | TBD |
| [ADR-011](ADR-011-prototype-ecal-forward-aperture.md) | Restored ECAL aperture/carriers (historical branch alias ADR008) | DRAFT | TBD |
| [ADR-012](ADR-012-e600-f1-calorimeters.md) | E/600 with F1 for the combined calorimeter prototype | DRAFT / PROTOTYPE | TBD |
| [ADR-013](ADR-013-combined-calorimeter-baseline.md) | Parent HCAL Barrel and Endcap interface, refined by ADR-014 | DRAFT / PROTOTYPE | TBD |
| [ADR-014](ADR-014-hcal-barrel-bends.md) | Working baseline with local HCAL Barrel steps at both cable bends | DRAFT / PROTOTYPE | TBD |
