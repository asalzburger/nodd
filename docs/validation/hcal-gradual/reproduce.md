# Reproduce the HCAL Barrel grades

Build the [ADR-013 parent](../hcal-interface/reproduce.md) through its
selected compact and scan. Start from the repository root and retain the
parent under `build/paired/F1`. The [ADR-014 selector](../../../detector/config/combined-calorimeter-baseline.json)
defaults to `retain`. The exporter checks the parent hashes, then verifies
the detector, materials, change ledger and endpoint probes against the
selected receipts. Use separate processes for the DD4hep singleton.
The original run used DD4hep 1.38 and ROOT 6.40.04.

```sh
set -e
python3 -B tools/hcal_gradual/build.py
python3 -B tools/hcal_gradual/keys.py
for stage in inspect scan overlaps nearby
do
  software/env/run.sh python3 -B tools/hcal_gradual/check.py retain "$stage"
done
```

## Full R–Z view

The named input uses the DES043 sensitive bounds, beam pipe, conditional
solenoid and restored LAr sampling from the earlier composite. The combined
receipts provide E/600 and F1, the paired Endcap and the 71 selected
Barrel layers. The sector model supplies the nominal barrel service path.
The line through the ECAL is a routing envelope. It does not model
connectors, every service or the physical occupancy of an azimuthal sector.
The tracker and magnet are context outside the six-collection compact.

```sh
python3 -B tools/hcal_gradual/full_rz.py --capture
# Omit --capture to replay only the named input. Use librsvg for PNG and PDF.
fig=docs/layouts/figures/LAYOUT-002-ADR014-rz
rsvg-convert -w 2750 "$fig.svg" -o "$fig.png"
rsvg-convert -f pdf "$fig.svg" -o "$fig.pdf"
```

## Optional historical comparison

Reproduce both cases only for the comparative plots and receipts.

```sh
set -e
python3 -B tools/hcal_gradual/build.py --both
python3 -B tools/hcal_gradual/keys.py --both
for case in retain gradual
do
  for stage in inspect scan overlaps nearby
  do
    software/env/run.sh python3 -B tools/hcal_gradual/check.py "$case" "$stage"
  done
done
software/env/run.sh python3 -B tools/hcal_gradual/check.py parent nearby
MPLBACKEND=Agg python3 -B tools/hcal_gradual/figures.py
for suite in hcal_gradual hcal_interface stepped_hcal combined_calo hcal_response
do
  python3 -B -m unittest discover -s "tools/$suite"
done
```

Local compacts and raw scans live under `build/gradual-study/{retain,gradual}/F1`.
The last native command writes `build/paired/F1/grade-offsets.dat`.
The plotter also regenerates [results.json](results.json). Offline
tests read the committed results and require only standard Python.

- Check both source centre lines in the bend plane at arc-length
  intervals ≤0.1 mm in addition to the analytic limits. For each layer
  conservatively extend its radial band to infinity and its outer face
  by 120 mm. Use the earliest turn to bound both complete routes on the
  barrel side. Endcap bounds stay as in [#172](../hcal-interface/README.md).
- Build each group of equal length with the original radial-band
  factory. Integrate the change in steel, guide and cover volume and
  the corresponding whole-cassette inventories. Flanges move without
  changing volume. Compare with native non-air masses at 2 × 10⁻⁸
  relative or 0.0001 g absolute tolerance. Check all distinct mothers
  at 0.001 mm with seed 43, one thread. ROOT retains its existing
  automatic vertex reordering for Arb8 solids.
- Compare original and new sector frames, carrier keys, unit tables,
  poses and unaffected detector definitions. Navigate the first tile of
  each endpoint carrier, 7 mm off centre to avoid its recess. Verify
  predicted raw and cell IDs after writing and reading ROOT for both
  ends, all layers and 16 sectors. Include the inherited six-collection
  probes. These are synthetic geometry tests.
- Compare the same 12 m paths from the origin excluding the world on
  411 absolute η grid points, two signs and 49 regular plus six special
  azimuths. Retain both zero entries. Use changes above 10⁻⁷ in each
  recorded unit for counts. Form medians over the 98 paired regular
  differences at each |η|. Check ECAL sampling near both sector seams
  at ±0.001° offsets for |η| = 0…1.60 in steps of 0.02 and both signs.
