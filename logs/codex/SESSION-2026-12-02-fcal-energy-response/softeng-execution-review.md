# FCAL-SoftEng-execution-review-20261202

Reviewed input: `75fcb314f3e66430f32e80463ceb7f0b1d062183`.
Role: explicit-fallback SoftEng. Read-only review; no repository, library, source
or build artifacts were changed. This reviewer authored the geometry exporter
and factory earlier, so those files are expressly excluded from independent
review claims. The sibling transport/observer and root reproduction recipe were
not authored by this reviewer.

## Outcome

No blocking transport, observer, persisted-data or reproduction-command defect
was found in the examined source and completed control population. This is a
bounded technical assessment, not human sign-off or design acceptance.

The full assigned transport.py, steering.py, Audit.cpp, run-study.py and
reproduce.md were read with `git show` at the exact reviewed revision. The
protocol JSON/Markdown, transport tests, CMake and transport README were also
examined at that revision. Current bytes matched those pinned files when used
for focused execution. Completed controls report source revision
`d70a48ec08fec689c0c9ee129e787c5d3a00d21a`; their recorded hashes for transport,
steering, observer and CMake equal the reviewed revision's bytes. Source commit
identity and executed source content are thus distinguished.

## Actual independent checks

- Ran ten focused transport unit tests with `python3 -B -m unittest discover -s
  software/analysis/fcal_response -p test_transport.py -v`, with TMPDIR directed
  to this review directory. Exit 0, all ten passed. The logged FAIL object is an
  intentional comparator negative-control output, not a failing test.
- Ran both `run-study.py --stage controls --list` and `--stage production --list`.
  All eight control job populations, seeds, worker counts, range cuts, species
  and fixed/angular flags matched their actual receipts/manifests. The six
  production jobs total 44,000 primaries at 10,000/2,000/10,000 per species.
- Executed the independent `check_controls.py` through software/env/run.sh.
  Reopened all eight completed control ROOT files: 896 primaries and 278,415
  saved quartz hits. Checked source/library/sample/ROOT/log/observer/worker/
  map/converted-solid/summary/receipt hashes and required complete event sets.
- Recomputed persisted cell bit digests from the actual ROOT hits; verified
  canonical physical IDs, exact source-map membership, per-cell energies and
  physical centres, generated/saved primary species and momentum, native/saved
  cell-key equality and total closure, and summary signal equality.
- Reconfirmed both species' 24-event serial/twelve-worker equality from actual
  sorted persisted cellID/energy/position bits. Compared the full source,
  library, sample, initial seed and physics identities. Each paired cut control
  shares the identical input manifest, source, libraries and initial seed.
- Checked all worker files: complete counts, zero magnetic field, zero Birks,
  2.2 g/cm3 active quartz, 5 mm effective charged step limit with registered
  StepLimiter, exact active-region 0.7/0.07 mm cuts, and absent optical production.
  The log-bound neutron policy is 10,000 ns and 0 MeV; null/empty UI getters are
  not interpreted as the numeric policy.
- Every examined run retained all 48,648 master-initialized sensitive contexts
  and both converted G4Tubs with 12,000 membership probes each and no mismatch.

The maximum saved-centre error was 0 mm. Independent step/native event closure
was exactly zero in the observed ledgers. The largest persisted/native per-cell
error was 5.538452307884967e-9 GeV; the largest total persistence difference was
5.292522448074877e-9 GeV, within the source's float-persistence bounds.
The native read-only process exited 0 in ROOT 6.40.04 with the already reverified
DD4hep/Geant4 environment. No new simulation or build was launched.

## Boundary assessment

The source establishes a master-only canonical map/centre gate before workers,
checks the actual converted core primitive dimensions, observes each positive
raw quartz step independently, closes native per-cell hits before persistence,
then checks every saved primary, fibre, centre, population, side and tower.
The exact serial/MT comparator requires the same input manifest and execution
fingerprints. Workers record their actual physics policies. This supports raw
sampling-quartz energy deposition, with optical response explicitly excluded.

The reproduction recipe preserves failed directories, shares manifests for
paired controls, uses explicit transport seeds and node-native wrappers, and
constructs fresh task-local libraries before producing source-bound samples.
The recipe was checked against completed control arguments, not rerun into its
existing output paths. Future production completion/readback, the statistical
analysis and plotting, and cross-toolchain Monte Carlo replay are outside this
review. The stepping observer's world-escape quantity is correctly limited to
world-boundary kinetic energy; it is not FCAL-boundary leakage or full energy
balance. Observed getSeed values and serial/MT agreement are not a proof of
statistically independent random streams. Historical body placement does not
establish current whole-detector fit or engineering qualification.

Evidence in this temporary review directory: check_controls.py,
controls-check.json, controls-check.log, tests.log, control-jobs.json and
production-jobs.json. The coordinator may curate these findings into the
canonical project session; no raw event payload should be committed.
