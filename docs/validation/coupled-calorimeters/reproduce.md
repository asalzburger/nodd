# Reproduce the five-pair material comparison

**PROTOTYPE · DES-032/046**. Use the scripts from this change with the model inputs at `7221ea21b2c928ea45f8720045b4397e2154e8f4`. Run from the checkout root, with a fresh ignored `build/coupled` directory. The [receipt](results.json) contains the script fingerprints, native compact, material and local library hashes, scan checksums, software versions, counts, probes and summaries. Compiled library fingerprints can vary by platform and build path.

## Build and scan

The recorded macOS run used the existing ACTS Spack environment via [run.sh](../../../software/env/run.sh), DD4hep 1.38, ROOT 6.40.04 with PyROOT/Cling and Python 3.14.10. The exporter uses standard-library Python. Plotting used Python 3.14.5 with NumPy 2.5.4 and Matplotlib 3.11.2. No random draws or Geant4 data are needed. Use the existing plotting environment for the last two commands.

```sh
set -e
software/env/run.sh cmake -S prototypes/calorimeter -B build/coupled/ec -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/coupled/ec --parallel 3 --target nODDLArBarrelPrototype nODDLArEndcapPrototype
software/env/run.sh cmake -S prototypes/hcal_response -B build/coupled/hc -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/coupled/hc --parallel 3
python3 -B tools/hcal_response/coupled_geometry.py
for tag in e400 e660 e1000 h5740 h6000 h6260
do
  software/env/run.sh python3 -B tools/hcal_response/coupled_scan.py "$tag"
  software/env/run.sh python3 -B tools/hcal_response/coupled_scan.py "$tag" --stress
done
export MPLBACKEND=Agg
python3 -B tools/hcal_response/coupled_maps.py
python3 -B tools/hcal_response/coupled_rz.py
```

Both plotting commands generate PNG previews and standalone SVG figures in [figures](figures). The [SVG exporter](../../../tools/hcal_response/coupled_svg.py) uses Matplotlib paths for the outlines, labels and curves. For the maps it draws equally coloured runs of the original 401 × 97 grid as vector strokes, reuses identical grids and clips the forward panels to the plotted range. Masked bins remain transparent. No raster image is embedded. A fixed SVG hash salt and omitted creation date keep repeat exports stable in the recorded environment.

The R–Z script runs independently of native exports and checks the five rows against the plan, layout records and packing model. The [summary test](../../../tools/hcal_response/test_coupled_maps.py) requires only the committed files and standard-library Python.

```sh
python3 -B tools/hcal_response/test_coupled_maps.py
```

Full maps, displaced-origin and rotation studies require the local scans. Preserve large XML, material tables, per-ray text files and logs under the ignored build tree. No generated detector or raw scan belongs in the PR.

## Calculation and checks

1. [Export](../../../tools/hcal_response/coupled_geometry.py) the existing restored ECAL and 400 mm variant. For D, derive 660 mm from the same side-route specification, with the appropriate 6000/6500 mm HCAL references. Only the local solids enter the navigator. B/C/E share one 400 mm geometry because the external HCAL references in that ECAL reservation do not construct material. Rebuild the HCAL sector packing and endcap poses at each H, retaining the same finite plates, supports, tile cores and edge cassettes. Compare the separate service reservations in [interfaces.md](interfaces.md).
2. [Trace](../../../tools/hcal_response/coupled_scan.py) each standalone native model in a separate process. Follow straight unit vectors from the origin until world exit or 12 m, beyond the most distant HCAL corner. Reject invalid steps, material lengths, missing classified solids or more than 100,000 steps. At each boundary sum the exclusive current material length divided by its ROOT radiation length or nuclear interaction length. Exclude world material. Sensitive lengths use the native DD4hep sensitivity flag. The ECAL sampling names come from the source pieces and all three wheels. The structure sum covers warm/cold walls, rings, rear and wheel supports. Local service material covers cold boards and cooling walls and fluid. The residual liquid in wet board envelopes stays in the total. The upstream integral stops at first sampling and is masked for absent sampling.
3. The ECAL maximum radius of 2949 mm is inside the HCAL barrel front apothem of 3130 mm. Both barrel and endcap ECAL packages end before the first HCAL endcap in every pair. Thus the two non-world path sums can be added for the same ray without double counting. This construction does not test connected volumes, navigation between systems or shared readout. The largest axial vertex shift is 20 mm and the rotation preserves these separations.
4. Use signed η = −4 + 0.02i for i = 0…400 and φ = 360°(j + 0.5)/97 for j = 0…96. This prime count avoids locking the grid to the sector period. Display nearest samples without smoothing, with half-step η edges at ±4.01 and φ edges at 0° and 360°. The 21 additional global φ values per η are listed in the receipt. The 10° control, 0.001° and 180.001° utility probes, and the two 9-point seam sweeps do not enter regular-grid medians or counts. The z₀ = ±20 mm and +11.25° HCAL rotation trials each repeat the full regular grid. Rotation evaluates HCAL at φ − 11.25° with ECAL fixed. No symmetry folding or event weights are applied.
5. [Reduction](../../../tools/hcal_response/coupled_maps.py) checks coordinates, nonnegative finite integrals, sampling and passive partitions, common-component profile identities and the [independent steel intervals](protocol.md) at η = 0, 0.94, 1.30 and 4.00 within 0.00001 mm. The η = 5 analytic cross-check lies outside the grid. For the 405 [ECAL rays](../lar-gap400/material-rays.json) compare total X₀, λᵢ and active mm. For the 88 [HCAL rays](../hcal50-edge/native.json) compare λᵢ and steel mm. Maximum absolute discrepancies were below 7 × 10⁻¹³ in the respective units, with an absolute guard of 10⁻⁶. Source hashes of the reference compacts match the retained native records.
6. ROOT reported vertex reordering in HCAL Arb8 construction. These are existing factory shapes. The reference replay and plate checks test their traced depths. No new full overlap, mechanical, transport, ID or hit audit is claimed. The local shell reported process-inspection restrictions and a missing Geant4 dataset path. Neither was needed for DD4hep/TGeo tracing. A transport campaign needs its own environment preflight.

All minima, counts and medians are deterministic finite-sample summaries. The scans leave continuous-angle minima, construction tolerances and statistical shower performance unresolved.
