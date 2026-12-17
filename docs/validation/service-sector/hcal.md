# HCAL last-row cooling and service-face fixture

**DRAFT / isolated PROTOTYPE · 2026-12-17 · SECTOR-HCAL**

Input revision `c938c9a2625ad4adee386809ff17a74e418e9537`. This note precedes the
[implementation](../../../tools/hcal_response/sector_hcal.py). It develops the
HCAL endpoint of the [coupled interface study](../coupled-calorimeters/interfaces.md)
for C/D at barrel half-length H=6000 mm and E at H=5740 mm. It is a geometric
connection/reservation fixture, not a selected cooling circuit or installed
collector. Existing cassettes, materials and configuration are unchanged.

**Model facts:** the [common cassette](../../design/DES-036-hcal-common-readout-module.md)
has two 240 mm Ti/water branches, OD/ID2/1.6 mm, at local x=−93/+93 and radial
depth8.5 mm. Each [edge cassette](../../design/DES-046-hcal-sector-edge-coverage.md)
has one such branch per PCB at its actual board x coordinate. Inlet/outlet are
local y=−120/+120. The source model leaves20 mm between axial rows, a20 mm end
flange and80 mm between the most displaced last cassette and its inner face.
The local service connectors are proxies with no qualified pinout or cable path.

## Proposed connection and dimensions

Use x tangential to one sector, r radial apothem, and u=abs(z) outward at each
end. **Proposed nODD design choice:** connect each fixed layer/column/PCB branch
in series across the barrel rows, joining existing tube endpoints across each
20 mm row gap. Supply enters the negative end; return leaves the positive end.
This avoids inventing an axial bypass through the12 mm cassette or its1 mm
interlayer installation gap. Both ends therefore have real outward-facing ports,
but are different fluid roles. A same-end supply/return topology remains a new
design alternative, not a capability of this fixture.

Continue each outermost actual2 mm tube through a proposed6 mm flange bore to a
layer collector at u=H+65. Retain the actual layer x phases and edge-board
positions. Proposed headers have OD/ID12/10 mm; a representative radial trunk
has OD/ID90/80 mm, x=0, u=H+65, spanning r3130–5950. These diameters are geometric
study choices, with no selected wall material, rating or joint design. Intentional
tee junctions are graph connections; no native Boolean or sealed fittings are
claimed. External2 mm continuations inherit a size reference, not an installed
material inventory.

| Feature | Dimension / purpose |
| --- | --- |
| Source layer carrier fronts | r=3160+43×layer, layer0…59 |
| Cooling axes | r=3168.5+43×layer; actual common/edge x coordinates |
| Actual last ports to outer flange | 100/140/180/220 mm, depending on phase and end |
| Flange | u=H−20…H; new6 mm bores around2 mm tubes |
| Layer collector | u=H+65;12/10 mm; radial pitch43 mm |
| Radial trunk | u=H+65±45, r3130–5950;90/80 mm |
| Connector reservation per layer | right-side20 mm radial ×40 mm tangential ×20 mm axial block at H+5…25 |
| Disconnect/access reservation | right-side36 mm radial ×80 mm tangential at H+80…115 |
| Support-foot reservation per layer | left-side16 mm radial ×20 mm tangential at H+110…120 |
| Maximum reserved outward depth | **120 mm**, including supports/access; nominal pipe trunk ends at H+110 |

The120 mm fixture is derived from a90 mm trunk centred65 mm beyond H plus10 mm
for a proposed support-foot depth, rather than chosen as an accepted minimum.
It occupies part of the500 mm ECAL/HCAL service window. The coordinator checks
ECAL sweeps against the conservative whole radial HCAL face through H+depth;
passing this screen cannot establish individual3D packing or installation.
Layer headers and the main trunk intentionally join. Access and support boxes
are exclusions/reservations without invented material, mass or proven stiffness.
The flange bores are proposed penetrations; no unmodified flange fit is claimed.

## Capacity and adverse operating inputs

**Inferences from all60 layers:** one last row contains237 common and120 edge
cassettes with623 cooling branches. The same number occurs at both ends. C/D
have45 rows and E43; all source tiles, PCBs and shared-interface heat are counted.
The module reports last-row heat separately from the much larger complete
series-fed sector load. Supply and return carry the full sector flow; dividing
that load between the two ends would under-size the circuit.

Use the existing2 µA,100 µA and1 mA per SiPM scenarios, 42 V bias, 90% conversion,
cp4180 J/(kg K) and5 K total water rise. These are inherited planning conditions.
Heat division equally between a cassette's branches is a new screening
approximation; actual thermal coupling is unverified. No hydraulic capacity or
component rating is supplied by the ideal flow. Repacking row count changes
connected series heat and pressure requirements, not the source pipe diameter.

The code retains water velocity and `L/D × rho v²/2` for each full series path,
plus pressure examples using an explicitly hypothetical Darcy factor0.02–0.05.
Density1000 kg/m³ is a water-equivalent arithmetic assumption. These examples
exclude minor losses, couplings and headers; they are not a sourced friction
correlation or pressure-rating test. High values are an adverse result requiring
parallelisation, larger branches or another circuit design. The series topology
must not be selected merely because its geometric endpoints connect.

## Required checks and open decisions

The implementation checks all60 layers, both signed ends, exact source-port
transforms, flange-hole spacing, retained row/flange margin, header pitch and
sector-face clearance, unique connection IDs, finite geometry and JSON output.
The common source handoffs are read from its built inventory; edge endpoint
algebra follows [edge_units.py](../../../tools/hcal_response/edge_units.py).
No native runtime is needed for these source-level checks.

Remaining gates are a viable hydraulic circuit and differential-pressure budget;
selected fittings/seals and manifolds; material/mass and native tee geometry;
flange reinforcement, plate/frame loads and withdrawal sequence; electrical cable
and connector routing; water quality/leak isolation and instrumented balancing;
and joint packing with ECAL, endcap and external receiving services. The existing
2 mm edge guide remains unqualified as a structural plate support. Human design
and engineering sign-off remain open.
