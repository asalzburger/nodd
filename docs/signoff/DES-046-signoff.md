# DES-046 — Human sign-off record for the HCAL Barrel bends

**Pending human review.** The user selected the working baseline on
2026-12-18. This record contains no approval. Final sign-off authority
belongs to `asalzburger-review` under [ADR-002](../decisions/ADR-002-review-and-signoff-policy.md).

## Review target

- [DES-046](../design/DES-046-hcal-sector-edge-coverage.md) and [ADR-014](../decisions/ADR-014-hcal-barrel-bends.md)
- Proposed revision [80b621dc7e47440a0fa28bfcabd76df250e9d27f](https://github.com/asalzburger/nodd/commit/80b621dc7e47440a0fa28bfcabd76df250e9d27f)
- Scope limited to the local steps at both HCAL Barrel bends in the combined E/600 F1 working prototype for LAYOUT-002.
- [Selection and compact hashes](../../detector/config/combined-calorimeter-baseline.json) · [Full R–Z](../layouts/figures/LAYOUT-002-ADR014-rz.svg) · [Named input](../layouts/LAYOUT-002-ADR014.json)
- [ADR-013 parent](../decisions/ADR-013-combined-calorimeter-baseline.md) · [Implementation PR #173](https://github.com/asalzburger/nodd/pull/173)

## Review questions

1. Are the two local step sequences and the 2200 mm change beside the straight service run acceptable for the next combined prototype studies?
2. Does retaining all existing addresses justify the additional 31.12 t, 768 carriers and 38,784 channels? Identify any conditions on loading, support and readout.
3. Is the nominal service allocation adequate for further studies? At the earliest turn the outer collector has 20.00 mm clearance to the jacket, with no surplus over the design allowance. Confirm the required engineering work on cable radii, ports, tolerances and extraction.
4. Which conditions must precede transport and reconstruction studies? The 98 exact-boundary differences in ECAL sampling remain open. The previous Geant4 pilot used different geometry.

No production release, engineering certification, integrated detector
approval or shower-performance claim is requested. The comparative case
that shortens the first long layers is outside the selection.

## Human review record

- Reviewer name:
- Role and relevant expertise:
- Exact reviewed full commit SHA:
- Review date (YYYY-MM-DD):
- Outcome:
- Conditions and required follow-up:
- Unresolved reservations:
- Approval evidence (immutable review link):

## Conditions and disposition

- Evidence resolving conditions:
- Human confirmation of resolution:
- Authorized implementation scope:

## Traceability

- [Native checks and path comparison](../validation/hcal-gradual/README.md) · [Receipts](../validation/hcal-gradual/results.json) · [Reproduction](../validation/hcal-gradual/reproduce.md)
- Separate human acceptance evidence, if applicable:
- Superseding design or decision, if any:

Preserve this record for its exact revision. A changed design requires a
new review. Merging the PR does not confer sign-off.
