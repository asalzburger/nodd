# Reproduce the HCAL Barrel comparison

Start from the [F1 recipe](../combined-calo/reproduce.md) at this checkout.
Use its three build blocks, the E/600 export, the F1 forward and assembly
commands and F1 readback and scan. F0 and the forward-only reference
samples are unnecessary. Use the rebuilt HCAL library for system 16.
The frozen parent is `11872c8081135401682ef3532e7db7cc10d7f730`.
The recorded run reused the parent ECAL and forward libraries, F1 compact,
probes and scan. A fresh export matched the parent ECAL and HCAL XML and
materials byte for byte. The [receipt](results.json) includes the compact
and ray hashes. Input or runtime differences require review before comparison.

From the repository root use Python 3 with the standard library for export,
DD4hep 1.38 and ROOT 6.40.04 via the verified node wrapper for native jobs,
and NumPy 2.5.4 with Matplotlib 3.11.2 for plots. No Geant4 data are read.

```sh
set -e
python3 -B tools/stepped_hcal/step.py
for stage in overlaps inspect scan parent nearby
do
  software/env/run.sh python3 -B tools/stepped_hcal/check.py "$stage"
done
python3 -B tools/stepped_hcal/exit_screen.py
MPLBACKEND=Agg python3 -B tools/stepped_hcal/figures.py
python3 -B -m unittest discover -s tools/stepped_hcal
python3 -B -m unittest discover -s tools/combined_calo
python3 -B -m unittest discover -s tools/hcal_response
```

The new compact and local receipts are under `build/stepped/F1`.
The parent seam control writes `build/combined/F1/nearby.dat`.
Run the [reducer](../../../tools/stepped_hcal/results.py) separately
to update the JSON without plotting. Native jobs and regeneration need the
local geometry, ROOT probes and raw ray files. The three offline test suites
use source and committed evidence.

* The [export](../../../tools/stepped_hcal/step.py) uses the original
  DES-046 packing and edge generator. It trims the front steel face
  after fixing carrier positions. The independent mass calculation
  integrates the sector trapezoids and adds cassette inventories with
  their actual multiplicities.
* The [checks](../../../tools/stepped_hcal/check.py) use the #169
  one-thread ROOT overlap screen with seed 43. ROOT reports its existing
  automatic clockwise vertex reordering for HCAL Arb8 solids. Check
  each distinct mother and its local frames. Compare non-air material
  masses to 2 × 10⁻⁸ relative or 0.0001 g absolute. Enumerate sector,
  layer and carrier prefixes, check field capacities and sparse tile keys,
  then compare synthetic point IDs in the original order after ROOT I/O.
* The [scanner](../../../tools/combined_calo/scan.py) propagates straight
  rays from the origin to 12 m. Sum material length divided by the TGeo
  radiation or interaction length, excluding the world. Use 411 absolute
  η values, both signs, 49 regular azimuths and six diagnostic azimuths.
  Keep both η = 0 entries in counts. Plot zero once. The profiles give
  the median of the **paired differences** over both signs and regular φ
  at each |η|. Ranges are angular variation. No statistical errors are
  assigned to deterministic rays. The near-seam probes follow up the four
  inconsistent rays in the fixed grid.

The [exit screen](exit.md) uses standard-library arithmetic and the
original E/600 service receipt. It can be repeated without a native build.
To redraw the two R–Z views alone with the plotting environment, run

```sh
MPLBACKEND=Agg python3 -B -c 'import sys; sys.path.insert(0,"tools/stepped_hcal"); import figures as f; f.layout(f.json.loads((f.OUT/"results.json").read_text())); f.exit_view()'
```
