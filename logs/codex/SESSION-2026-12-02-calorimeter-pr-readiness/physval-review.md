# CALREADY-20261202-PhysVal

Read-only scientific merge-readiness assessment, 2026-12-02. Explicit fallback PhysVal mandate; no native profile-loading claim and no human approval.

Exact reviewed heads: PR152 `077696b4da7556a31ad02d656dfa3c0141b07543`; PR154 `adf5e6ceee27bffd0f30ddbc3cec2ed0377652d0`; PR155 `a916bae18d5460a7c42dcfa0c0faccf33ac62798`; PR156 `b91b1d7969b94cccb4e0516e1c84246f4d2e2cd0`; PR157 `2b4b0c1661f9cab6eb08363116f334dd58a6c06f`.

Outcome: no material scientific merge blocker found for these isolated prototype/evidence deliverables. This does not authorize design sign-off, engineering acceptance, or full-detector integration.

Primary evidence examined at its pinned head: each relevant validation README/summary; PR154 protocol, population guards, source, direction and RNG controls, retained independent reviews; DES045/DES046 and ADR003; PR155 native/transport records; PR156 transverse-section provenance; PR157 geometry/native/direction/calibration/controls, fixed/angular summaries, source/render separation and statistical implementation. Working-tree modifications in the coordinator checkout were excluded as evidence.

## Actual checks

Using temporary exact Git-blob extractions under `/private/tmp/nodd-caloready-physval/`, Python3.14.6 and NumPy2.5.1:

- PR152: `python3 -B -m unittest discover -s software/analysis/lar_response -p test_raw_angular.py -v` (3 pass) and `-p test_compare.py` (5 pass).
- PR154: `python3 -B -m unittest discover -s software/analysis/lar_response -p 'test_central_*.py' -v` (9 pass).
- PR155: `python3 -B -m unittest discover -s software/analysis/hcal_response -p test_analyze.py -v` (4 pass).
- PR157: the same HCAL command at PR157 (7 pass).
- Independent aggregate checks in `check_aggregates.py` all pass; compact results retained in `aggregate-checks.json`. Recombined all angular-bin populations/moments; checked retained zero counts and histogram closure; checked 6 covariance matrices for shape/finiteness/symmetry/PSD within floating precision; checked fixed-point scale algebra, held-out means, effective f and contrasts. PR152 eta bin records and edges exactly equal the original full-phi revision `3f270c4fc14b2689ebe5bbf67c1c474fc15f3993` (new explicit population metadata is additional). PR156 inherited HCAL transport/statistical artifacts are byte-identical to PR155; its README only adds the new drawing link.
- Source-hash checks pass: PR152 analysis/helper and two frozen summaries (4); PR154 analysis/helper/protocol (3); PR157 geometry-source manifest (12); PR156 drawing/geometry source references (14).
- Complete PR157 analysis AST excluding only `comparison_plot` and `fixed_plot` exactly equals statistical freeze `7059bf6c1ffb673e020eb96d16f51006190c64a7`; no statistical or top-level statement drift.
- Artifact hashes match retained render manifests: PR152 3; PR154 6; PR155 15; PR157 angular18/fixed3, total45.

Independent compact arithmetic confirms PR155 width24.028696% (4 zeros); PR157 angular17.240555% (3 zeros); PR154 LAr/SiW corrected SD2.694143%/3.219290%; PR157 fixed corrected SD9.636377% versus CV9.642584%; mass delta131.528051tonnes and heat rise22.523553%.

## Interpretation and retained limitations

PR152 widths marginalize10–80GeV and angular variation; they are not fixed-energy intrinsic/reconstructed resolution. Repeated phi margins reuse the central bins. The common SiW folding phase is correctly not called a LAr symmetry. PR154/157 fitted f is direction/energy-specific effective visible response, not a separately scored material sampling fraction; scalar correction changes SD/Etrue while CV stays invariant. Independent calibration is resampled as a common refitted scale and does not recenter held-out evaluation. PR154 transparently retains one within-evaluation internal-seed repeat and its explicitly post-hoc first-order sensitivity. PR155/157 bootstrap intervals exclude physics/geometry/engineering systematics. HCAL seam cracks, field/upstream material omissions, uncertain support/routing and increased material/heat remain disclosed. All designs remain DRAFT/PROTOTYPE; these are mergeable prototype studies, not production acceptance.

The PR155 historical native receipt records dirty source at `464dab316ac7d27d0c0f79ac89f6eb8960a703ca`; its exact library/auditor/compact hashes and later guarded-export equivalence remain distinct evidence, rather than a clean-head native execution claim. No event-level/native transport/readback/overlap rerun or plot rerender was performed. The retained aggregates can verify population/moment/scale consistency and replay plots, but cannot independently reconstruct the original event-level bootstrap intervals or establish native transport correctness. Prior independent native/results reviews are reviewed records, not checks rerun in this pass. The current numeric environment differs from the original NumPy2.5.4/Matplotlib3.11.2 plotting environment. No repository or remote files changed; only temporary review artifacts were written.
