# Cold-side ports and intervention

**DRAFT / isolated PROTOTYPE · DES-032/033 · 2026-12-17.** The C, D and E endcaps move as packages. All dimensions below are in mm. Use outward `u = |z|` at the barrel and `u = |z| − warm rear` at the endcap. Add 5660 for C/E or 5920 for D to recover absolute endcap positions. Mirror the physical feeds to the other end. The following screens describe one station before any holes are cut.

## Evidence and trial

**Model facts at `c938c9a2625ad4adee386809ff17a74e418e9537`.** The [restored dimensions](../../../tools/lar_calorimeter/gap400-prototype.json) override the older bank and tube radii in the [service budget](../../../tools/lar_calorimeter/services.json) through the [exporter](../../../tools/lar_calorimeter/compact_prototype.py). The [barrel](../../../tools/lar_calorimeter/barrel_services.py) and [endcap](../../../tools/lar_calorimeter/endcap_services.py) builders place full wet board envelopes, support and bare OD20/ID18 nitrogen branches. [Barrel](../../../tools/lar_calorimeter/barrel_geometry.py) and [endcap](../../../tools/lar_calorimeter/endcap_geometry.py) walls close the cryostats. The external routes in the [earlier screen](../coupled-calorimeters/interfaces.md) were reservations.

**Proposed nODD design choice.** Use separate constant-azimuth bends of radius 400. From u3000 the barrel follows R2547 axially for 100 before the first bend at u3100. Start the radial endcap feed at R2639.5, u−300, 25 upstream of the −275 control to improve rear corner clearance. Size a separate wall opening for each swept envelope, preserving all counts and bore demands. The table gives the union in u for the largest OD100 case, before adding any flange or tolerance. These projected windows do not define a single slot through the vessel.

| Boundary | Barrel R | Barrel u | Endcap R | Endcap u |
| --- | ---: | ---: | ---: | ---: |
| Cold Al | 2560–2590 | 3000–3374.0 | 2800–2850 | −320.4 to −179.6 |
| Vacuum | 2590–2639 | 3000–3428.1 | 2850–2899 | −297.7 to −134.9 |
| Warm Al | 2639–2641.7 | 3266.2–3430.6 | 2899–2949 | −267.6 to −63.4 |

**Inference.** In the bend plane take the annulus of radii 400 ± jacket radius about (R2947, u3100) or (R2639.5, u100), clipped at the bend start, plus the barrel straight inlet. Intersect its two edges with each radial interval. The projected u extrema occur in this plane since rotating a point around the beam axis away from the route increases its distance to the centreline. A conservative angular half-width at a wall of inner radius R is `asin(jacket radius / R)`. Keep the azimuth of each route. Deduplicate wall intersections before material accounting.

The endcap cold, vacuum and exterior back corners are (2850, −150), (2899, −100), (2949, 0). Subtract their distances to the arc centre from 400 and then subtract 50. The remaining OD100 margins are 23.18, 22.37 and 24.75. At −275 these become 3.68, 6.54 and 16.21. Neither nominal sweep cuts a rear face. The full rear support occupies R400–2800 and u−390 to −360. At −300 the inlet leaves only **10** to this plate, versus 35 for the control. A uniform additional 20 fails here, even though the side corners now clear it. Study a locally thinner insulated launch or a reinforced recess before assigning a uniform tolerance. Retain the unmodified plate as the failed clearance control.

## Cold hardware and proposed work

**Inference.** Track all 35 × 75 × 350 board envelopes, including corners. Barrel bank 2 reaches R2521.53 at (2490, ±397.5) in the station frame. Only its u3000 row can touch the proposed jacket. Its u2825–3175 extent contains the start disk. All board points lie inside R2547, so their transverse distance to the outward centreline increases thereafter. At u3325 the OD100 inner edge has already reached R2557.29. The H-rings at u3250 and 3750 stop at R2475, at least 22 below the lowest jacket radius. The end-bath boards lie beyond the sweep through the vessel. Endcap boards end by R2565.98, below the radial start. The support and pipes still require their own checks.

**Proposed nODD design choice.** Clear all ten outer-bank u3000 slots per station even if only a subset is struck. Keep the other banks and the H-rings. Split the central row equally between ends. This leaves `7×30 + 15 + 6 − 10 = 221` board positions per barrel station or 113152 channels versus 93750 required. The endcap retains `3×33 = 99` positions or 50688 channels versus 40625 required. Both use 512 channels per board. Reterminate affected channels and verify local fan-out, heat paths and cable lengths. Retiring ten slots removes 1.73534 L of solids per station, from ten times `348 × 73 × (1.6 + 0.105 + 5) + 8 × 20 × 20 × 1` mm³. The rest of the wet slot was already LAr. A capacity bound alone does not demonstrate that redistribution. Keep the original full service demand for the route test.

The barrel OD20 branch at R2547 leaves **3** to the cold wall. An OD80 or OD100 jacket starting there projects **27 or 37** into the wall region already at u3100. It needs a formed nozzle and a cutout, or a smaller wet transition before the external insulation. For a nitrogen test stub, keep ID18/OD20 through a pressure sleeve, thermally isolate the vacuum crossing and start the full jacket only after R2711.7 (u3423.47), giving 20 radial clearance outside R2641.7 even for OD100. This is a trial transition point. Do not reduce any LAr or cable requirement to the nitrogen bore.

Collect the three bare barrel branches per station upstream of u3000. Treat the continuing pieces through u3905 as cooling circuits requiring a parallel supply and return or a new end header. On the endcap bring the three radial branches to a takeoff before R2639.5 and recheck the lost cooling span to R2775. Resolve each supply and return separately. A clash can only be removed by an explicit termination or reroute. The [port calculation](../../../tools/hcal_response/sector_ports.py) reports finite branch conflicts by local branch index −1, 0, +1 at −7.5°, 0°, +7.5°. No header, bellows, gland, weld, insulation or manifold has been credited as fitting. Terminate warm water at a warm heat exchanger and electrical and optical circuits at hermetic feedthroughs. The common full-envelope sweep tests the space needed at these ports.

Separate pressure and vacuum seals, thermal breaks, relief paths and a reinforced load path around the holes remain open. Replace displaced Al, vacuum and bath volumes exactly once in a connected model. Subtract only the exclusive board contents where boards move, refill vacated wet space with LAr, and debit removed pipe steel and nitrogen before adding the replacement headers. Repeat interference, contraction, flow, thermal, material and response checks before design selection.

### Station results for C, D and E

**Inferences from the [station generator](../../../tools/hcal_response/sector_model.py)** with 4 mm spacing, before intervention. The three endcap positions share these local checks. The barrel board column numbers are zero-based, in bank 2 at u3000 (row 13 on +z, row 1 on −z). The branch numbers use local station axes on each side.

| Station | Barrel columns struck | Barrel branch conflicts | Endcap branch conflicts at −300 | Endcap control at −275 |
| --- | --- | --- | --- | --- |
| Ordinary | None | Loom 0 | None | None |
| Barrel utility | 0, 1, 2, 7, 8, 9 | Loom 0 and N2-out +1 | None | N2-in −1 |
| Endcap utility | 0, 1, 9 | Loom 0 and N2-in −1 | None | N2-out +1 |

No nominal sweep reaches the H-rings, endcap boards or rear plate. For barrel branches the transverse distance is smallest on the axial approach. For endcap branches the code bounds distance from each arc interval to the finite, flat-ended OD20 cylinder at u−219, R420–2775. It bisects ambiguous intervals and counts any unresolved contact at 0.001 mm arc length as blocked. A clear branch still needs an actual coupling. The jacket screen by itself gives no seal, structural, hydraulic or shower qualification.
