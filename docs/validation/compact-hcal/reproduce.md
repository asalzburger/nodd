# Reproduce the compact geometry and depth maps

[Comparison](README.md) · [Input decision](../../design/inputs/DES-046-compact-z.md) ·
[Native receipts](results.json)

Start with #175 at `fb6f1be60f59cf6ced66a00810ce5448c43adbfc` and apply
this PR. Keep the ADR-014 selector unchanged. Follow the
[retained geometry recipe](../hcal-gradual/reproduce.md) including its
parent recipes and native plugins. Preserve their ignored build trees.
The exporter checks the hashes in the selector and the parent manifest.
Use one fresh process per DD4hep load. The native check used DD4hep
1.38 /5odkqub and ROOT 6.40.04. The node setup and Spack lock had changed,
so the active packages and imports were checked again. Default Geant4
dataset paths were unavailable. No Geant4 transport is needed here.

## Geometry and native checks

Run from the repository root using the node-specific environment.
The aligned control uses `build/compact-z/F1`. With the default staggered
joints the output is `build/compact-z/stagger/F1`. The parent trace
belongs to the first directory's parent. Use the explicit settings below.

```sh
set -e
software/env/run.sh spack env status
software/env/run.sh python3 -B -c 'import ROOT,dd4hep; print(ROOT.gROOT.GetVersion(),dd4hep.mm)'
export NODD_HCAL_JOINTS=aligned
python3 -B tools/compact_hcal/build.py
software/env/run.sh python3 -B tools/compact_hcal/native_check.py parent
for stage in inspect compact overlaps
do
  software/env/run.sh python3 -B tools/compact_hcal/native_check.py "$stage"
done
export NODD_HCAL_JOINTS=stagger
python3 -B tools/compact_hcal/build.py
for stage in inspect compact overlaps
do
  software/env/run.sh python3 -B tools/compact_hcal/native_check.py "$stage"
done
software/env/run.sh python3 -B tools/compact_hcal/seams.py
```

The checked-in curves and offline tests can be used without the tracker
branch. To reproduce the additional joint result and recapture the
combined receipt, also build the [#176 tracker fixture](https://github.com/asalzburger/nodd/blob/46992ae2eb06ff044744442c7b0d604183cb0af8/docs/validation/tracker-panels/reproduce.md)
in a sibling checkout at `46992ae2eb06ff044744442c7b0d604183cb0af8`.
The overlay imports only system 17 and the TPS mixtures, resolving their
element references in the common material table. It checks 392 added
pieces and seven top-level systems. The hashes under
`cases.stagger.joint.inputs` identify the two fixture files. ROOT uses the
existing combined overlap traversal, seed 43, tolerance 0.001 mm.

```sh
panels=../nodd-tracker-patches-176/build/panels
software/env/run.sh python3 -B tools/compact_hcal/joint.py "$panels"
python3 -B tools/compact_hcal/reduce.py
```

The reducer needs NumPy. It compares the serialized detector subtrees
for systems 10, 11, 13 and 16 and checks that the material file is
unchanged. The native audit checks the new mass against the independent
period, polygon and carrier calculation. The readback compares one
representative tile in every new carrier plus a sample for each retained
layer, sector and sign. ID enumeration checks all carriers. Raw ray
tables, large geometry XML, probe sets, plugins and ROOT files stay local.

## Plot and test without a native build

The plots use [the named layout](../../layouts/LAYOUT-002-ADR014.json)
and the reduced results. The comparison used NumPy 2.5.4 and Matplotlib
3.11.2. The tests use the Python standard library.

```sh
MPLBACKEND=Agg python3 -B tools/compact_hcal/figures.py
for suite in compact_hcal hcal_interface hcal_gradual hcal_response combined_calo layout_interfaces
do
  python3 -B -m unittest discover -s "tools/$suite"
done
```

## Sampling and units

Each raw table row contains side, |η|, φ in degrees, Steel235 mm,
sensitive PSHost mm, all-material nuclear lengths and radiation lengths.
Trace 12 m straight from the IP, excluding world air. Use both signs,
0 to 2.58 in steps of 0.02 and 2.60 to 5.40 in steps of 0.01. Each ring
has 49 regular φ values given by 360(k+½)/49 degrees for k = 0…48 plus
10°, 11.25°, 90°, 90.21°, 191.25° and 270° as separate diagnostics.
For each |η|, combine the two signs and regular azimuths with equal
weights. The seam curve uses the smaller of the two signs at 11.25°.
The separate stagger stress test covers φ = 360(k+½)/64 degrees on both
sides for 301 values of |η| from 0 to 3 in steps of 0.01. Face-normal
controls start at u5680 or 6100 and travel parallel to the beam at fixed
radius. These deterministic geometry values have no event error bars.
Finite sampling, ideal placement and material assumptions limit inference.
