# Reproduce the combined geometry

Use the [E/600 environment](../e600-forward/reproduce.md) from the repository
root with clean ignored `build/e600` and `build/combined` directories.
The base is `99c490dc658743f7db29742d9625bf0a3fa3c468`. The run used the node's DD4hep 1.38,
ROOT 6.40.04, Python 3.14.10, CMake and Ninja. Use a Python with NumPy 2.5.4
and Matplotlib 3.11.2 for reduction and figures. No transport datasets are
read. Reserve several GB for the local XML, placement ledgers and ROOT jobs.

```sh
set -e
software/env/run.sh cmake -S prototypes/calorimeter -B build/e600/ec -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/e600/ec --parallel 3 --target nODDLArBarrelPrototype nODDLArEndcapPrototype
software/env/run.sh cmake -S prototypes/hcal_response -B build/e600/hc -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/e600/hc --parallel 3
python3 -B tools/hcal_response/e600_export.py
software/env/run.sh cmake -S prototypes/combined_calo -B build/combined/fc -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/combined/fc
for option in F1 F0
do
  python3 -B tools/combined_calo/forward.py "$option" "build/combined/$option/forward"
  python3 -B tools/combined_calo/assemble.py "$option"
  for stage in overlaps audit readback scan
  do
    software/env/run.sh python3 -B "tools/combined_calo/$stage.py" "$option"
  done
done
for tag in ecal hcal core F1
do
  software/env/run.sh python3 -B tools/forward_calorimeter/e600_scan.py "$tag"
done
python3 -B tools/combined_calo/reduce.py
MPLBACKEND=Agg python3 -B tools/combined_calo/figures.py
python3 -B -m unittest discover -s tools/combined_calo
```

Each geometry process owns a fresh detector singleton. Load the four
libraries in [scan.py](../../../tools/combined_calo/scan.py) before opening
`build/combined/F1/detector.xml` or its F0 counterpart. Keep the adjacent
`materials.xml`. The [assembler](../../../tools/combined_calo/assemble.py)
preserves the component detector and readout elements, namespaces the HCAL
aluminium recipe (2.700 versus 2.699 g/cm³) and isolates the forward file's
auxiliary Air and Vacuum definitions. It marks FCAL water as liquid,
correcting the standalone writer’s default solid tag for non-gases.
Density and composition are unchanged. Conflicting duplicates fail. Its
manifest records the six source files and the two outputs by SHA-256.
Regenerate all stages if sources change.

The overview also calls [barrel_gap.py](../../../tools/combined_calo/barrel_gap.py)
in a separate Python process to keep the two studies’ model imports apart.
It checks the E/600 record and samples the existing
[sector centre lines](../../../tools/hcal_response/sector_model.py) for both
ECAL sources. Panel C magnifies the radial scale. Its coloured envelopes
and dashed service proposals are drawing overlays only. To redraw from
the retained scan files, run the figure command above. No new DD4hep
assembly or transport run is needed.

## Methods and limits

* [Overlap screen](../../../tools/combined_calo/overlaps.py) checks each
  direct-daughter set once, including the world, and checks finite translations
  and proper orthonormal rotations. Seed 43, one ROOT thread. The HCAL
  factory still triggers ROOT's automatic Arb8 vertex reordering. The
  [interface controls](interfaces.md) are separate analytic bounds.
* [Mass and ID audit](../../../tools/combined_calo/audit.py) uses physical
  multiplicities on the native volume graph. LAr uses source capacities
  for clipped plates and passive pieces, native material names and densities
  and daughter subtraction. This is a ledger check. HCAL integrates disjoint
  Boolean tiles and contained recesses with the existing native helper.
  Source mass agreement requires 2 × 10⁻⁸ relative or 0.0001 g absolute.
  Forward primitives use native capacities less daughters, including
  bridge walls and water. The reduction independently sums both source
  body inventories and the annular area times centreline length of each
  straight or toroidal collector segment. The maximum discrepancy per
  material was below 2 × 10⁻⁹ g. Air navigation containers are excluded.
  Forward placement checks use a 10⁻⁷ mm centre tolerance.
* [Readback](../../../tools/combined_calo/readback.py) takes sensitive-step
  midpoints along 24 rays (six absolute η values, two signs, two azimuths)
  plus every 4,000th forward centre. It decodes ancestor tags, segments
  the local/global point and checks finite cell references. It persists
  unsigned system, raw and logical IDs and compares rows after reopening
  the ROOT file. The two LAr readouts can merge multiple raw gaps.
  This synthetic test uses no energy deposits or DDG4 event model.
* [Scan](../../../tools/combined_calo/scan.py) traces each ray from the
  origin to 12 m. Both signs include η = 0 as repeated controls. Steps
  through the world are excluded. ECAL sampling sums period pieces.
  Forward sampling sums tungsten, buffer and silica, excluding insertion
  air. Sensitive path lengths use LAr, PSHost and fused silica separately.
* [Reduction](../../../tools/combined_calo/reduce.py) uses 49 regular φ
  midpoints over a turn. It keeps 10°, 11.25°, 90°, 90.21°, 191.25°
  and 270° separate. Sampling below 10⁻⁷ X₀ counts as missing. The
  threshold for a silica crossing is 10⁻⁷ mm. Forward residuals are
  required below 10⁻⁷ in each corresponding unit. The prior F1 total
  already includes the core. Its sampling and silica columns cover only
  the collar. The core-only file supplies the remaining sampling control.
  The earlier near-vacuum analytic guard volumes are absent in the
  combined world. The results file lists the ray columns in order.
  Each median row reports the first eight columns, pooled over the
  regular azimuths and both ends at that absolute η.

The local setup warned about stale Geant4 data paths. ROOT and DD4hep
imports and geometry jobs completed. Transport and actual hit readback
require a separate verified setup.
