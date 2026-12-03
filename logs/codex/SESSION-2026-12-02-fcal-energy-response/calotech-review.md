# FCAL-CaloTech-20261202

Read-only technical assessment of `bfd0ed0e7e8a92fa7004458e5748574099b06888`.
No repository files changed. Temporary analytical evidence is beside this report.
No native/runtime/shower/optical execution or independent human approval is claimed.

## Conclusion

No technology/prototype blocker to the explicitly labelled **raw quartz energy-deposition diagnostic** with 50 GeV electrons and negative pions in the unchanged DES-039 common body. It must not be called an optical, photoelectron, SiPM or reconstructed FCAL resolution prediction. Freeze the direction and the missing numerical-control population/seed details before showers; reconcile actual transport time/cut policies before claiming absence of cuts.

## Concrete fixed-point recommendation

Use **eta = 4.2, phi = 22.5 degrees on the positive end**, selected now from source geometry, before any shower response. This is a representative sampled lattice phase with both fibre populations, not a global response optimum.

Source annular geometry has sampling front/back at z4870/6070 mm and radii55/270 mm. Maximizing the smaller front-inner/back-outer radial clearance alone gives eta=asinh((4870+6070)/(55+270))=4.209723635044211. Rounding to eta4.2 is a declared experiment choice, with front radius146.089769 mm, back radius182.087248 mm and minimum radial clearance87.912752 mm.

At eta4.2/phi22.5 degrees, the exact finite-ray implementation gives one L plus one S core crossing, quartz lengths14.491800/19.999503 mm (sum34.491303 mm); its complete sampling ray has1143.875656 mm tungsten,15.016270 mm buffer and7.156573 mm insertion-gap air. It gives11.595451 nuclear interaction lengths and326.759025 X0 in the input material-reference model. These are geometrical paths, not shower containment measurements.

For the pre-shower direction receipt, independently confirm the central ray and nine rays through front-plane offsets dx,dy in {-1.5,0,+1.5} mm, with new eta/phi computed by aiming from the IP through each offset point at z4870mm. This half-pitch neighborhood probes lattice phase. All nine analytical rays retain full1200mm sampling-envelope axial depth and BOTH L and S core crossings; total crossing counts range2–4, quartz length24.214918–61.258435 mm, and minimum radial clearance is85.467215 mm. Nine sampled points do not establish a continuous-neighborhood bound. ROOT/converted-Geant4 confirmation remains required.

Avoid phi0 as the nominal reference: the central primary ray sees no quartz even though it crosses the full tungsten annulus. Avoid phi45 degrees as a representative reference: it follows a strongly fibre-rich diagonal (nine L, zero S primary core crossings;179.471080mm quartz at eta4.2). Phi11.25 degrees likewise has two L and zero S central crossings. Shower secondaries can hit other populations, so these ray counts do not predict zero/nonzero event response.

## Angular coverage and seam controls

The body's full1200mm annular sampling-envelope range is abs(eta)=3.806333380062724 to5.176695096424128. The planned3.8–5.0 illumination is reasonable as the historical handover study, but its lowest edge is deliberately partial depth: at eta3.8 only1161.639852 of1200mm axial sampling lies within the annulus. At eta5, front radius65.630583mm leaves only10.630583mm to the inner sampling edge, so transverse shower leakage remains a physical diagnostic. Do not silently select these directions away.

Keep full global phi, with no16-sector folding. Readout sectors do not imply geometric16-fold symmetry. The two clamshell gaps at90/270 degrees are each0.4 degrees wide, while fifteen equal phi bins are24 degrees wide. Broad phi bins cannot resolve the seam shape. Retain seam-aligned native/ray adverse controls and report response mean/zero fraction beside width; optionally retain input-only fine seam diagnostics without removing events from the inclusive population. Native primary-ray zero material is not a proof of zero total shower response.

Negative-side Rx(pi) must preserve the exact source mapping; global phi maps to local -phi. Keep side controls instead of assuming equal event responses or silently reflecting angles in the reported global-phi projection.

## Response interpretation and numerical policies

* Use distinct names for total quartz energy and the short-fibre S population to avoid ambiguity. Keep E_q,L and E_q,S separately, plus their sum and covariance. L/S are overlapping depth weightings, not separate EM and hadronic calorimeters. The100mm S start is already about27 input-model tungsten X0, so electron S deposits can be strongly suppressed; retain component zeros and avoid compensation claims.
* Use a separate f_e and f_pi from each independent calibration set. They are effective deposited-energy response scales at one direction/energy, not material sampling fractions or optical calibration constants. Scaling changes SD/Etrue while SD/mean is invariant. Bootstrap intervals are statistical and pointwise, not simultaneous or inclusive of detector/physics/geometry systematics.
* A0.7mm range-production cut exceeding the0.6mm core diameter does not itself imply geometric crossings are skipped. The relevant risk is cut-dependent secondary production and material-to-material energy transfer. The planned0.07mm control is useful, but freeze its event count, input/transport seeds, fixed point and comparison statistics before execution. A practical bounded choice is200 matched-primary events per species per cut as an initial diagnostic, with no global-convergence claim; a resolved discrepancy requires qualification or a prospectively documented finer-cut follow-up before precision claims. Do not choose geometry or f from these validation outcomes.
* Audit actual region production cuts, active charged-step limit and particle process policies in every worker. Specifically inspect whether neutron tracking time/energy limits are active under the chosen FTFP_BERT setup. The protocol's “no time/response cuts” must not hide an active toolkit process policy: record actual settings or change the wording/configuration prospectively.
* Keep all finite nonnegative saved deposits and documented floating-point residuals; do not impose an assumed S<=Etrue acceptance cut. Preserve all zeros, tails, failed gates and excluded pilot/control receipts.

## Interfaces and identity

The historical body placement and original straight services do not establish integration with current restored LAr/HCAL, optional collar, downstream pipe or external manifold. Keep that qualification prominent. No SysArch redesign is needed for this isolated unchanged-body diagnostic; any combined fit is a separate physical-interface task.

The source model has24324 fibres per end,12162 L and12162 S,96 optical tower outputs/end and1536 SiPM pixels/end. A physical-core transport readout therefore has48648 core contexts across two ends; optical tower aggregation is separate. Preserve the proposed model.fibre_id mapping; system10 is valid in this isolated study but must not be silently combined with the existing ECAL system10.

## Source locators and actual checks

Pinned evidence: DES-039 “Design and scope”, “Physical assemblies/readout/services”, “Two-layout fit” and “Coverage”; ADR-010; protocol sections “Geometry and measured signal”, “Angular response” and “Fixed direction”; `tools/forward_calorimeter/model.py` functions `build`, `inventory`, `intervals`, `ray_sample`, `fibre_id`; exact `inputs.json`. Existing repository scientific statements were assessed as recorded design evidence; no new primary-literature claim was added.

* Extracted model.py and inputs.json directly with git show at the pinned full revision; SHA256 values match assignment407e11c9… andbad9d95a… respectively.
* Rebuilt exact finite model and computed source-ray/material/clearance results, per-population central rays, nine half-pitch and nine5mm neighborhood controls. Evidence: geometry-screen.json, reference-populations.json, recommended-reference-neighborhood.json. No ROOT/DD4hep/Geant4 transport was executed by this assignment.
* `python3 -B -m unittest discover -s tools/forward_calorimeter -p 'test_*.py' -v`: **11 pass in1.863s**. Test log retained locally.
* `git diff --quiet bfd0ed0e… -- tools/forward_calorimeter`: passes, confirming tests used the unchanged pinned source family.

Actual native equivalence, worker policy proof, shower statistics and final-result independent PhysVal assessment remain the coordinator's gates. This technical recommendation grants no human sign-off or acceptance.
