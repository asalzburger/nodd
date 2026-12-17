# HCAL last-row cooling and service-face fixture

**DRAFT / isolated PROTOTYPE · 2026-12-17 · SECTOR-HCAL**

Input revision `c938c9a2625ad4adee386809ff17a74e418e9537`. This note precedes the
[implementation](../../../tools/hcal_response/sector_hcal.py). It develops the
HCAL endpoint of the [coupled interface study](../coupled-calorimeters/interfaces.md)
for C/D at barrel half-length H=6000 mm and E at H=5740 mm. It is a geometric
connection/reservation fixture, not a selected cooling circuit or installed
collector. Existing cassettes, materials and configuration are unchanged.

**Model facts:** the [common cassette](../../design/DES-036-hcal-common-readout-module.md)
has two 240 mm Ti/water branches, OD/ID 2/1.6 mm, at local x=−93/+93 and radial
depth8.5 mm. Each [edge cassette](../../design/DES-046-hcal-sector-edge-coverage.md)
has one such branch per PCB at its actual board x coordinate. Inlet/outlet are
local y=−120/+120. The source model leaves 20 mm between axial rows, a 20 mm end
flange and 80 mm between the most displaced last cassette and its inner face.
The local service connectors are proxies with no qualified pinout or cable path.

## Proposed connection and dimensions

Use x tangential to one sector, r radial apothem, and u=abs(z) outward at each
end. **Proposed nODD design choice**

Connect each fixed layer/column/PCB branch
in series across the barrel rows, joining existing tube endpoints across each
20 mm row gap. Supply enters the negative end; return leaves the positive end.
This avoids inventing an axial bypass through the 12 mm cassette or its1 mm
interlayer installation gap. Both ends therefore have real outward-facing ports,
but are different fluid roles. A same-end supply/return topology remains a separate design alternative.

Continue each outermost actual 2 mm tube through a proposed 6 mm flange bore to a
layer collector at u=H+65. Retain the actual layer x phases and edge-board
positions. Proposed headers have OD/ID 12/10 mm; a representative radial trunk
has OD/ID 90/80 mm, x=0, u=H+65, spanning r3130–5950. These diameters are geometric
study choices, with no selected wall material, rating or joint design. Intentional
tee junctions are graph connections; no native Boolean or sealed fittings are
claimed. Twenty-two branches per end lie within the central trunk footprint.
They terminate at its near cylindrical surface as direct compound-manifold feeds,
rather than passing through it to a separate layer header. Header/trunk junctions
remain an intended compound manifold needing native construction. External 2 mm
continuations inherit a size reference, not an installed material inventory.

| Feature | Dimension / purpose |
| --- | --- |
| Source layer carrier fronts | r=3160+43×layer, layer 0…59 |
| Cooling axes | r=3168.5+43×layer; actual common/edge x coordinates |
| Actual last ports to outer flange | 100/140/180/220 mm, depending on phase and end |
| Flange | u=H−20…H; new 6 mm bores around 2 mm tubes |
| Layer collector | u=H+65;12/10 mm; radial pitch 43 mm |
| Radial trunk | u=H+65±45, r3130–5950;90/80 mm |
| Connector reservation per layer | 20 mm radial ×40 mm tangential ×20 mm axial block at H+5…25, between the two rightmost tube axes |
| Disconnect/access reservation | same gap;36 mm radial ×80 mm tangential at H+80…115 |
| Support-foot reservation per layer | between the two leftmost axes;16 mm radial ×20 mm tangential at H+110…120 |
| Maximum reserved outward depth | **120 mm**, including supports/access; nominal pipe trunk ends at H+110 |

The 120 mm fixture is derived from a 90 mm trunk centred 65 mm beyond H plus 10 mm
for a proposed support-foot depth, rather than chosen as an accepted minimum.
It occupies part of the 500 mm ECAL/HCAL service window. The coordinator checks
ECAL sweeps against the conservative whole radial HCAL face through H+depth;
passing this screen cannot establish individual 3D packing or installation.
Layer headers and the main trunk intentionally join. Access and support boxes
are exclusions/reservations without invented material, mass or proven stiffness.
The flange bores are proposed penetrations; no unmodified flange fit is claimed.

## Capacity and adverse operating inputs

**Inferences from all 60 layers:** one last row contains 237 common and 120 edge
cassettes with623 cooling branches. The same number occurs at both ends. C/D
have 45 rows and E 43; all source tiles, PCBs and shared-interface heat are counted.
The module reports last-row heat separately from the much larger complete
series-fed sector load. Supply and return carry the full sector flow; dividing
that load between the two ends would under-size the circuit.

| One sector, all 60 layers | C/D, 45 rows | E, 43 rows |
| --- | ---: | ---: |
| Last-row branches / flange bores per end | 623 | 623 |
| New between-row connections | 27, 412 | 26, 166 |
| Nominal /100 µA /1 mA sector heat [kW] | 87.797 /91.534 /125.857 | 83.895 /87.466 /120.263 |
| Corresponding ideal water flow [kg/s] | 4.201 /4.380 /6.022 | 4.014 /4.185 /5.754 |
| Longest branch including end continuations [m] | 12.130 | 11.610 |
| Largest nominal branch pressure examples [bar] | 14.48–36.19 | 12.65–31.63 |
| Largest 1 mA branch pressure examples [bar] | 27.16–67.91 | 23.74–59.35 |

The pressure ranges use only the hypothetical factors below. They indicate that
this series connection is hydraulically demanding; no chosen pressure limit or
qualified tube/joint rating exists. The many between-row connections also need
leak isolation and reliability assessment. The nominal last-row-only heat is
1.951 kW, not the 87.797/83.895 kW of the whole series-fed sector.

Use the existing 2 µA, 100 µA and 1 mA per SiPM scenarios, 42 V bias, 90% conversion,
cp 4180 J/(kg K) and 5 K total water rise. These are inherited planning conditions.
Heat division equally between a cassette's branches is a new screening
approximation; actual thermal coupling is unverified. No hydraulic capacity or
component rating is supplied by the ideal flow. Repacking row count changes
connected series heat and pressure requirements, not the source pipe diameter.

The code retains water velocity and `L/D × rho v²/2` for each full series path,
plus pressure examples using an explicitly hypothetical Darcy factor 0.02–0.05.
Density 1000 kg/m³ is a water-equivalent arithmetic assumption. These examples
exclude minor losses, couplings and headers; they are not a sourced friction
correlation or pressure-rating test. High values are an adverse result requiring
parallelisation, larger branches or another circuit design. The series topology
must not be selected merely because its geometric endpoints connect.

## Required checks and open decisions

The implementation checks all 60 layers, both signed ends, exact source-port
transforms, flange-hole spacing, retained row/flange margin, header pitch and
sector-face clearance, unique connection IDs, finite geometry and JSON output.
The common source handoffs are read from its built inventory; edge endpoint
algebra follows [edge_units.py](../../../tools/hcal_response/edge_units.py).
No native runtime is needed for these source-level checks.

Actual checks for both H values passed: 60 layers, 1246 signed ports, 80 mm minimum
last-row/flange clearance and 623 branches/end. Minimum branch-axis pitch is
93.399 mm; proposed 6 mm flange bores retain17.080 mm to the sector face. Header
end caps retain9.483 mm to the sector face and neighboring radial headers31 mm.
Axis-aligned capsule-to-box checks found zero connector/access/support conflicts
with pipes and zero positive-volume box/box overlaps; their minimum pipe gap is
9 mm. These checks exclude intentional compound-manifold fluid junctions, native
tee shapes and any unmodeled reinforcement. Finite JSON, invalid-half guards,
local links and whitespace were checked.

Remaining gates are a viable hydraulic circuit and differential-pressure budget;
selected fittings/seals and manifolds; material/mass and native tee geometry;
flange reinforcement, plate/frame loads and withdrawal sequence; electrical cable
and connector routing; water quality/leak isolation and instrumented balancing;
and joint packing with ECAL, endcap and external receiving services. The existing
2 mm edge guide remains unqualified as a structural plate support. Human design
and engineering sign-off remain open.
