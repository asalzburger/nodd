# FCAL-PhysVal-protocol-20261202

Read-only independent prospective assessment, 2026-12-02.
Examined source: `3111d113f2139843c9b6ba46ac6915f893bcfc73`.
No repository files, dependencies, native geometry, events or remote metadata changed.
Explicit PhysVal role instructions were supplied; native profile loading is not claimed.

## Conclusion

The physical scope and statistical definitions are sound for an isolated **raw quartz energy-deposition diagnostic** with50GeV total-energy electrons and negative pions. The angular bootstrap resamples whole primaries jointly across both projections; the fixed bootstrap independently resamples calibration and evaluation, refits the common scale, retains the held-out mean and preserves CV under scalar scaling. No fundamental method blocker was found.

Before final production inference, strengthen the implementation's contract/provenance gates and finite-truth checks below. Geometry construction and numerical pilot controls can proceed while these guards are repaired. A final assessment must examine the eventual frozen transport/analysis revision and results; this prospective assessment does not certify native transport or engineering acceptance.

## Actionable findings

1. **P1 — the frozen machine-readable contract is not enforced by analysis.** `software/analysis/fcal_response/analyze.py:161–226` hashes the supplied protocol without parsing it. It verifies only successful status, ledger/receipt digest links, hardcoded populations/PDG/50GeV/fixedpoint, a common expected-geometry fingerprint and three distinct initial seeds per species. It does not require the declared sample role, the exact contract seed per role/species, input/primaries identity, actual region-cut/step/thread/physics policy, matching library/source hashes, or protocol binding across all six runs. Distinct seeds alone cannot establish the intended frozen cohorts. A synthetic control-role receipt with wrong cut/step/thread/seed and omitted protocol/library/geometry fields passes `load_run` as validation when its generic digest links are intact. This is a guard test, not a claim that real transport has run incorrectly. Parse the actual protocolJSON, verify all expected manifest/run bindings, and require the mandatory readback provenance rather than permit null library/source identities. Derive and document analysis-seed offsets from the contract and reject a different bootstrap count/masterseed at the final inference CLI. The independently produced transport proof may provide these fields; analysis must consume/validate them.

2. **P2 — nonfinite fixed truth can pass tolerance comparisons.** At `analyze.py:175`, `abs(NaN-50)>tol` is false; fixed eta/phi comparisons at208 have the same failure mode. An independent synthetic fixture with NaN primary energy and eta passes `load_run`. Require finite primary energy, eta and phi explicitly before tolerance tests. Require the prescribed finite L/S and side records, including finite/nonnegative constituents and closure, rather than silently permitting absent population fields and publishing null population summaries (`181–183`, `214–215`). Actual native readback should independently enforce the same invariants.

3. **P2 — actual event-seed dependence is specified but not assessed here.** Protocol “Fixed direction” requires an audit of repeated internal event seeds and cross-cohort sharing, but analysis checks only distinct initial master seeds (`210–212`). Consume the readback's event seed evidence or explicitly compute within-cohort repeat groups and cross-calibration/evaluation sharing. Keep any repeats visible; if dependence occurs, qualify the nominal IID bootstrap and document an appropriate cluster/sensitivity analysis before precision claims. Do not discard or silently resimulate an unfavourable realization.

4. **Prospective completion — freeze numerical-control estimands.** The200event/species/cut,0.7/0.07mm controls and seeds are now explicit, but the comparison statistic and uncertainty should also be fixed before looking at results. A suitable bounded diagnostic is paired complete-primary mean raw-energy difference/relative change and raw-CV difference with95% bootstrap intervals, retaining all zeros/tails and checking actual per-event seed correspondence. No global cut convergence, tolerance certification, geometry selection or compensation/calibration choice should be inferred from this one-point control. This adds no production acceptance threshold.

## Scope and interpretation checks

- DES039/ADR010 explicitly retain an unsigned tungsten/quartz long/short-fibre proposal. Total core deposition is not detected Cherenkov light, optical capture, photoelectrons, SiPM response, compensation or reconstructed FCAL resolution. The protocol preserves this distinction correctly.
- L and S populations are overlapping longitudinal weightings, not independent EM/hadron compartments. Use distinct notation for total signal and the S fibre population. Separate f_e/f_pi are direction/energy-specific visible scales, not quartz volume fractions or material-only sampling fractions.
- UniformabsEta3.8–5/full-globalphi and both signs is a declared illumination choice, not a natural forward-particle spectrum. Fullphi without16-sector folding is appropriate for the square lattice and two physical clamshell seams. Fifteen24degreephi bins do not resolve0.4degree seam profiles. Seam markers/native adverse rays must not be presented as measured shower efficiency.
- The eta3.8 lower boundary intentionally includes some partial-depth annular paths; eta5 is close to the bore, so leakage/geometry variation belongs in the inclusive response. Do not remove those events or infer containment from nominal nuclear lengths.
- Fixedeta4.2/phi22.5degree is a geometry-only conditional point. CaloTech's supporting read-only report establishes favourable macro clearance and both-population crossings; all nine neighbourhood and mirrored-side native confirmations remain required. This is not a global shower optimum or an intrinsic all-angle resolution.
- Standard FTFP_BERT neutron tracking policies are explicitly retained/recorded rather than falsely claiming unlimited late-neutron transport. Actual worker region cuts and step/process policy are transport gates, not checked by this offline review.
- Historical LAYOUT002 body placement and omission of the optional collar/upstream detectors clearly limit this to a body benchmark. It grants no fit of FCAL into the latest restored LAr/HCAL or machine/services acceptance.
- Statistical intervals are pointwise and exclude physics/geometry/optics/systematic uncertainties. Undefined bootstrap estimates are retained as unavailable intervals and counted, rather than silently dropped.

## Actual independent checks

All source files were extracted directly with `git show` at the full assigned revision into `/private/tmp/fcal-physval-20261202/pinned/`; working-tree changes by the implementation agents were not treated as target evidence. The uncommitted CaloTech report was read separately as supporting material.

Environment: existing `/Users/salzburg/Documents/work/installed/acts-nodd/pyvenv/bin/python`, Python3.14.5, NumPy2.5.4. No packages installed or native imports/runs performed.

1. Pinned `test_analyze.py`: **8tests pass**.
2. Independent3000primary synthetic angular sample with zeros and an extreme tail: stdlib `statistics.mean/stdev` reproduces every one of30bin means/SDs; all histograms and both projection populations close. The60×60 joint covariance is finite/symmetric/PSD (minimum eigenvalue approximately1.27e-8).
3. Independent150draw two-sample bootstrap using stdlibscalarstatistics: all9metric percentile intervals and every covariance entry reproduce the implementation. The held-out mean remains1.653333 rather than being recentered; raw/scaled CVs agree.
4. Synthetic contract/finite-truth guard counterexamples reproduce findings1–2. These fixtures are not simulated physics or evidence about a production run.

Reproduction script: `check_independent.py`; compact outputs: `independent-checks.json`, both beside this report. No raw model reasoning, client archives or simulation payloads are retained.

## Remaining gates

Transport/factory implementation is being authored separately and was not reviewed at this source revision. Require clean native construction/overlaps, source/ray/ID equivalence, converted-Geant4 membership, every-positive-step→native→saved closure, complete saved truth/cell centres, serial/MT equality, prospective numerical controls, actual seed/policy audits and a final exact-result PhysVal assessment. This assignment makes no human sign-off or production/engineering acceptance decision.
