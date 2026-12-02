# FCAL quartz deposition prototype

DES039/ADR010 isolated **PROTOTYPE**. This is the raw energy deposited in the
original common-body quartz sampling cores. It supplies no Cherenkov light,
optical transport, photodetector, electronics, digitization or dual-readout
response. It is not production detector integration or human design acceptance.
The governing prospective recipe is
[the FCAL50 protocol](../../../docs/validation/fcal50/protocol.md).

Use the existing node-verified environment for every native operation:

```sh
software/env/run.sh cmake -S software/analysis/fcal_response -B build/fcal-response/audit -G Ninja
software/env/run.sh cmake --build build/fcal-response/audit -j 4
python3 -B -m unittest discover -s software/analysis/fcal_response -p 'test_transport.py' -v
```

Geometry exports, raw events, complete physical-cell maps, observer ledgers and
logs belong under the ignored `build/fcal-response/` directory. The geometry
exporter and factory live separately in `tools/fcal_response` and
`prototypes/fcal_response`. Prepare samples only after their independent geometry
and native-direction gates pass. Freeze the transport, steering, observer source
and both libraries before running cohorts: receipts record their hashes and the
auditor rejects a runner changed since launch.

## Commands

All paths below are relative to the repository root. Each output directory must
be new; retained failed attempts are never overwritten.

```sh
python3 -B software/analysis/fcal_response/transport.py prepare \
  --geometry build/fcal-response/geometry \
  --output build/fcal-response/e-angular-input --particle electron \
  --sample-role angular --events 10000 --input-seed 20261202 \
  --protocol docs/validation/fcal50/protocol.json

python3 -B software/analysis/fcal_response/transport.py prepare \
  --geometry build/fcal-response/geometry \
  --output build/fcal-response/e-calibration-input --particle electron \
  --sample-role calibration --events 2000 \
  --protocol docs/validation/fcal50/protocol.json \
  --fixed-eta 4.2 --fixed-phi 0.39269908169872414 \
  --direction-receipt build/fcal-response/direction.json

software/env/run.sh python3 -B software/analysis/fcal_response/transport.py run \
  --sample build/fcal-response/e-angular-input \
  --output build/fcal-response/e-angular-run \
  --geometry-library build/fcal-response/factories/libnODDFCALResponsePrototype.dylib \
  --audit-library build/fcal-response/audit/libnODDFCALResponseAudit.dylib \
  --events 10000 --threads 12 --seed 12202601 \
  --range-cut-mm 0.7 --max-step-mm 5 --reserve-gib 30

software/env/run.sh python3 -B software/analysis/fcal_response/transport.py audit \
  --sample build/fcal-response/e-angular-input \
  --run build/fcal-response/e-angular-run

python3 -B software/analysis/fcal_response/transport.py compare \
  --first build/fcal-response/e-serial-control \
  --second build/fcal-response/e-mt-control \
  --output build/fcal-response/e-serial-mt-comparison.json
```

`--particle pion` means PDG -211; `electron` means PDG 11. Both use **50 GeV
total primary energy**, with their actual masses in HEPEvt and the truth ledger.
Angular production is exactly 10,000 primaries, uniform in absolute eta 3.8–5.0,
equal random eta signs and full phi. Matching input seeds produce matching
angles across species. Calibration (2,000) and validation (10,000) require a
prospectively frozen geometry-confirmed direction. Controls allow any positive
event count and either angular or receipt-bound fixed illumination. A fixed
control at the chosen point supports matched 200-event 0.7/0.07 mm cut pairs.
Transport seeds are explicit and must follow the independent cohort contract in
the protocol; the prepared input seed controls illumination only.

## Native checks and physics policy

The steering explicitly chooses DDG4 `Geant4CalorimeterAction` and its exact
positive-deposition `edep0` filter. The independent stepping observer accumulates
every positive raw quartz deposit and closes each physical fibre to the native
calorimeter hit before persistence. Birks must be zero, material density must
be 2.2 g/cm3, weight must be one and no optical production process may be
registered. Per-cell, L/S, side and ring/sector tower sums are checked again
against every persisted event. Zero-response events are retained.

Both G4 and DD4hep volume maps initialize once on the serial master, with all
48,648 sensitive fibre IDs and native context centres checked against the
frozen physical map. The converted long and short G4Tubs receive dimension
checks and 12,000 deterministic finite membership probes each. Every worker
records actual active-region production cuts, original/effective active step
limits, material properties, fields and process tables. A 5 mm charged-particle
StepLimiter cap preserves any tighter native limit.

The physics list is unmodified FTFP_BERT with event seeding. Standard tracking
limits remain: `nKiller`, when registered, is not a detector readout window.
The observer retains actual process names and current UI values for neutron
time/energy limits when the installed runtime exposes them. Installed process
headers have no threshold getters; empty/null UI values must not be interpreted
as zero or unlimited transport. The hash-bound receipt and readback also retain
the numerical initialization-log observation with explicit ns/MeV labels. A
registered `nKiller` without an unambiguous numeric observation fails audit. The
verified runtime reported 10,000 ns and 0 MeV; no extra neutron threshold is set.
World-boundary escaped kinetic energy is recorded separately;
it is not complete energy closure or FCAL-boundary leakage.

## Readback interface

`sample.json` binds the particle, role, primary definition, generated files,
protocol, physical map, geometry XML/materials and geometry source hashes.
`receipt.json` binds that sample and the actual command, initial seed, worker
count, cuts, libraries, producer sources, exit status and output log. The final
`readback.json` is emitted only after complete native and saved readback; its
`receipt_sha256` and `event_summary_sha256` bind analysis inputs. It repeats
`sample_role`, `particle`, `pdg`, `sample_sha256`, `expected_sha256` and
`protocol_sha256`, retains the full sample manifest, and includes worker/map/
converted-solid checks and all primary/cell closure maxima.

`event-summary.jsonl` contains one row per primary, in persisted event order:

| Field | Meaning |
| --- | --- |
| `event`, `pdg`, `energy_GeV`, `eta`, `phi` | Checked saved primary identity and four-vector direction; phi is in radians. |
| `signal_GeV`, `sensitive_energy_GeV` | Identical raw quartz deposited-energy sum. |
| `response` | Raw quartz deposition divided by primary total energy. |
| `by_population_GeV` | `L` and `S` fibre sums. |
| `by_side_GeV` | `positive` and `negative` end sums. |
| `by_tower_GeV` | Nonempty `sideN/ringN/sectorN` sums; omitted towers have zero deposition. |
| `counts.FCALHits` | Saved positive-deposition physical-fibre count, including zero if empty. |
| `cells_sha256` | Sorted persisted cell-ID, energy and global-position bits packed as little-endian Qdddd. |
| `begin_event_rng_seed`, `end_event_rng_seed` | Actual engine `getSeed()` observations at both callbacks. |
| `observer` | Independent step/native sums, positive step count and world escape kinetic energy. |

The begin/end seed collision tables retain all repeated values. These observed
engine values are diagnostics, not proof of statistically independent streams.
The exact serial/twelve-worker comparator requires matching event IDs and
persisted cell bit hashes. Cut-sensitivity interpretation and statistical
response/calibration analysis are owned by `analyze.py` and the validation
report; this transport layer does not choose physical acceptance criteria.
