# Forward package in the combined calorimeter

**DRAFT / isolated PROTOTYPE · ADR-012 · 2026-12-17.** The [prototype decision](../../decisions/ADR-012-e600-f1-calorimeters.md) sets the placements and the identifier change. All coordinates here are in mm. This implementation uses the component builders at `24a6e0b15c5ae0bc3c536766c73390105e459973` and leaves their standalone exports unchanged.

## Geometry and readout

The [exporter](../../../tools/combined_calo/forward.py) records [DES-039 primitives and placements](../../../tools/forward_calorimeter/native.py) and the [E/600 coolant construction](../../../tools/forward_calorimeter/e600_native.py). It reuses the [standalone material and compact writers](../../../tools/fcal_response/export.py). The [private factory](../../../prototypes/combined_calo/Forward.cpp) instantiates that graph without changing the host world material.

Both options place the core at |z| = 4850–6650. F1 adds the complete R50–450 collar at 3950–4390. F0 omits the collar and its lines. One positive-end assembly contains the applicable components and collector segments. A proper rotation about x by π supplies the negative end. The R444 collar lines step to R294 and turn outward at 8993. The R284 core lines turn at 9053. Supply and return have separate OD6 aluminium walls and ID4 water volumes, with true radius-18 torus bends and radial endpoints at R5950. No analytical bore guards are placed in the combined detector.

Only finite fused-silica cores are sensitive. Each physical core has one unsegmented ID and its centre is the midpoint of its actual long or short interval. Silicon pixel proxies, cartridges, tungsten, cladding, insertion gaps, cold plates and structural material stay passive. This supports raw energy deposition. It omits optical fanout solids, optical transport, response calibration, electrical and purge routes, downstream machine hardware and external mounting.

## Reversible prototype identifier

| Field | Combined bits | Standalone DES-039 bits |
| --- | ---: | ---: |
| system | 0–7, value 15 | 32–39, value 10 |
| side | 8–9 | 30–31 |
| component | 10 | 22 |
| sector | 11–14 | 26–29 |
| ring | 15–16 | 24–25 |
| population | 17 | 23 |
| fibre | 18–39 | 0–21 |

Decode each field with its width and shift. Repack the same geometry fields in the other order and replace the fixed system value. The inverse map applies only to this prototype's forward collection. Side 1 is +z and 2 is −z. Component 0 denotes core and 1 denotes collar. Population 0 is long and 1 is short. Fibre is the zero-based lattice index within a component. The readout channel aggregates fibres and is kept separately.

Run `python3 -B tools/combined_calo/forward.py F1 build/combined/F1/forward` from the repository root. Substitute F0 in both places for the control. The local `cells.json` includes packed IDs, global centres, exclusive component inventories up to each collector inlet, and external water reference points. The component inventories exclude the additional bridges. The XML and cell rows are generated artifacts. Keep them out of Git.

## Isolated geometry check

With the verified project environment, run the following on macOS. Use the corresponding shared library suffix on other platforms.

```sh
software/env/run.sh cmake -S prototypes/combined_calo -B build/forward-test -G Ninja -DCMAKE_BUILD_TYPE=Release
software/env/run.sh cmake --build build/forward-test --parallel 2
for option in F1 F0; do
  software/env/run.sh python3 -B tools/combined_calo/forward.py "$option" "build/forward-test/$option" \
    --check-library build/forward-test/libnODDCombinedForward.dylib
done
```

The isolated DD4hep 1.38 / ROOT 6.40.04 checks used seed 43 and one ROOT thread. Native ID encoding, unsegmented cell closure, global centre agreement within 10⁻⁷ mm and navigation covered all 94,272 F1 fibres and 48,648 F0 fibres. Water midpoint probes covered 40 F1 and 12 F0 signed segments. Both overlap screens reported zero at 0.001 mm. The core inventory, fibre rows and core coolant midpoints agree across variants. These checks cover the isolated forward compact. The combined calorimeters require their own navigation and interference checks.
