# Reproduce the combined shower pilot

Use a clean worktree with the [combined geometry build](../combined-calo/reproduce.md)
and matching inputs. This run reused the four built factories, XML and forward
cell tables from #169 at `0180539e50833dfb1f644d6ad40aa5bd696e13ed`. Both XML
hashes per case must match [the geometry record](../combined-calo/results.json).
The factories and geometry are unchanged. Allocate at least 20 GB of free
space in addition to the geometry build and enough RAM for a full DDG4
process. Use separate processes for each geometry.

## Environment and data

The run used the node's ACTS Spack environment, DD4hep 1.38, Geant4 11.4.3,
ROOT 6.40.04 and the installed DDSim, EDM4hep and podio bindings. The
setup and lock differed from the earlier node registry. The active build's
default dataset directory was absent. We verified the runtime and used an
existing sibling Geant4 11.4.3 data installation. Set `G4_DATA` to the
absolute parent of the twelve versioned dataset directories listed by
`software/env/run.sh geant4-config --datasets`. The launcher verifies the
directory names and nonempty contents and binds the data variables only
in the child process. The [run records](results.json) give the dataset
versions. This is a version check, without independent file checksums.
No packages or shared configuration were changed.

## Execute from the repository root

The launcher refuses existing sample and run directories. The code below
includes the additional diagnostic replay. The original pilot used the
[protocol](protocol.md) producer, before the optional replay switch. The
reducer verifies source hashes against either the current files or the
executed Git revision for existing jobs.

```sh
set -e
: "${G4_DATA:?Set the data parent first}"
src=software/analysis/combined_calo
work=build/showers
software/env/run.sh cmake -S "$src" -B "$work/plugin" -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build "$work/plugin"
software/env/run.sh cmake -S "$src" -B "$work/midpoint" -G Ninja -DCMAKE_BUILD_TYPE=Release -DMIDPOINT=ON
software/env/run.sh cmake --build "$work/midpoint"
python3 -B "$src/transport.py" prepare
run_case() {
  case_id=$1
  job=$2
  shift 2
  software/env/run.sh python3 -B "$src/transport.py" run "$case_id" "$job" --data "$G4_DATA" "$@"
  software/env/run.sh python3 -B "$src/readback.py" "$work/$job/$case_id" "$work/sample" "$case_id"
  if test "$job" != diagnostic
  then
    software/env/run.sh python3 -B "$src/centres.py" "$case_id" "$job"
  fi
}
for tag in F0 F1
do
  run_case "$tag" pilot
  run_case "$tag" serial --events 72 --workers 1
  run_case "$tag" step --events 72 --workers 2 --step 1
  run_case "$tag" cut --events 72 --workers 2 --cut 0.35
  run_case "$tag" diagnostic --diagnostic
done
python3 -B "$src/reduce.py"
python3 -B "$src/midpoints.py"
python3 -B "$src/transport.py" prepare --mirror
software/env/run.sh python3 -B "$src/transport.py" run F1 mirror --workers 4 --data "$G4_DATA"
software/env/run.sh python3 -B "$src/readback.py" "$work/mirror/F1" "$work/mirror-sample" F1
software/env/run.sh python3 -B "$src/centres.py" F1 mirror
python3 -B "$src/mirror.py"
python3 -B -m unittest discover -s "$src"
MPLBACKEND=Agg python3 -B "$src/figures.py"
```

To replot independently, run only the final line with NumPy and Matplotlib
(2.5.4 and 3.11.2 here). The figures read the checked-in bins and mirrored results. ROOT files,
per-worker records, raw event rows and logs stay under ignored `build/showers`.
Wall times, worker event partitions, logs, binary hashes and ROOT file bytes
can vary. Use primary and cell comparisons for physics reproducibility.

## Data checks

* [Transport](../../../software/analysis/combined_calo/transport.py) generates
  HEPEvt primaries at the origin with specified total energy. The pilot
  uses FTFP_BERT, MixMaxRng, seed 17261217 with DDG4 event seeding, 10 µs
  neutron time cut and zero neutron kinetic cut. The launcher pins input,
  geometry, library and source hashes. The two tags share the primary file.
* [Audit](../../../software/analysis/combined_calo/Audit.cpp) builds volume
  maps before workers start and checks the charged StepLimiter processes,
  region cuts, field and active volumes. It preserves stricter native limits.
  Standard DDG4 calorimeter actions use the positive deposit filter and
  unquenched energy. A stepping observer sums positive sensitive deposits
  before grouping by readout, independent of whether a cell was assigned.
  It records all-material deposit and outgoing kinetic energy at the air
  world boundary (half sizes 13, 13 and 20 m) separately.
* [Readback](../../../software/analysis/combined_calo/readback.py) joins run
  zero on generated event ID, checks the primary and the five channel domains
  and compares counts and energies across native hits and EDM4hep. The
  persistence allowance per event and collection is 10⁻⁷ GeV plus 2 × 10⁻⁶
  times the saved sum. A fingerprint includes sorted system, cell, energy
  and position tuples. A second [pass](../../../software/analysis/combined_calo/centres.py)
  checks each saved forward position against its physical centre to 0.001 mm.
* [Reduction](../../../software/analysis/combined_calo/reduce.py) checks
  worker populations, full event seed lists, input and output identity and
  the exact planned grid. A step-to-native discrepancy above 10⁻⁸ GeV is
  reported separately from persistence errors. The [replay](../../../software/analysis/combined_calo/Midpoint.cpp)
  reevaluates LAr endcap segmentation at the arithmetic midpoint in the
  pre-step touchable frame. [Diagnosis](../../../software/analysis/combined_calo/midpoints.py)
  compares both error logs, the pre-step volume, raw ID, local coordinates
  at printed precision, wheel bounds and every event's energy residual.
  Only one stepping action is registered. The replay requires identical
  hit fingerprints, counts, step sums and event observables. A difference
  of up to 10⁻¹² GeV is allowed in the maximum HCAL layer rounding residual
  because native sums depend on addition order. The replay changes no hits,
  random draws, geometry or segmentation tolerances.
* [Mirrored check](../../../software/analysis/combined_calo/mirror.py)
  uses its own primary ledger and verifies no repeated pilot event seeds.
  A rotation by π around x flips y and z. Thus each local angle corresponds
  to opposite global angles at the two ends. The two independent means
  have a difference variance estimated as the sum of their squared errors.

## Reading the summaries

[Results](results.json) lists the ordered fields and systems. The [bins](bins.json)
give mean and standard error pairs, pooled sample standard deviations, zero
counts and separate −z and +z results. The covariance of LAr and scintillator
uses all 24 pairs within each geometry in GeV². The paired difference uses
F1 minus F0 at each generated ID. With 12 observations per sign, the variance
of an equal-weight mean is one quarter of the sum of both sample variances
divided by 12. These are pointwise estimates without multiple-test correction.
The last six HCAL layers refer to the final six indices of the shared
60-bin array. The [profiles](profiles.json) give 50 GeV means per layer
or endcap axial bin in increasing index order. Neither the profile nor
the last six layers are an independent leakage estimator.
