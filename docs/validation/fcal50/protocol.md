# FCAL50 prospective energy-deposition response protocol

DRAFT / PROTOTYPE, 2026-12-02. Governing DES-039 and ADR-010. User requests a
study like the merged ECAL/HCAL studies, selecting both 50 GeV electrons and
negative pions. This protocol defines an isolated experiment, not production
integration or Cherenkov/SiPM performance. Numerical sample/statistical policies
below are NODD DESIGN CHOICES for this experiment; geometry is the unchanged
DES-039 common-body input at source5245574fbc4be0ee638f6b430200445b8aef1b43.

## Geometry and measured signal

Use the complete common body, including real finite tungsten half-matrices,
0.9 mm holes, 0.8 mm buffer proxies and 0.6 mm quartz cores, long/short starts,
closures, supports, readout footprints and the native model's straight services.
Place both ends at the original LAYOUT-002 body positions, abs(z)=4850–6650 mm,
with proper Rx(pi) on the negative end. Do not import the optional historical EM
collar, ECAL, HCAL, tracker, beam pipe or magnetic field into this body benchmark.
No fibre packing, explicit material or envelope tuning is authorized by the experiment.
The vacuum environment also fills unmodelled voids, including open clamshell
joints; source-style seam_air values denote geometric seam length, not actual
air transport. Explicit insertion-gap and sensor-cartridge gas recipes remain.
These historical FCAL placements do not establish fit to the latest LAr/HCAL.

S is the complete raw Geant4 deposited energy in the sampling quartz cores,
separately retaining L and S fibre populations and side/tower/fibre identities.
It is not optical light yield: no Cherenkov production/capture, attenuation,
photoelectron statistics, SiPM response, electronics or compensation is inferred.
Passive deposition, terminal activity and escaped energy may be retained as
clearly labelled diagnostics, not proof of containment. Use total primary energy
50 GeV with the actual electron/pion rest mass in the input momentum.

## Before shower production

Freeze and hash the geometry export, core map, factory, observer, protocol,
primaries and libraries. Independently check equivalence to the source finite
geometry, complete physical IDs/centres/materials, native overlaps at1e-5mm,
ROOT and converted-Geant4 solid membership and selected finite material rays.
Initialize DDG4 maps serially before workers. Close every positive sensitive
step to native hit sums and then saved hits within documented persistence
precision; audit every primary, saved cell ID, physical position and event sum.
Run exact serial/twelve-worker controls with the same 24 primary vectors and
seed for each species. Keep failed controls/receipts, pilots and raw data local.

FTFP_BERT, zero field, event seeding and no added detector time window or
response cuts are prospective transport choices. Record standard physics-list
tracking policies, including actual neutron-killer time/energy limits where
registered; this does not assert unlimited late-neutron transport. The baseline range cut is0.7mm to match the previous studies;
this is a production threshold, not a geometric tracking cut. A prospective
fixed-point control with200events per species at each of0.7/0.07mm, identical
primaries and initial seeds within each cut pair, tests limited cut
sensitivity. Freeze paired whole-primary bootstrap estimates of lower-minus-
baseline mean S, relative mean change and SD/mean difference (1000draws, seed
13001302; pion uses+100), with pointwise95% intervals. Report it without claiming
global convergence. Check actual active
step policy and region cuts in each worker. Production must not begin until the
protocol's source/geometry/population gates and independent review are reconciled.

## Angular response

For each species generate10,000 independent origin primaries, uniformly in
abs(eta)=[3.8,5.0] with equal-probability signs and full global phi=[-pi,pi).
Use identical angular vectors across species as illumination controls, without
assuming identical shower histories. Keep all zeros and tails. Fifteen equal
abs-eta bins and fifteen full-phi bins each contain the complete population.
Report per-side controls; pooling is a declared statistic, not a symmetry proof.
Fifteen full-phi bins cannot resolve the0.4degree clamshell joints and establish
no narrow-crack efficiency. There is no phi folding: the square fibre lattice and two clamshell joints do
not have the readout's16-sector rotational symmetry. Show seam locations and
mean S/50 beside width=sampleSD(S/50)/mean(S/50).

Retain counts, means, sample SD, quantiles, zero counts and histograms with edges,
units and under/overflow. Use1000 whole-primary bootstrap draws, fixed analysis
seed13001202, jointly across both angular projections for pointwise95% intervals
and a labelled joint covariance. Species bootstraps are independent; no matched
shower-contrast precision is inferred from common illumination vectors.

## Fixed direction and independent response scale

The common positive-side reference is frozen at **eta=4.2, phi=pi/8(22.5degrees)**
before showers. CaloTech geometry assessment atbfd0ed0e shows full nominal axial
sampling depth, both L/S primary core crossings,34.4913mmquartzpath and87.9128mm
minimum annular margin. This is a representative full-depth path, not a
shower-response optimum. Phi0missesallprimarycores, while11.25/45degrees cross
onlyLcores; choosing those special lattice phases would confound this reference.
Confirm the central ray and nine front-plane offsets dx,dy∈{-1.5,0,+1.5}mm at
samplingz4870mm with analytic and native paths before transport. Preserve the
neighbourhood variation rather than assert continuous or gap-free acceptance.
Require the mirrored negative-side central control to respect Rx(pi). Bind the
geometry, library, exactpoint and all ray results in an immutable direction
receipt. This conditional point does not characterize all angles.

For each species use2000 independent calibration events and10000 held-out
validation events with distinct predeclared seed streams. Define f=mean_cal(S/50),
R=S/50 and T=S/(50f). Retain raw S, R and corrected T distributions, the held-out
mean and both SD(T) and SD(T)/mean(T). Scalar correction cannot improve SD/mean.
f is a direction/energy-specific effective visible response fraction, not the
quartz volume fraction or a material-only sampling fraction. Resample calibration
and evaluation independently in1000 bootstrap draws, refitting the shared scale
per draw; do not recenter evaluation. Audit repeated internal event seeds and
cross-cohort sharing explicitly; preserve observations and qualify dependence.

Record exact sample/seed values and direction-receipt hashes in the frozen
machine-readable contract before production. Committed outputs are compact
aggregates, covariance, plots, provenance and exact recipes. Full ROOT/event
payloads and bulky native/run logs remain local and ignored. No engineering
acceptance or design sign-off is created by this study.
