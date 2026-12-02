FCAL-PhysVal-gates-20261202 — prospective follow-up

Reviewed exact revision: d70a48ec08fec689c0c9ee129e787c5d3a00d21a.
Role: independent PhysVal mandate supplied explicitly by coordinator; no native profile-loading claim. Root authored the reviewed implementation. Read-only repository; no repository files changed. Governing DES-039 and ADR-010 remain DRAFT/PROTOTYPE; no human acceptance or sign-off.

Recommendation: no remaining scientific-method or analysis-guard blocker to beginning the declared shower production, conditional on the independent geometry/direction gates and corrected 24-event serial/twelve-worker controls passing against the same frozen sources/libraries/protocol. This recommendation does not validate unproduced results or supersede those native gates. Production/results must still be reviewed at their final exact revision.

The five prior findings are addressed:

1. Frozen experiment/provenance binding: analyze.py:162-215,219-236,298-331 parses protocol.json, enforces role/species/PDG/event counts, total energy/mass, exact sample-manifest digest, matching geometry identity, angular distribution/input seed, fixed coordinates, transport seed/threads/cuts/step/physics list/skip, observed worker count/population, and common current source/library hashes. The native auditor at transport.py:281-327 independently enforces actual field/step/cuts/process/neutron-policy evidence before issuing PASS. The old two-event MD-protocol native receipt is rejected by the production loader.

2. Nonfinite truth: analyze.py:239 explicitly rejects NaN/Inf energy/eta/phi before tolerance comparisons; angular bounds and fixed coordinates follow. Full-loader synthetic mutations confirmed rejection.

3. Mandatory physical populations: analyze.py:244-252 requires finite/nonnegative raw sums, matching signal alias, both L/S and positive/negative side dictionaries, energy closure, and integer actual internal event seeds. Full-loader synthetic missing/negative/nonfinite/nonclosing population mutations confirmed rejection. Zero/tail events remain included.

4. Actual seed evidence: analyze.py:262-279 reports begin/end repeats and all cross-cohort end-seed intersections without deleting events, and sets REVIEW_REQUIRED on observed end-seed repeats/sharing. The report explicitly limits getSeed observations: they do not establish complete random-state independence. Distinct declared transport seeds are enforced. Any REVIEW_REQUIRED production result needs scientific qualification of nominal IID bootstrap inference before final performance claims; writing diagnostic summaries under that flag is not acceptance.

5. Prospective cut statistics: protocol.md:48-56 and protocol.json controls.range_cut freeze paired lower-minus-baseline mean S, relative mean change and SD/mean difference, 1000 whole-primary bootstrap draws, seed13001302 with pion+100, pointwise95% intervals. analyze.py:282-295,320-326 implements matched-ID resampling and retains zeros/tails. This remains a limited fixed-point numerical sensitivity study, without global convergence or an invented acceptance threshold.

One nonblocking schema clarification: deterministic fixed illumination manifests intentionally record input_seed=null (transport.py:169), while protocol.json contains fixed input_seed numbers. The coordinator agrees those numbers are reserved/inactive illumination metadata. The actual transport seeds distinguish shower streams. Preserve the frozen JSON and explain this in reproduction documentation; there is no scientific dependence on an unused fixed-coordinate input seed.

Actual checks:

- Extracted all five assigned input blobs via git show at the exact reviewed revision. SHA256 values match the prepared assignment; identities retained in pinned-sha256.json. Also inspected exact pinned transport.py to understand the auditor-to-analysis policy chain.
- Existing interpreter /Users/salzburg/Documents/work/installed/acts-nodd/pyvenv/bin/python, Python3.14.5 / NumPy2.5.4. No dependency installation, environment changes, native transport, remote calls or delegation.
- Ran all 12 pinned unit tests: PASS (0.074s reported by unittest).
- Independent synthetic angular reconstruction: 3000 complete primaries, all30bins checked with stdlib statistics, histograms/population sums close; 60x60 covariance symmetric and positive semidefinite (minimum eigenvalue1.2666026218451469e-08).
- Independent fixed reconstruction: all9metric confidence intervals and complete covariance reproduced over150two-sample bootstrap draws. Held-out mean1.6533333333333333 is not recentered; raw/scaled CV agree.
- Independent paired-cut reconstruction: all3statistic confidence intervals reproduced over100matched primary resamples, including zero and extreme-tail observations.
- Old native transport-probe4-run rejected as angular production with 'Wrong sample role/species/PDG' and as200eventcut control with 'Wrong frozen protocol'. We only read these existing outputs; did not rerun or certify native readback.
- Full-loader synthetic valid10000row fixture accepted; all9adverse mutations rejected: NaNenergy, NaNeta, Infphi, missingL/S, negativeL/S, nonclosingL/S, missing side, nonfinite side, missing actual seed. These are constructed guard fixtures, not detector observations.

Commands:
/Users/salzburg/Documents/work/installed/acts-nodd/pyvenv/bin/python -B -m unittest -v test_analyze.py
  cwd=/private/tmp/fcal-physval-gates-20261202/software/analysis/fcal_response
/Users/salzburg/Documents/work/installed/acts-nodd/pyvenv/bin/python -B /private/tmp/fcal-physval-gates-20261202/check_independent.py

Evidence retained only under /private/tmp/fcal-physval-gates-20261202: exact extracted sources, pinned-sha256.json, check_independent.py, independent-checks.json, synthetic loader/library fixtures and this review.md. No actual token counters were exposed; no counts estimated.

Dirty content at review start: only untracked docs/validation/fcal50/run-study.py and curated session-log files/directories. They were not substituted for pinned input evidence or reviewed as part of this exact assignment. Coordinator separately reported an orchestration error: initial serial/MT manifests were independently prepared, creating differing timestamps/digests despite equal primaries; strict compare refused them. Those failed attempts are preserved and the corrected shared-manifest v2 controls are pending outside this review. No gate relaxation is recommended.

Limits: raw sampling-quartz deposited-energy observables only, no Cherenkov photon/optical/electronics prediction or reconstructed detector resolution. Angular pooling/full-phi/no-fold/zero-tail treatment, independent calibration resampling, unchanged scalar CV and held-out non-recentering remain scientifically appropriate within that scope. Fifteen phi bins cannot establish narrow-clamshell-joint efficiency. No current combined-detector fit, containment, machine-interface, full random-state independence, model-systematic completeness or human acceptance claim. No remaining source correction requested by this bounded prospective review.
