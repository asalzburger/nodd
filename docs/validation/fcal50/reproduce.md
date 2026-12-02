# Reproduce FCAL50

This is an isolated DES039/ADR010 **PROTOTYPE**. Read [the protocol](protocol.md)
and its frozen [machine contract](protocol.json). No shared package installation
is required. Follow `skills/acts-spack` preflight and reverify the actual runtime;
[the selected environment receipt](controls/environment.json) records this run.
Use an existing NumPy/Matplotlib environment for analysis and plotting. Native
commands below run through the node-specific wrapper in the same shell process.

From a new checkout with an empty ignored `build/fcal-response` directory:

```sh
python3 -B tools/fcal_response/export.py --output build/fcal-response/geometry-final
software/env/run.sh cmake -S prototypes/fcal_response -B build/fcal-response/factories -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/fcal-response/factories --parallel 3
software/env/run.sh cmake -S software/analysis/fcal_response -B build/fcal-response/audit -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/fcal-response/audit --parallel 4
python3 -B tools/fcal_response/direction.py prepare --geometry build/fcal-response/geometry-final --output build/fcal-response/direction-final
software/env/run.sh python3 -B tools/fcal_response/native.py --directory build/fcal-response/geometry-final --library build/fcal-response/factories/libnODDFCALResponsePrototype.dylib --output build/fcal-response/native-geometry-final.json --rays build/fcal-response/direction-final/rays.json
python3 -B tools/fcal_response/direction.py confirm --analytic build/fcal-response/direction-final/analytic.json --native build/fcal-response/native-geometry-final.json --full-native build/fcal-response/native-geometry-final.json --geometry build/fcal-response/geometry-final --library build/fcal-response/factories/libnODDFCALResponsePrototype.dylib --output build/fcal-response/direction-final/direction.json
software/env/run.sh python3 -B docs/validation/fcal50/run-study.py --stage controls
software/env/run.sh python3 -B docs/validation/fcal50/run-study.py --stage production
```

[`run-study.py`](run-study.py) expands the exact JSON sample sizes, directions,
particle masses, transport seeds, cuts and worker counts into prepare/run/audit
commands. `--list` prints jobs without executing; `--job NAME` selects one
unstarted job. Every output must be new. The serial pair shares one manifest,
as does each cut pair. Preserve failed runs; never overwrite them. The `v2`
serial directory names retain the actual successful campaign recipe; an initial
separate-manifest attempt is described in the session journal. Controls use
24 events per serial/MT run and 200 per cut/species; production totals 44,000.
A 30 GiB free-space reserve is checked before and throughout transport.

The fixed illumination has no random direction draws. Its manifests correctly
record `input_seed=null`; the JSON's fixed input-seed numbers are reserved
metadata. Distinct explicit **transport** seeds separate calibration/evaluation.

With the existing NumPy environment, run:

```sh
python3 -B software/analysis/fcal_response/analyze.py analyze \
  --protocol docs/validation/fcal50/protocol.json \
  --electron-angular build/fcal-response/electron-angular-run \
  --electron-calibration build/fcal-response/electron-calibration-run \
  --electron-validation build/fcal-response/electron-validation-run \
  --electron-cut-base build/fcal-response/electron-cut0.7-run \
  --electron-cut-lower build/fcal-response/electron-cut0.07-run \
  --pion-angular build/fcal-response/pion-angular-run \
  --pion-calibration build/fcal-response/pion-calibration-run \
  --pion-validation build/fcal-response/pion-validation-run \
  --pion-cut-base build/fcal-response/pion-cut0.7-run \
  --pion-cut-lower build/fcal-response/pion-cut0.07-run \
  --bootstrap 1000 --seed 13001202 \
  --output docs/validation/fcal50/summary.json
MPLCONFIGDIR="$PWD/build/fcal-response/mpl" python3 -B software/analysis/fcal_response/analyze.py plot --summary docs/validation/fcal50/summary.json --output docs/validation/fcal50/figures
```

Full sample, hit-ID/centre, step/native/persisted closure, truth, seed and hash
checks require retained local ROOT/JSONL data. These are deliberately excluded
from Git. The compact summary retains complete-population histograms, bin edges,
counts, unbinned moments, zeros/quantiles, pointwise 95% bootstrap intervals,
60-variable angular covariance and nine-variable calibration covariance. All
figures can be rendered from that summary alone. Statistical bootstrap replay
requires the full ledgers; binned histogram centres do not recover unbinned
moments. The render manifest binds summary, plotting source and every export.
Dates are suppressed in PDF/SVG metadata for deterministic render-only replay in
the recorded plotting runtime. Neither bitwise Monte Carlo reproducibility
across different Geant4/toolchain versions nor optical response is promised.

Run the focused tests with their respective available dependencies:

```sh
python3 -B -m unittest discover -s tools/fcal_response -p 'test_*.py' -v
python3 -B -m unittest discover -s software/analysis/fcal_response -p 'test_transport.py' -v
python3 -B -m unittest discover -s software/analysis/fcal_response -p 'test_analyze.py' -v
```
