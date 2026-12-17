# Reproduce the E/600 forward scan

Use a clean ignored `build/e600` directory in this checkout. Inputs descend
from `a145c72383c5091dc8860cdd1d386523de29aaf6`. Run the native parts in
the existing DD4hep 1.38 / ROOT 6.40.04 environment. The local runtime used
Python 3.14.10, CMake and Ninja. Run the last two analysis scripts in the
existing NumPy 2.5.4 / Matplotlib 3.11.2 environment. No transport datasets
are used. Allow separate processes for the geometry managers.

```sh
set -e
software/env/run.sh cmake -S prototypes/calorimeter -B build/e600/ec -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/e600/ec --parallel 3 --target nODDLArBarrelPrototype nODDLArEndcapPrototype
software/env/run.sh cmake -S prototypes/hcal_response -B build/e600/hc -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/e600/hc --parallel 3
python3 -B tools/hcal_response/e600_export.py
for tag in ecal hcal core F1 F2 F3
do
  software/env/run.sh python3 -B tools/forward_calorimeter/e600_scan.py "$tag"
done
python3 -B tools/forward_calorimeter/e600_reduce.py
MPLBACKEND=Agg python3 -B tools/forward_calorimeter/e600_figures.py
python3 -B -m unittest discover -s tools/forward_calorimeter -p 'test_*.py'
```

### Construction and checks

1. The [exporter](../../../tools/hcal_response/e600_export.py) reads the
   E-600 record and rebuilds 43 barrel rows and both HCAL endcaps. Only
   the physical ECAL solids come from the 400 mm export. Its historical
   HCAL reservation builds no solids. The E-600 placement supersedes it.
   The unchanged HCAL factory reports the same Arb8 vertex reordering as
   [the earlier scan](../coupled-calorimeters/reproduce.md).
2. The [forward builder](../../../tools/forward_calorimeter/e600_native.py)
   instantiates the [DES-039 geometry](../../../tools/forward_calorimeter/native.py)
   in ROOT. Retain tungsten halves, finite long/short holes, silica,
   buffers, housing, pixels, cold plates and coolant. Use Rx(π) at negative z.
   Fit OD6/ID4 aluminium and water tubes with 18 mm centreline tori to the
   actual takeoffs. Turn the R294 and R284 lines at 8993 and 9053.
   The outer line reaches R5950 at 9011 and the inner one at 9071.
   Check each component against the source volume and mass ledger, probe
   both ends of the assembly and run overlap searches. No detailed fittings,
   fibre fanout material, cables, mounting hardware, radiation shielding,
   pipe continuation or other upstream detectors enter these integrals.
3. The [navigator](../../../tools/forward_calorimeter/e600_scan.py) starts at
   the origin. Use 281 absolute η values from 2.60 through 5.40 in 0.01 steps
   at each sign and φ = 360°(j + 0.5)/49, j = 0…48. Extra probes at
   10°, 11.25°, 90°, 90.21°, 191.25° and 270° stay out of the regular sample.
   All six runs have 30,910 rays each. For every boundary step, accumulate
   exclusive material length over X₀ and nuclear interaction length, excluding
   the world. Air and guard media in the forward fixture have negligible
   weight with reference lengths of 10¹² mm. Compare native FCAL sampling X₀
   and silica length to the independent finite-cylinder calculation on six
   η values and all extra angles at each end. Maximum absolute residual is
   below 7 × 10⁻¹¹ in the respective units.
4. The [reduction](../../../tools/forward_calorimeter/e600_reduce.py) checks
   scan hashes and exact direction alignment. Sum ECAL, HCAL and **one**
   forward fixture. F1–F3 already include the common core in their totals.
   For EM sampling alone add ECAL endcap blade pieces, the collar matrix
   and the core matrix, including silica and buffer. Exclude HCAL and
   passive structure from that diagnostic. Retain the two signs for the
   maps and pool the 98 regular rays per |η| for medians. The zero-path
   threshold is 10⁻⁷ X₀ or mm. Insertion air contributes no sampling depth.
5. For F3, clip each native ECAL step to the intersection of R301–569
   and |z| 4500–5010. Subtract only its intersecting fraction and add the
   six non-overlapping aluminium pieces in [the receipt](results.json).
   Restore the radial and axial skins and leave vacuum and bore regions
   without mass. A rectangular annulus [a,b] × [u,v] contributes
   max(0, min(v,b sinh|η|) − max(u,a sinh|η|)) / tanh|η| millimetres.
   The vacuum step and displaced sampling require a future vessel model.
6. The [plots](../../../tools/forward_calorimeter/e600_figures.py) show
   unsmoothed grids with common scales, clipped at the indicated maxima.
   All SVGs use vector paths. Large XML, binaries and individual ray files
   remain under the ignored build tree. Offline tests use the committed
   summary and local model inputs. A fresh native run is required to
   regenerate the full maps.
