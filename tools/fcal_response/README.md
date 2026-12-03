# Standalone FCAL deposited-energy prototype

This isolated **DRAFT / PROTOTYPE** exports the unchanged
[DES039 common body](../../docs/design/DES-039-common-forward-calorimeter.md)
for the [prospective 50 GeV protocol](../../docs/validation/fcal50/protocol.md).
It does not integrate FCAL into the production detector or grant design approval.

`export.py` executes the original `tools/forward_calorimeter/native.py`
`Builder.component` against a primitive/placement recorder. The original finite
model controls every hole and fibre, both tungsten clamshell halves, short-fibre
plugs, shell/end covers, ribs, 96 sensor cartridges and 1536 silicon pixels per
end, coldplate, and two straight aluminium/water services. The optional EM
collar, contextual guards and neighbouring detector are omitted. Dimensions,
passive hardware and material densities/compositions are preserved. The old
ROOT visualization's manually assigned reference X0 and interaction lengths
remain in `config`; native transport materials calculate their lengths from the
same elemental recipes. They are recorded separately in the native report.

The body fronts remain at |z| = 4850 mm in historical LAYOUT002. The negative
side uses Rx(pi), so local y and z reverse. This is a body-only historical fixture,
not evidence that it fits the current combined calorimeter layout. The world is
vacuum at 1e-25 g/cm3 with no field. Unfilled clamshell seams contain this vacuum;
the source analytic model's `seam_air` key denotes their geometric path length
and is not an added material in transport.

Each of the 24,324 physical quartz cores per end is sensitive, with one FCALHits
collection and NoSegmentation. Physical volume ancestry preserves the source
descriptor exactly:

```
fibre:22,component:1,population:1,ring:2,sector:4,side:2,system:8
```

System is 10, component is 0, side is 1/2, and population is 0 (L)/1 (S).
`fibre` retains the original zero-based source index. Raw energy deposition in
these cores is not Cherenkov light yield, collection efficiency or a digitized
signal. Buffers, holes and all sensor hardware are passive.

```sh
python3 -B tools/fcal_response/export.py --output build/fcal-response/geometry
python3 -B -m unittest discover -s tools/fcal_response -p 'test_*.py' -v
software/env/run.sh cmake -S prototypes/fcal_response -B build/fcal-response/factories -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/fcal-response/factories --parallel 3
software/env/run.sh python3 -B tools/fcal_response/native.py \
  --directory build/fcal-response/geometry \
  --library build/fcal-response/factories/libnODDFCALResponsePrototype.dylib \
  --output build/fcal-response/native-geometry.json
```

Use the platform's actual library suffix. Follow the existing acts-spack
preflight and `software/env/run.sh`; these commands do not install dependencies.
All XML, expected cell tables, libraries, native reports and bulky logs remain
local under ignored `build/`.

`expected.json` schema 1 contains the unchanged model configuration and source
inventory, source/export hashes, exact logical `shapes[]` and placements, and
`cells[]` with canonical ID, side, sector, ring, population, fibre, channel,
world/body/core-local centre, world axis, physical core radius/length and volume
name. `physical_counts_per_end`, `exclusive_role_mm3_per_end` and
`exclusive_material_mm3_per_end` include actual placement multiplicity and
subtract nested daughter capacities. `source_revision` identifies the assigned
source revision; `execution.commit` and `execution.dirty` describe the actual
working tree independently.

The native audit checks every logical primitive, direct placement, material
density/atomic composition, sensitivity and copy number; expands all 48,648 core IDs and centres;
checks NoSegmentation ID closure; compares exclusive inventories and masses; checks each
distinct mother at 1e-5 mm; and compares 30 finite native rays against the
independent original analytic model. A successful report requires a clean
process exit as well as `status: PASS`. Geant4 conversion and stepping have
their separate [transport audit](../../software/analysis/fcal_response/README.md).

For geometry-only fixed-direction probes, `native.py --rays file.json` accepts
a list, or `{"rays": [...]}`, of objects with `name`, `origin_mm`, and `direction`
vectors. Alternatively provide `eta` and `phi_rad` for an IP ray. Vectors are
normalized; lengths are mm. `--skip-rays` suppresses the default rays while
retaining the supplied list. `--skip-overlaps` is only a diagnostic shortcut.
The public `trace(manager, dd4hep, origin, direction, max_length_mm=9000)` helper
returns actual material path totals, `source_sampling_paths_mm` using the five
original analytic keys, `quartz_paths_mm_by_population` (L/S), crossed side/fibre
pairs, and boundary step count. `seam_gap_vacuum_mm` states the vacuum meaning of
the historical `seam_air` alias. These rays are geometry checks, not shower or
optical containment evidence.
