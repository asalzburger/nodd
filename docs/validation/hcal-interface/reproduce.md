# Reproduce the shared HCAL interface study

The [combined baseline record](../../../detector/config/combined-calorimeter-baseline.json)
selects the default export. Verify the detector, materials and source
hashes against this record. Use `--tight` only for the comparison.

Use the repository root. First follow the [#171 instructions](../stepped-hcal/reproduce.md)
through the F1 export, native readback and scans. This run reused the
ignored F1 build products from #171 at
`2b5f0b1e5f8247778511924d6ba487d93fd1ae9a`. An independent re-export
after factoring the barrel builder reproduced the original ECAL and HCAL
detector and material XML byte for byte. The reducer verifies the parent
compact and scan hashes. Use the same verified DD4hep 1.38 / ROOT 6.40.04
environment and Python plotting dependencies as #171. No transport data
are read.

```sh
set -e
python3 -B tools/hcal_interface/faces.py
software/env/run.sh python3 -B tools/hcal_interface/run.py parent
for option in "" "--tight"
do
  python3 -B tools/hcal_interface/compact.py $option
  python3 -B tools/hcal_interface/addresses.py $option
  for stage in overlaps inspect paths nearby
  do
    software/env/run.sh python3 -B tools/hcal_interface/run.py "$stage" $option
  done
done
MPLBACKEND=Agg python3 -B tools/hcal_interface/figures.py
for suite in hcal_interface stepped_hcal combined_calo hcal_response
do
  python3 -B -m unittest discover -s "tools/$suite"
done
```

Each native invocation owns one DD4hep singleton. The selected and tighter
compacts, receipts, ROOT probes and raw scans live in `build/paired/F1`
and `build/paired-tight/F1`. The parent control adds `seam-control.dat`
under `build/stepped/F1`. The [figure script](../../../tools/hcal_interface/figures.py)
also runs [the reducer](../../../tools/hcal_interface/compare.py) and
writes [results.json](results.json). The four offline suites need only
Python and committed evidence.

* The [export](../../../tools/hcal_interface/compact.py) reuses the HCAL
  templates, native factory, channels and readouts. It partitions the
  barrel into two assemblies and adds independent endcap slabs. Material
  estimates integrate steel trapezoids, quarter polygons, rails, cover
  and frames, then add the actual placed module inventories. Flanges move
  without gaining mass. The native audit compares each non-air material
  with the unchanged #169 systems 13/14 plus the calculated additions
  at 2 × 10⁻⁸ relative or 0.0001 g absolute tolerance.
* The [address audit](../../../tools/hcal_interface/addresses.py) composes
  each placement and hashes the original keys and transforms rounded to
  eight decimals, readouts, unit definitions and unchanged systems.
  [Native inspection](../../../tools/hcal_interface/verify.py) navigates
  7 mm off the first tile centre to avoid the recess in every additional
  carrier. It also checks the original probe sequence after removing
  newly intersected tiles. The general rays hit 38 additional tiles on
  top of the dedicated probes. The one-thread ROOT overlap screen uses
  seed 43 and checks all distinct mothers. ROOT retained its automatic
  vertex reordering for Arb8 solids.
* From the interaction point, integrate to 12 m excluding the world.
  Use 411 absolute pseudorapidities × two signs × (49 regular + six
  diagnostic azimuths). Keep both zero entries. Compute paired differences
  first, then medians over the 98 regular rays at each |η|. Count gains
  above 10⁻⁷. The maps show the positive end on the 0.02 grid with
  nearest-sample bins. Check η = ±0.16, ±0.50, ±0.84, ±0.98 and ±1.00 at
  11.25° and 191.25° with offsets ±0.001° and ±0.01°. These controls
  test ECAL sampling only. No continuous seam or shower claim follows.
