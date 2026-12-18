# Reproduce the later service entry

Run from this branch at the repository root. The parent is
`6a2cc67a11e26253ee2dd287b1dbb0300320ca62`. Preserve the ignored build
trees from the [staggered #177 recipe](../compact-hcal/reproduce.md)
and its upstream builds. For this comparison the only #177 case required
is `NODD_HCAL_JOINTS=stagger`. Its native compact trace supplies the control.
Build the [#176 passive fixture](../tracker-panels/reproduce.md) here under
`build/panels`. The exporter checks the source compact hash and
the native overlay checks both tracker input hashes against #177.

## Offline checks and figures

The tests need only the standard library. Plotting and result reduction
used NumPy 2.5.4 and Matplotlib 3.11.2. Figures read the checked-in
receipts and the ADR-014 layout. Native libraries are optional for replay.

```sh
python3 -B -m unittest discover -s tools/hcal_entry
MPLBACKEND=Agg python3 -B tools/hcal_entry/figures.py
```

## Fresh DD4hep run

The node setup script and Spack lock had changed. Rechecked DD4hep 1.38
/5odkqub, ROOT 6.40.04 and the Python imports. Geant4 11.4.3 was present
but default dataset paths were unavailable. This workflow uses no shower
transport. Use one fresh process for each detector instance.

```sh
set -e
software/env/run.sh spack env status
software/env/run.sh python3 -B -c 'import ROOT,dd4hep,DDG4; print(ROOT.gROOT.GetVersion(),dd4hep.mm)'
python3 -B tools/tracker_panels/export.py
software/env/run.sh cmake -S prototypes/tracker_panels -B build/panels/plugin -G Ninja
software/env/run.sh cmake --build build/panels/plugin --parallel 2
python3 -B tools/hcal_entry/extend.py
for stage in inspect paths overlaps joint before after
do
  software/env/run.sh python3 -B tools/hcal_entry/native.py "$stage"
done
python3 -B tools/hcal_entry/results.py
MPLBACKEND=Agg python3 -B tools/hcal_entry/figures.py
python3 -B -m unittest discover -s tools/hcal_entry
```

If the parent trace is absent, run the additional native stage `control`
after building the parent and before reduction. The same ROOT environment
is needed to reproduce its exact raw-table hash. ROOT reports inherited
Arb8 vertex reordering during construction on both parent and trial.
Both overlap scans use seed 43 and 0.001 mm tolerance. The builder
compares every existing sector-local carrier and all sector transformations.
The native inspection compares material and readout points against the
flat short Barrel plus the entire grade. The reported increment subtracts
the earlier grade once. The six-system test reads one tile per new carrier
and checks endpoint samples, supplemented by the combined probe set.

The [main scan](../compact-hcal/reproduce.md) keeps the same Cartesian
product of both signs, 411 |η| values, 49 midpoint azimuths and six special
directions. Compare matched path integrals, with Steel235 alone divided
by its ROOT nuclear length and sensitive PSHost measured in mm. Plot
the mean including zeros across 98 regular samples at each |η|. The
additional scan runs from 0.850 to 1.160 in steps of 0.001 on each sign
at φ = 10°, 90°, 11.25° and 191.25°, plus ±0.001° around the latter two.
Show the signed differences at 10°. There are no statistical event errors.
Finite sampling and the missing hardware detailed in [ports.md](ports.md)
limit interpretation. Generated XML, raw rays, ROOT files and plugins
stay under the ignored build tree.
