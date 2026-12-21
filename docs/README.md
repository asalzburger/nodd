# Agentic (Re-)design of the Open Data Detector (ODD)

This project aims at re-designing and re-implementing the ODD with a close-to-realism layout.
We use the existing technical design reports and technical information of the current ATLAS/CMS detectors (and their HL-LHC upgrade versions) to guide a quasi-realistic re-implementation of the ODD.

The workplace is fully agentic-driven, with a human expert sign-off chain attached, all handled via GitHub.

The ODD general design features are a guideline, but can be overhauled if well supported arguments are given.

## Current phase

**Active work: stage B — full-detector architecture, with stage C pixel-module design drafting in parallel.** The user closed stage A for progression on 2026-09-16, relying on ODD/ColliderML evidence; see the [plan](DEVELOPMENT_PLAN.md). Outstanding governance and design sign-off requirements remain applicable before production changes. The repository is the canonical record; see [repository instructions](../AGENTS.md) and [project scope](../PROJECT.md).

The documents below establish proposals and recording formats. Their presence does not constitute human approval or completion of M0.

## Index

- [Joint 50 GeV shower response at service routes and calorimeter seams](validation/joint-showers/README.md)
- [Joint material budget, service concentrations and sensitive crossings](validation/joint-material/README.md)
- [Joint tracker and calorimeter Geant4 pilot, event displays and storage use](validation/joint-transport/README.md)
- [Tracker and calorimeter prototype, end views and selected control](layouts/LAYOUT-002-tracker-3t-lar.md)

- [DES-035: HCAL hadron-collider technology, realism gaps and staged prototype plan](design/DES-035-hcal-realism-and-prototype-plan.md)
- [DES-036: common HCAL readout board and shared-carrier prototype](design/DES-036-hcal-common-readout-module.md)
- [Magnetic options: two-page team evaluation and six one-page proposals](design/DES-004-options-summary.md)

- [DES-004: magnetic candidates and first research increment](design/DES-004-magnetic-configurations.md)
- [Magnetic research protocol](MAGNET_RESEARCH_PLAN.md)
- [DES-007: short-strip sensors, reusable modules and endcap ring comparison](design/DES-007-short-strip-modules.md)

- [Full-detector development plan and TDR programme](DEVELOPMENT_PLAN.md)
- [DES-001: reusable RD53i module-only proposals and material tables, alternatives and drawings](design/DES-001-rd53-pixel-modules.md)
- [DES-001: three-page reviewer brief (PDF, recommendation and material summary)](design/DES-001-review-summary.md)
- [TRK-SE03: pyacts module and Gen-3 binding assessment](validation/TRK-SE03-pyacts-bindings.md)
- [TDR chapter and subsection outline with evidence coverage](publication/TDR-outline.md)
- [Publication plan, priorities and review gates](publication/publication-plan.md)
- [DES-008: stereo long-strip sandwiches, ring layouts and mounting/cooling constraints](design/DES-008-long-strip-modules.md)
- [DES-005: whole-tracker design, work packages and staged performance studies](design/DES-005-tracker-system-plan.md)
- [DES-006: first tracker placement proposals, two-page briefs and prototype evidence](design/DES-006-first-tracker-layouts.md)
- [DES-003: global envelope proposal, r–z drawing and review questions](design/DES-003-global-envelopes.md)
- [Second envelope review: 3 T space budget and baseline closure](design/DES-003-review-2.md)
- [First envelope review: responses and open decisions](design/DES-003-review-1.md)
- [Validation study catalogue](validation/DES-003-study-catalogue.md)
- [Envelope study tool and reproduction commands](../tools/envelope_study/README.md)
- [Project tracking and review dashboard plan](DASHBOARD_PLAN.md)
- [Token usage dashboard and GitHub Pages deployment](../tools/token_usage/README.md)
- [Dashboard publication target](https://asalzburger.github.io/nodd/) — published after the deployment chore PR is merged
- [Project tracking register and update workflow](../project/README.md)
- [ODD realism assessment](validation/ODD-realism-assessment.md)

- [Realism charter](charter/REALISM_CHARTER.md)
- [Design proposal template](design/TEMPLATE.md)
- [Architecture decision process and register](decisions/README.md)
- [Human sign-off template](signoff/TEMPLATE.md)
- [M0 baseline specification](validation/M0-baseline-specification.md)
- [Validation report template](validation/REPORT_TEMPLATE.md)
- [Project session journal](../logs/README.md)

The [source catalogue](../reference/README.md) records acquisitions and verification
state in `reference/manifest.yaml`. Reading guides cover the initial tracker,
readout and whole-detector papers; DES-003 adds selected calorimeter/muon TDR
passages and PDG evidence. Identity verification or selected-page reading does
not imply a complete document review. Normative claims require precise locators.

## Design lifecycle

`DRAFT -> TECHNICAL REVIEW -> EXPERT REVIEW -> SIGNED OFF -> IMPLEMENTED -> VALIDATED -> ACCEPTED`

Only identified humans may authorize sign-off and acceptance. Approval records must identify the exact reviewed revision and link to approval evidence. A merge alone is not sign-off. Production implementation normally follows design approval in a separate pull request.

## Open M0 decisions

- [ADR-001: upstream baseline](decisions/ADR-001-upstream-baseline.md): repository, revision, import strategy, and licensing.
- [ADR-002: review and sign-off](decisions/ADR-002-review-and-signoff-policy.md): reviewer assignments, minimum reviews, and enforcement.
- [ADR-003: validation and artifacts](decisions/ADR-003-validation-and-artifact-policy.md): gates, tolerances, supported tools, and artifact storage.
- [ADR-004: session logging](decisions/ADR-004-session-logging-and-traceability.md): curated records, accounting, and Git traceability. Infrastructure implementation was explicitly requested by the user.

- [ADR-005: reference reading](decisions/ADR-005-reference-reading-pilot.md): local extraction caches and source reading maps.

The registered ADRs remain drafts. Their proposals do not override existing repository instructions.

## M0 completion evidence

Track completion with linked issues, reviews, and immutable evidence. Required work includes an approved operating model, public source catalogue, pinned upstream baseline, reproducible characterization tools and CI, a reviewed baseline report, repository review protections, and a reproducible baseline tag. None is implied complete by these templates.

- [DES038 — Endcap HCAL from the common readout module](design/DES-038-hcal-endcap-common-module.md) — DRAFT regional proposal; common-module working basis, no production integration.
- [DES037 — Barrel HCAL from the common readout module](design/DES-037-hcal-barrel-common-module.md) — DRAFT regional proposal; common-module working basis, no production integration.
