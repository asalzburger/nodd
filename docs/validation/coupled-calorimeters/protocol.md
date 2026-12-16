# Coupled ECAL–HCAL comparison criteria and pilot protocol

**DRAFT / PROTOTYPE · 2026-12-16 · MAPS-PHYSVAL · DES-032/033 and DES-045/046**

Input revision: `7221ea21b2c928ea45f8720045b4397e2154e8f4`. This note turns
Step 1 of the [joint development plan](../../design/inputs/DES-032-reduced-gap-development-plan.md)
into proposed comparisons, map checks and a pilot sequence. Numerical physics
acceptance limits and human reviewers remain unassigned. It records no new
native construction, material scan, shower result or design approval.

## Comparison identities

Use **A–E in the plan's table order**. Dimensions are recorded project-model
inputs or proposed study choices, not engineering minimum clearances. All z
coordinates below are absolute values in mm; the opposite end must use
its actual proper transform. Each HCAL endcap retains 2590 mm axial depth,
60 steel plates and the existing local sampling hardware in the initial study.

| Pair | ECAL warm gap | ECAL warm endcap | HCAL barrel half-length | HCAL endcap | HCAL axial rows | HCAL length saved, both ends |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A — reference dimensions | 1000 | 5100–6260 | 6260 | 6760–9350 | 47 | 0 |
| B — ECAL translation control | 400 | 4500–5660 | 6260 | 6760–9350 | 47 | 0 |
| C — intermediate HCAL | 400 | 4500–5660 | 6000 | 6500–9090 | 45 | 520 |
| D — intermediate pair | 660 | 4760–5920 | 6000 | 6500–9090 | 45 | 520 |
| E — first compact pair | 400 | 4500–5660 | 5740 | 6240–8830 | 43 | 1040 |

B−A isolates the ECAL displacement in the same HCAL geometry. C−B and E−C
measure further HCAL shortening, translation and whole-row repacking together;
they do not isolate one of those operations. D−C changes ECAL position at fixed
HCAL. The [HCAL packing model](../../../tools/hcal_response/model.py) governs
counts and poses; do not infer equal active inventory from equal plate count.

For every pair, keep two representation stages distinct: existing local solids
with external routes absent, and the connected service/support/port design.
The first is a controlled geometry comparison. Physical-layout ranking needs
comparable service fidelity on A and the candidates, with all remaining
differences inventoried. The [400 mm route record](../../design/inputs/DES-032-gap400-prototype.md)
contains empty spatial reservations, not installed material.

## Criteria to agree before confirmation

The proposed rule is to exclude infeasible pairs first, then compare the
survivors' regional performance, length, mass and complexity. Fill the open
limits below with identified human requirements before confirmatory production;
pilot results may inform a new frozen protocol but cannot supply their own
retrospective pass threshold.

| Requirement | Evidence / observable | Open limit and proposed decision rule |
| --- | --- | --- |
| Credible geometry and services | Exact solids, native overlaps/containment, counts/IDs, connected circuits, usable capacity, installation/removal, adverse motion and receiving handoffs | Agree physical tolerances, alignment/contraction/access envelopes and capacity/load requirements. A clash or unsupported critical route excludes an integrated claim. Numerical overlap tolerance is a separate check. |
| Angular coverage | Signed eta/global phi maps of finite ECAL and HCAL sensitive paths, layer crossings, passive depth and coincident weak regions | Agree required angular/vertex domain and minimum useful depth/response; count rays with absent coverage. A finite-grid minimum is not a continuous lower bound. |
| Electromagnetic performance | Fixed-energy electron/photon total bias, width and low-response probability, including displaced transitions and bulk controls | Agree allowed degradation versus A in each required region and any required improvement; evaluate simultaneous confidence where several regions jointly decide acceptance. |
| Hadronic performance | Pion ECAL/HCAL signal correlation, calibrated total response, tails, longitudinal development and escape/leakage | Agree total-response and tail margins, energies and leakage definition. HCAL signal recovery alone cannot establish preserved resolution. |
| Forward scope | Current ECAL/HCAL aperture handover with specified collar/FCAL, pipe and shielding representation | Agree target coverage and permitted omissions. A missing FCAL/collar cannot be credited as sensitive depth or inferred from historical interface figures. |
| Compactness and operating budgets | HCAL extent, total material/mass, channel counts, power/cooling, service and structural allowances | Confirm which budgets are hard limits and how to rank surviving tradeoffs. HCAL envelope saving is not necessarily full-detector length saving. |

For an allowed degradation margin, acceptance requires the relevant one-sided
confidence bound to remain within that margin; failure to detect a difference
does not demonstrate equivalence. A bound crossing the margin is **undecided**,
requiring more precision or a design change. Tail acceptance uses an upper
probability bound against a prospectively chosen limit, including when no
failure is observed. Confidence level, multiplicity treatment and margins remain
proposed requirements to freeze, not numbers supplied by this note.

## Independent references for the material maps

Use the same origin/direction definition for all five pairs. For a straight ray
from vertex v, the unit direction is
`u = (cos(phi)/cosh(eta), sin(phi)/cosh(eta), tanh(eta))` and the path is
`v + s*u`, with s in mm. Geometry maps do not include charged-particle curvature
or shower spread. For displaced vertices, use this full expression rather than
the origin-only relation `r = z/sinh(eta)`.

**INFERENCE — independently recomputed plate references.** At the origin and
global phi = 10 degrees, away from sector/quarter seams, intersect each steel
plate's finite interval with the barrel/endcap bounds. Inputs are 30 mm steel,
43 mm pitch, barrel front apothem 3130 mm, barrel usable half-length H−20 mm,
and endcap steel apothems 310/5690 mm from the
[pinned HCAL configuration](../../../tools/hcal_response/config.json).
The numbers below are physical HCAL steel path lengths in mm, not envelope
lengths, sensitive depth, radiation/interaction lengths or response predictions.

| Eta | A and B | C and D | E |
| ---: | ---: | ---: | ---: |
| 0 | 1827.767901 | 1827.767901 | 1827.767901 |
| 0.94 | 2651.572534 | 2412.490138 | 2193.963808 |
| 1.30 | 2779.826350 | 2569.154409 | 2358.504295 |
| 4.00 | 515.964529 | 333.842379 | 151.720230 |
| 5.00 | 0 | 0 | 0 |

At eta = 0.94, E splits into 2157.211553 mm barrel and 36.752255 mm endcap
steel. Positive steel crossings number 59/0 barrel/endcap plates for A/B,
54/0 for C/D and 48/1 for E. At eta = 4 they number 0/18, 0/12 and 0/6.
These counts mean any positive steel intersection; they are not fully traversed
plates or active-layer counts. The eta = 0 check has 60 barrel plates and no
endcap; handle it without division by zero. These independent interval
calculations reproduce the selected direction of the
[earlier screen](../../design/inputs/DES-046-axial-compaction-screen.md),
without importing its `steel_path` function. The [scan receipt](results.json) and [reproduction notes](reproduce.md) document the native checks through η = 4.

Apply the following map checks before using a weak region to select pilots:

- With identical local-material representation, ECAL maps for B/C/E must match;
  HCAL maps for A/B and C/D must match. Violations need an explained source or
  representation difference. Connected shared routes may deliberately break
  these identities and must be recorded separately.
- Compare proper transformed negative-side rays and world poses. Do not assume
  16-fold response symmetry from HCAL angular addresses: endcap quarter/carrier
  packing has fourfold structure. Inspect full global phi, both eta signs and
  actual service sectors. Keep exact seam probes separate from nearby finite
  rays; their numerical offsets are not physical tolerance allowances.
- Compare material and sensitive-path values with native geometry at bulk,
  transition, aperture and seam-neighbour rays. Refine around discontinuities
  and report grid edges, finite sampling, resolution and remaining omissions.
  Do not smooth over or average away narrow pointing cracks.
- Report separate sampling, wall/support, service and upstream contributions.
  Integrate `ds/X0` and `ds/lambda` using each material's actual properties; a pure-iron conversion
  of the table above is only a separate elemental estimate. Do not populate an
  empty route envelope with unexplained material, double count intersections,
  or equate passive absorber depth with active response.
- In ECAL+HCAL-only maps, explicitly label missing forward hardware. At eta = 5
  the reference HCAL steel paths are zero; an absent FCAL is an omission in
  that configuration, not evidence of an installed detector's coverage.

## Proposed pilot and confirmation sequence

1. **Freeze source identities and map interpretation.** Bind A–E to source,
   configuration, generated compact/material, cell-map and environment hashes.
   Audit construction and ray checks first. Name explicitly modelled, effective
   and absent services and neighbours. Historical
   [ECAL](../lar-restored/README.md) and [HCAL](../hcal50-edge/README.md)
   response results remain attached to their original standalone configurations.

2. **Pilot common global directions.** Proposed initial fixed total energies
   are 10, 50 and 80 GeV for electrons, photons and negative pions: study fixtures
   spanning the retained ECAL range and its 50 GeV hadron comparison, not new
   performance requirements. Use the same primary records for every pair.
   Include bulk controls, the HCAL transition around eta = 0.94, the prior ECAL
   shoulder at absolute eta = 1.5–1.8, and every additional weak region exposed
   by the new maps. Refine global eta/phi around each layout's boundaries while
   retaining one common comparison grid. Scan exact seams separately from
   nearby finite-width populations and include ordinary/utility sectors.

3. **Test scope and adverse configurations.** Start with an ECAL+HCAL, B=0
   attribution comparison. Repeat relevant rays/showers with connected service
   material and adverse material/route hypotheses. Nominal origin rays must be
   supplemented by both signs of axial vertex displacement, transverse vertex
   offsets, relative detector misalignment and contraction/access states where
   applicable. Magnitudes come from the agreed machine/mechanical envelope;
   they remain open and must not be inferred from numerical seam offsets.
   Include tracker, pipe, solenoid material and a verified field in a separately
   identified installed-detector stage. Cover the intended forward range with
   an agreed collar/FCAL solution or state the restricted scope; the
   [historical forward dossier](../../design/inputs/DES-039-fcal-layout-interfaces.md)
   supplies obligations, not current reduced-gap clearance or containment proof.

4. **Score both calorimeters per event.** Preserve separate LAr and scintillator
   signals, their covariance and longitudinal profiles. Measure means, widths,
   zero/low-response probabilities and escape/leakage through a defined assembly
   boundary. Keep rest-mass/invisible nuclear losses distinct from scored
   escaped kinetic energy. Raw GeV deposits in the two media have different
   sampling fractions and must not be summed as a reconstructed beam energy.
   Use one declared reconstruction family with independently trained,
   geometry-specific calibrations and evaluate them on held-out events; record both attribution
   and supported calibrated operation. Truth-based direction correction, if
   used, remains an idealised diagnostic. Freeze and propagate calibration
   uncertainty; never recenter evaluation data.

5. **Size and freeze confirmation.** Use pilot variability and the agreed
   regional margins to choose statistics and bins before confirmation. The
   retained common 10k primary input may aid continuity; uniform 10k samples
   alone need not resolve narrow service cracks or rare tails. Separate
   optimisation/pilot, training and final confirmation cohorts, using recorded
   disjoint sample/seed identities. Confirm the selected pair on independent
   data rather than selecting and certifying it on the same fluctuations.
   Preserve all primaries, zeros, tails and histogram flows. Use paired
   whole-primary comparisons and covariance where the input design supports
   them; matching primaries does not make different-geometry showers identical.
   Propagate calibration refits, use simultaneous inference for joint regional
   decisions, and report binomial bounds for unseen failures.

6. **Close numerical and interpretation checks.** At difficult transition,
   service and aperture points, test production cuts and active-step policy;
   compare material/support hypotheses and relevant hadronic-model uncertainty
   before assigning a final systematic budget. Repeat serial/worker and full
   accepted-step → native-cell → saved-hit closure, including the historical
   midpoint cell-assignment loss documented in the
   [older gap study](../lar-gap10k/README.md). Fix scoring separately or bound
   its impact with explicit controls. Extend to jet/missing-transverse-momentum
   tests if the intended application or local losses require them. Report raw
   deposition, idealised calibration and full detector response as distinct
   claims; digitisation, noise and time response need their own model evidence.

The outcome of this package is a shortlist and a prospectively frozen follow-up
protocol, not selection of E or approval of 400 mm. Missing physical limits,
native connected geometry, forward closure and combined shower evidence remain
explicit decisions/work packages for the project lead and named reviewers.
