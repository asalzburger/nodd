# FCAL prototype: 50 GeV electron and pion deposition

DRAFT / PROTOTYPE, 2026-12-02. [PR162](https://github.com/asalzburger/nodd/pull/162),
TASK-FCAL50-RESPONSE; governing [DES039](../../design/DES-039-common-forward-calorimeter.md)
and [ADR010](../../decisions/ADR-010-common-forward-calorimeter.md).

This is the requested companion to the ECAL/HCAL benchmarks: native showers in
the unchanged tungsten/quartz common FCAL body, measuring **raw quartz deposited
energy**. It predicts no Cherenkov photons, optical collection, photoelectrons,
SiPM/electronics signal or reconstructed FCAL energy resolution. No geometry or
material was tuned. Historical body placement does not qualify the current
combined detector, services or machine interface; the optional EM collar and
other detectors are absent. Human design/engineering sign-off remains unchanged.

All six cohorts completed: **44,000 production events**, plus **896 successful
control events**. Per species:10,000 angular +2,000 independent calibration
+10,000 held-out validation, all at 50 GeV **total** primary energy. Native and
persisted audits retain every primary, zero and tail, every physical fibre ID,
and independent step/native/saved closure. Raw events and bulky logs stay local
and ignored. The [prospective protocol](protocol.md), [JSON contract](protocol.json),
[exact reproduction recipe](reproduce.md), [compact statistics](summary.json)
and [selected run receipts](controls/runs.json) retain the evidence.

## Fixed-direction response

The geometry-only reference was frozen before showers at eta = 4.2, phi = 22.5 degrees
on the positive side. Its central primary path crosses both L/S populations;
all nine +/-1.5 mm front-plane offsets retain both populations and full annular
depth. This conditional point does not represent all angles.

S is quartz deposition in GeV, R=S/50 GeV, f=mean_cal(R), and T=R/f. Calibration
and evaluation use different predeclared transport seeds. The table's brackets
are pointwise 95% two-sample bootstrap intervals, 1,000 draws, refitting the shared
scale per draw. Evaluation is never recentered. f is an effective direction/
energy-specific visible fraction, not a material sampling or quartz volume
fraction. Scalar scaling preserves SD/mean exactly.

| Particle | Mean S [GeV] | SD S [GeV] | SD/mean [%],95% interval | f [%],95% interval | Held-out mean T,95% interval | SD T,95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Electron | 0.0718653 | 0.00631715 | 8.79027 [8.64555, 8.92878] | 0.14368 [0.143117, 0.144233] | 1.00035 [0.996147, 1.00456] | 0.0879337 [0.086391, 0.0894054] |
| Negative pion | 0.199001 | 0.045801 | 23.0155 [22.6528, 23.385] | 0.400644 [0.396807, 0.40458] | 0.993403 [0.982897, 1.00417] | 0.228637 [0.224638, 0.232667] |

![Fixed-direction raw and scaled distributions](figures/fixed-direction-response.png)

[PDF](figures/fixed-direction-response.pdf) / [SVG](figures/fixed-direction-response.svg).
Each row contains 10,000 held-out events; raw, beam-fraction and calibrated
histograms keep the entire population. Calibration uncertainty is included in
the parameter intervals, while histograms show the nominal calibration scale.

![Scaled response comparison](figures/scaled-response-comparison.png)

[PDF](figures/scaled-response-comparison.pdf) / [SVG](figures/scaled-response-comparison.svg).
Separate species scales illustrate deposited-energy response shape; they do not
establish a common optical calibration, compensation or technology ranking.

## Angular response

Each species uses the same 10,000 generated directions: uniform |eta| = 3.8–5.0,
equal random signs, full global phi. Fifteen bins per projection; no folding.
The 15 |eta| plus 15 phi mean/CV estimates retain joint 60-variable event-bootstrap
covariance. Displayed bands are pointwise 95% intervals, not simultaneous bands.
The inclusive widths below also contain angle-to-angle geometric variation.

| Particle | Mean S [GeV] | SD/mean [%] | Zero S events /10,000 | Positive / negative primaries |
| --- | ---: | ---: | ---: | ---: |
| Electron | 0.112251 | 55.9466 | 24 | 5020 / 4980 |
| Negative pion | 0.20363 | 22.7249 | 24 | 5020 / 4980 |

![Angular mean response and inclusive widths](figures/angular-response.png)

[PDF](figures/angular-response.pdf) / [SVG](figures/angular-response.svg).
FCAL uses the prescribed light-blue subsystem color; markers/line styles identify
species. Grey dotted lines mark +/-90 degree clamshell joints. The 24 degree phi
bins cannot resolve their 0.4 degree gaps, so these plots make no narrow-crack
efficiency claim. A [post-run descriptive check](controls/zero-seams.json) places all 24 zeros/species inside the known seams and none outside; it changes no event selection. At |eta| = 3.8 the primary annular path covers 1,161.64 of 1,200 mm
nominal axial depth; that lower-edge geometry is retained, not cut away.

## Numerical and statistical limits

Matched 200-event/species/cut controls compare the frozen 0.7 mm baseline with 0.07 mm.
They use paired primary-ID bootstrap resampling and the same initial seeds:

| Particle | Mean change [%],95% interval | Lower-minus-baseline CV [percentage points],95% interval |
| --- | ---: | ---: |
| Electron | 2.40362 [0.698388, 4.04889] | 0.883187 [-0.27709, 1.94613] |
| Negative pion | 3.92467 [1.22017, 6.99912] | -0.824613 [-3.42228, 1.56301] |

The measurable mean shifts are retained. This limited fixed-point comparison
does **not** establish numerical convergence or a global systematic error.
Production stays at the prospectively fixed baseline; statistical intervals omit
transport cuts/model/material, leakage, optical and detector systematics.
FTFP_BERT's actual default neutron tracking cutoff was 10,000 ns / 0 MeV, not an
unlimited late-neutron calculation. There is no added detector time window.

Observed internal-seed audit: **PASS; no observed end-seed repetition/sharing**. The compact summary retains within- and cross-cohort observations. Engine getSeed values are diagnostics, not a full random-state independence proof; no event was removed.

## Validation and provenance

The [native geometry gate](controls/native-geometry.json) passes all 48,648 fibre
IDs, exact source dimensions/transforms/constituents/masses, 40 finite source/native
rays and zero overlaps at 1e-5 mm. The [direction receipt](controls/direction.json)
binds the central L/S paths 14.4918002158 / 19.9995027541 mm and its neighbourhood.
Both 24-event serial/twelve-worker controls reproduce every saved fibreID, energy
and position bit. All production/control audits verify actual cuts, 5 mm active
charged-step cap, Birks 0, density 2.2 g/cm3, zero field and no optical production.
Seven geometry, ten transport and thirteen analysis tests pass.

Geometry/transport scientific sources and both libraries are hash-bound and
unchanged through cohorts; source metadata commits may differ. Geometry expected
hash c9629d6e78ef1fe721d3fdbd622365bfce78cec3590435b1fdf4a97c9f1d7279 derives
from reviewed d70a48ec. The exact shared-illumination check uses manifest-bound
generated directions, preserving exact equality despite mass-dependent saved
momentum reconstruction roundoff. The [environment](controls/environment.json)
records existing DD4hep 1.38 / Geant4 11.4.3 / ROOT 6.40.04 and NumPy 2.5.4 / Matplotlib 3.11.2;
no shared dependency installation/change occurred. The [render manifest](figures/render.json)
binds all 9 PNG/PDF/SVG exports; render-only replay is verified separately.

The [session journal](../../../logs/codex/SESSION-2026-12-02-fcal-energy-response.md)
retains assignments, independent prospective methods and software control
reviews, corrections, failed attempts, actual commands and observed accounting.
A batch handoff interrupted an initial electron-validation attempt; its full
partial output was retained and the entire cohort rerun with the identical input
and seed. Only complete audited cohorts enter results. No adverse event or
response selection was used. Independent final-results assessment is recorded
with its exact source revision in that journal.
