# Reproduce the passive tracker signal fixture

[Results](README.md) · [Design and assumptions](../../design/inputs/DES-043-signal-panels.md)

The input revision is `fb6f1be60f59cf6ced66a00810ce5448c43adbfc`.
Run from the repository root containing this study. Local compact files
and the standalone library stay in the ignored `build/panels` directory.
The output is independent of production detector exports.

## Offline replay

Python 3.14.6 and librsvg 2.62.3 were used. Python steps use the standard
library. The figures require `rsvg-convert` on the executable path.

```sh
python3 -B tools/tracker_panels/export.py
python3 -B tools/tracker_panels/figures.py
python3 -B -m unittest discover -v -s tools/tracker_panels
```

The exporter checks every source hash recorded by the original
[interface study](../layout-174/results.json), derives signed transfers,
writes the compact and records its hashes. Figures consume the checked-in
native receipt. Tests replay the analytical model, signed counts and
lengths, verify the native receipt and exercise utility, reduced bore,
shifted ECAL crossing and doubled pixel controls. They do not load ROOT.

## Native geometry

Use the existing node-specific [environment runner](../../../software/env/run.sh).
The check here used DD4hep 1.38 (Spack 5odkqub), ROOT 6.40.04 and a
single ROOT worker. Setup and lock fingerprints had changed, so the active
environment, package and imports were rechecked. Geant4 default data paths
were missing. This study requires no Geant4 transport or datasets.

```sh
software/env/run.sh spack env status
software/env/run.sh spack find --format '{name}@{version} /{hash:7}' dd4hep
software/env/run.sh python3 -B -c 'import ROOT,dd4hep; print(ROOT.gROOT.GetVersion(), dd4hep.mm)'
software/env/run.sh cmake -S prototypes/tracker_panels -B build/panels/plugin -G Ninja
software/env/run.sh cmake --build build/panels/plugin --parallel 2
python3 -B tools/tracker_panels/export.py
software/env/run.sh python3 -B tools/tracker_panels/validate.py
python3 -B tools/tracker_panels/figures.py
python3 -B -m unittest discover -v -s tools/tracker_panels
```

An initial default-thread ROOT check aborted during process teardown.
The single-worker rerun completed with exit status zero. Use a fresh process
for each native check. The executable validator verifies the exported
compact against the model, checks both mother volumes at 0.001 mm with
seed 176, compares each placement to the ledger, probes the centres and
joints and traces 144,000 rays. Require clean process exit in addition to
the presence of [results.json](results.json).

## Reading the evidence

* `signed` holds each slot's integer payload, non-air mass by group, source
  transfers, mean redistribution lengths, and the original interface budget.
* `clearance_lower_mm` uses samples spaced at most 1 mm along the outward
  centreline. Deduct half the spacing because distance to a closed obstacle
  changes by at most the distance travelled. Also deduct 65 mm for the
  jacket and allowance. These bounds concern the coarse R–Z envelopes.
* `ecal_services` uses each existing line's minimum radius times the sine
  of angular separation capped at 90°, with 1 μrad subtracted for angle
  rounding. This bounds separation from an entire tracker radial half-plane.
  Subtract both line radii and the 20 mm allowance. This tests the nominal
  line sweeps independently of the R–Z envelope check.
* `native` contains placement, density, capacity, endpoint and material
  checks. `directional` contains the signed η rows, means and largest X / X₀
  in each consecutive 5° bin starting at φ = 0. Peak coordinates use the
  full-resolution rays. The drawing uses service material only.
* SHA-256 values identify model inputs, source files and the compact.
  The exported XML is deterministic. Native floating-point values can
  vary with the installed ROOT version.
