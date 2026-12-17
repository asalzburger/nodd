# Joint ECAL and HCAL optimisation for a reduced barrel–endcap gap

**DRAFT · 2026-12-16 · DES-032/033 and DES-045/046**

The proposed decision covers one calorimeter layout, including its service routes and the forward interface under DES-039 and ADR-010. The working ECAL export still selects [1000 mm](../../../detector/config/ecal-baseline.json). No new layout has been selected.

**Develop the 400 mm ECAL gap together with a shorter HCAL barrel and inward HCAL endcaps.** Start with a 600 mm inward ECAL shift and a 520 mm inward HCAL shift on each side. Compare this pair with less compact arrangements before committing to either subsystem. The design must have space for both systems’ services and acceptable electromagnetic and hadronic response along the same particle trajectories.

## What moves together

The [400 mm prototype](DES-032-gap400-prototype.md) keeps the ECAL barrel warm end at |z| = 4100 mm. Its endcaps move as complete packages, preserving 650 mm of sampling. Axial separation between sampling bounds falls from 1300 to 700 mm. Particles from the interaction point see different material and active paths depending on direction.

The [HCAL feasibility study](DES-046-axial-compaction-screen.md) supplies a starting geometry for the pair. Shorten the barrel symmetrically by repacking whole rows and move both endcaps and the service exits inward. Keep the initial [60-layer stack](../DES-045-hcal-restored-ecal-pion50.md), radii, [sector-edge hardware](../DES-046-hcal-sector-edge-coverage.md) and sampling choices fixed so the first scan isolates placement and packing. Include changes to supports, services and the forward transition in each candidate.

[View the dimensioned proposal and service spaces](../../layouts/figures/LAYOUT-002-HCAL-compact-services-rz.svg)

## First comparison

All positions are absolute z in mm. Rows count axial HCAL barrel rows. The last column measures the reduction across **both ends of the HCAL envelope** relative to the reference. The length of the complete detector also depends on the outer systems.

| Layout | ECAL warm gap | ECAL endcap | HCAL barrel end | HCAL endcap | Rows | ECAL rear to HCAL front | Length saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reference dimensions | 1000 | 5100–6260 | 6260 | 6760–9350 | 47 | 500 | 0 |
| Translation control | 400 | 4500–5660 | 6260 | 6760–9350 | 47 | 1100 | 0 |
| Intermediate HCAL | 400 | 4500–5660 | 6000 | 6500–9090 | 45 | 840 | 520 |
| Intermediate pair | 660 | 4760–5920 | 6000 | 6500–9090 | 45 | 580 | 520 |
| **First compact pair** | **400** | **4500–5660** | **5740** | **6240–8830** | **43** | **580** | **1040** |

**Recorded model facts.** The [restored ECAL selection](ECAL-baseline-selection-2026-11-18.md) and [HCAL configuration](../../../tools/hcal_response/config.json) give the reference dimensions. The [composite drawing](../../layouts/LAYOUT-002-tracker-3t-lar.md) shows the translation control. Both are starting combinations of separately studied components. Each needs its own combined simulation.

**Proposed nODD design choices.** Use fixed HCAL only to isolate ECAL translation. Compare the three 400 mm rows to measure the effect of HCAL placement and repacking. Compare the two 45-row cases to test the cost of opening the ECAL gap at the same HCAL length. The 660 mm gap is a study point derived from one 260 mm row pitch added to 400 mm. It preserves the compact pair’s 580 mm rear interval while giving the endcaps a different angular relationship. It still requires a credible route and a new collar check. These points sample a larger design space.

**Derived packing and space checks.** With the present hardware, the ECAL rear is at 4100 + gap + 1160 mm. Let H be the HCAL barrel half-length and W the radial exit window. The HCAL endcap starts at H + W and ends 2590 mm farther out. The rear interval equals H minus the ECAL rear, plus W. In the first compact pair, 5740 − 5660 + 500 = 580 mm. Only 500 mm is available for the outward turn. The 80 mm axial offset here and the 80 mm cassette-to-flange allowance are different measurements.

For every row in the table the [packing model](../../../tools/hcal_response/model.py) leaves 80 mm between the most displaced cassette and the inner flange. A rigid 600 mm shift would put H at 5660 mm and reduce that allowance to zero with 43 rows. This is why the first candidate moves the two systems by different amounts. Treat 80 mm as the retained design allowance pending mechanical review. Recompute whole-row packing and flange margins whenever H changes.

**Why optimise response jointly.** At η = 0.94 and φ = 10°, the [finite steel-path calculation](../../../tools/hcal_response/compact_screen.py) gives 2651.57, 2412.49 and 2193.96 mm for 47, 45 and 43 rows respectively at the positions above. These are single-direction HCAL steel paths. The loss motivates measuring combined shower leakage and sensitive response. It cannot predict them. The [reproducible planning check](../../../logs/design/SESSION-2026-12-16-coupled-calorimeter-plan.md#reproducing-the-planning-table) covers all five rows and the zero-clearance case.

## Work programme and decisions

| Step | Work and deliverable | Decision |
| --- | --- | --- |
| **1. Agree what the pair must achieve** | The project lead, CaloTech and PhysVal specify intended energy, species, η, φ, vertex and field conditions. Define minimum coverage, allowable local loss, tail risk, length, mass and engineering margins. Pin the inputs for each pair. | Decide what is mandatory and what can be traded against compactness. State whether 400 mm is a nominal warm clearance or a minimum after tolerances. |
| **2. Screen paired layouts** | Vary ECAL gap, HCAL whole rows and end position, exit width, rear offset and relative alignment of seams and service sectors. Map finite sensitive depth, radiation and interaction lengths and coincident weak regions for both signs of η. Include adverse offsets. | Retain alternatives that trade length against depth, access and continuity. Reject clashes and lost capacity. Add intermediate points where the choice changes. |
| **3. Design shared services and forward interfaces** | In parallel with Step 2, CaloTech and SysArch draw the most crowded ordinary and utility sectors for each pair. Allocate physical handoffs, ports, headers, loading, supports, cable and pipe sweeps. Compare collar and beam-pipe solutions at both ends. | Select viable routes and forward alternatives. Feed a larger exit, changed packing or moved service sector back into Step 2 before choosing a pair. |
| **4. Test a representative assembly** | Model a connected ECAL neck, HCAL edge cassettes, collectors, flanges and rear turn together. Check assembly, withdrawal, disconnects, access, alignment, thermal motion, load paths, board capacity and hydraulic plausibility. | Retain candidates that can be installed and serviced under the agreed assumptions. If a passage through HCAL is needed, quantify its inactive region and reconsider the pair. |
| **5. Construct the shortlisted pairs** | SoftEng builds isolated combined prototypes. Check native containment, overlaps, transforms, mass, material, identifiers, cell centres, navigation and hit readback. Reconcile each service once. Repeat the joint maps with actual solids. | Freeze exact configurations for comparison. Record absent neighbours and the claims those omissions limit. |
| **6. Compare showers in the combined system** | PhysVal defines the comparisons below. Run matched pilots, then size confirmatory samples for the required precision. Locate losses in each section and in the total. | Eliminate pairs that fail agreed regional requirements. If the loss moves to a different angle or sector, revisit placement or routing and revalidate. |
| **7. Choose one configuration** | Present feasible pairs with dimensions, worst regions, uncertainties, service margins, mass, channels and response. Identify which alternatives improve one objective at a cost to another. | Human reviewers select the pair, request another iteration or retain the reference. Record the decision across DES-032/033 and DES-045/046, plus the forward agreement. Align export, drawings, conditions, calibration and regression references in the authorised implementation. |

CaloTech owns the joint calorimeter design. SysArch coordinates external interfaces. PhysVal assesses the physics independently of the implementation. Human reviewers and numerical acceptance margins remain open. Use hard requirements to exclude infeasible pairs first. Among the survivors, favour the shortest configuration that preserves agreed electromagnetic and hadronic performance and operating margins, subject to review of cost and complexity. This ordering is proposed for discussion.

## Physical constraints that can change the choice

- **Shared routes.** The proposed barrel side neck crosses populated board rows and H-rings at |z| = 3250 and 3750 mm. Trace separate nitrogen and LAr circuits, power, HV, control and data through sealed cold and warm boundaries. Recheck repacked boards, reinforcement, insulation, heat load, flow and pressure drop. The [earlier route prototype](DES-032-routing-dd4hep.md) provides a method for preserving material through bends. Its coordinates belong to an older geometry.
- **Radial and axial space.** The 140 mm bus lane leaves 20.5 mm nominally on each radial face. The 100 mm jacket on a 400 mm bend needs 490 mm including two 20 mm face allowances. That leaves 10 mm in the initial 500 mm window. Check HCAL collectors, cooling, supports and connections alongside ECAL services. If W must grow, every extra millimetre adds two millimetres to the HCAL length at fixed H. Recheck the outer handoff, magnet and muon interfaces.
- **Forward coverage.** At 400 mm, the warm endcap intersects the historical collar reservation over R = 301–450 mm and |z| = 4500–4850 mm. Moving HCAL also changes the projected bore and rear handoff. Recheck [DES-039](../DES-039-common-forward-calorimeter.md) and [ADR-010](../../decisions/ADR-010-common-forward-calorimeter.md) with the beam pipe, shielding, tracker and solenoid. Compare a relocated or reshaped collar against explicit forward coverage limits. The [standalone FCAL study](../../validation/fcal50/README.md) omitted this collar.
- **Inventory and material.** Repacking changes steel, guides, channels, IDs, loads and heat. Recompute these for each layout. Model material explicitly or document how effective bundles preserve mass, composition and direction. Include adverse service and support assumptions, with particular attention to rays crossing weak regions in both calorimeters.

## Physics comparisons still needed

The [400 mm ECAL checks](../../validation/lar-gap400/README.md) cover geometry, 405 finite rays and a 24-event transport smoke test. The [earlier 800→400 mm study](../../validation/lar-gap10k/README.md) used a different barrel. The [restored 1000 mm results](../../validation/lar-restored/README.md) and [HCAL pion results](../../validation/hcal50-edge/README.md) provide separate controls. No result here establishes the response of the proposed pair.

1. **Separate causes.** Use common primaries and comparable transport settings for the table contrasts. For each shortlisted pair compare local material alone with connected routes and supports. Match service fidelity on the reference before ranking physical designs. Record unavoidable differences. Use the same global directions and dedicated scans around each moving boundary.
2. **Measure both transitions together.** With fixed-energy electrons, photons and pions, record ECAL and HCAL deposits per event, their correlation, longitudinal development, energy sharing, leakage beyond the assembly and zero or low-response tails. Scan seams, utility sectors, the forward handover and bulk controls. Include the historical ECAL shoulder around |η| = 1.5–1.8 and the HCAL depth change near |η| = 0.94. Use maps to locate further regions. Extend to jets and missing transverse momentum where local losses matter.
3. **Test the combined energy estimate.** LAr and scintillator signals have different sampling fractions. Keep raw signals separate. Compare a common reconstruction procedure and independently trained, geometry-specific calibrations on held-out events. Measure total bias, width and tail probabilities at fixed energy. Check whether apparent recovery in HCAL preserves resolution. A mixed-spectrum raw width alone cannot answer that question.
4. **Control uncertainty.** Define margins, bins, tail cuts and decision precision before confirmatory runs. Retain all primaries and use paired whole-event comparisons with covariance, calibration refits and simultaneous coverage where needed. Bound unseen tails with binomial limits. Check transport cuts, step size, upstream material, field, service variations and accepted-step to native-cell to saved-hit closure, including the historical midpoint losses. Reserve independent data to confirm the selected pair.

## First comparison results

The [five-layout prototype study](../../validation/coupled-calorimeters/README.md) provides the R–Z overlay, signed material and sensitive-depth maps, and common-grid controls for steps 1–3. The [interface options](../../validation/coupled-calorimeters/interfaces.md) and [pilot protocol](../../validation/coupled-calorimeters/protocol.md) identify open decisions. These results leave the maintained geometry and approval status unchanged.

## First deliverable

Steps 1–3 should produce one comparison sheet for the paired layouts, overlaid r–z views with access and service space, common η–φ maps of weak regions, a dimensioned sector and forward solution for each surviving pair, and a pilot protocol. The first review selects **which ECAL–HCAL pairs to prototype together** and identifies the measurements most likely to change that choice.

The [initial planning record](../../../logs/design/SESSION-2026-12-16-ecal-reduced-gap-plan.md) describes the earlier scope. The [joint planning record](../../../logs/design/SESSION-2026-12-16-coupled-calorimeter-plan.md) records this revision and its checks.
