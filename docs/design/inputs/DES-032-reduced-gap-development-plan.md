# DES-032/033 — plan to establish a reduced barrel–endcap gap

- Status: **DRAFT — planning proposal**
- Date: 2026-12-16
- Scope: develop a credible reduced-gap LAr simulation design from the restored 400 mm prototype, then decide whether to select it as the maintained working baseline.
- Governing designs: DES-032/033, DES-039 / ADR-010 and DES-045/046 at shared interfaces.
- Source snapshot: `d2b7e382c993804b0654f6ec88e16449ae6455da`.
- Human design owners/reviewers: not yet assigned. Recommendations below do not grant approval or authorize execution of the proposed studies.

**Proposed NODD DESIGN CHOICE:** use 400 mm as the first candidate to make physically credible, retaining the restored 1000 mm geometry as the comparison. Select the eventual gap from service feasibility, installation margins and physics requirements. The present evidence establishes neither a minimum attainable gap nor that 400 mm is the best choice.

## Starting evidence and its limits

The [400 mm design record](DES-032-gap400-prototype.md) and [validation report](../../validation/lar-gap400/README.md) establish the following **recorded project-model facts**, rather than externally certified engineering dimensions:

| Quantity | Restored control | Reduced-gap prototype | Interpretation |
| --- | --- | --- | --- |
| Barrel warm end, absolute z | 4100 mm | 4100 mm | Barrel unchanged |
| Endcap warm package, absolute z | 5100–6260 mm | 4500–5660 mm | Both complete endcaps move 600 mm toward the IP |
| Warm-envelope gap | 1000 mm | 400 mm | Axial cryostat-envelope distance on each side |
| Endcap sampling, absolute z | 5210–5860 mm | 4610–5260 mm | Same 650 mm axial sampling depth |
| Separation of barrel/endcap axial sampling bounds | 1300 mm | 700 mm | Derived using barrel sampling end at 3910 mm; not the dead depth of every particle trajectory |
| ECAL rear to HCAL endcap front | 500 mm | 1100 mm | HCAL front retained at 6760 mm |
| HCAL radial service-exit window | 6260–6760 mm | 6260–6760 mm | Still 500 mm, bounded by HCAL barrel and endcap |

The control dimensions are bound to the [restored baseline selection](ECAL-baseline-selection-2026-11-18.md). The [current layout page](../../layouts/LAYOUT-002-tracker-3t-lar.md) shows the 400 mm recipe, while `detector/config/ecal-baseline.json` still selects the 1000 mm recipe. That distinction must remain explicit throughout the studies.

**Evidence already recorded:** unchanged local sampling/materials/readout and complete signed endcap translations; native ECAL construction and zero overlaps at 1e-5 mm; 405 finite material/sensitive rays; a matched 24-event serial/twelve-worker transport/readback smoke test. These checks need not be reinvented, but changed components and new unions must be checked again.

**Missing evidence:** physical side ports and connected bundles are absent. The proposed pre-end band crosses populated board rows and H-rings at absolute z 3250/3750 mm. Empty lane area and the absence of ECAL-body overlaps do not establish connected routing, installation access or service-material response.

The [older 800→400 mm matched 10k study](../../validation/lar-gap10k/README.md) concerns the original larger LAr geometry. It motivates the question but cannot validate the restored 1000→400 mm change. The [restored 10k control](../../validation/lar-restored/README.md) has different transitions and its own calibration identity. The [December FCAL study](../../validation/fcal50/README.md) adds standalone electron/pion quartz-deposition evidence, with no collar or neighboring detectors; it does not resolve the reduced-gap forward interface.

## Step-by-step work and decision gates

All owners below are proposed role responsibilities, not appointments of human reviewers. CaloTech retains one ECAL–HCAL integration responsibility; SysArch owns shared-space consistency; PhysVal assesses observables independently; SoftEng supplies reproducible implementation/execution. Identified humans make design and baseline decisions.

| Step | Work and deliverable | Evidence needed to proceed | Decision / consequence |
| --- | --- | --- | --- |
| **1. Freeze requirements and comparison identities** | ProRes, CaloTech and PhysVal write a short requirements/acceptance sheet; SoftEng pins the restored 1000 and 400 mm sources, compacts, materials, readout and existing evidence. Define warm gap, active coverage and projective depth separately. | Intended energy/eta range, particles, vertex/field/upstream-material conditions, required material/coverage/response observables, numerical tolerances and resource envelope are explicit. | Is 400 mm a nominal warm clearance with a tolerance budget, or an installation minimum? What performance loss and uncertainty are acceptable? Fix acceptance metrics and margins before production results are examined. |
| **2. Close the service inventory and compare routing concepts** | CaloTech proposes complete cold-to-warm-to-external connections; SysArch records both endpoint owners and shared envelopes. Produce one inventory and a dimensioned route concept for the worst ordinary and utility sectors. | Pipe/cable quantities, material, bend rules, headers, heat/flow/power/data budgets, board capacity, insulation, supports, connectors and receiving envelope are accounted for. | Prefer pre-end side egress only if its connections fit. If it fails, compare a larger gap or an explicitly allocated local HCAL service passage; header consolidation needs its own hydraulic case. |
| **3. Resolve forward and neighboring interfaces** | In parallel with Step 2, SysArch and CaloTech update the collar/FCAL/beam-pipe interface and check tracker, solenoid allocation, HCAL and shared services. Produce signed-end 3D interface alternatives and a material/coverage map. | The known collar conflict is either removed by a credible redesign or retained as a named limit on the claim. Downstream beam pipe, shielding, aperture and external handoff assumptions are explicit. | Retain/redesign/relocate the collar, or accept a bounded forward limitation? A claimed integrated layout needs an agreed solution. Freeze HCAL coordinates for the first gap comparison. |
| **4. Prove a representative connected assembly** | After route and interface down-selection, CaloTech specifies an isolated representative sector; SoftEng constructs it with both pressure/vacuum boundaries, local supports, boards, pipe/cable sweeps and rear exits. | Check worst crowded sectors, both ends, adverse alignment/contraction states and installation/disconnection motion. Recompute available electronics capacity from the restored model after repacking. Account for load paths and relevant thermal/hydraulic constraints. | Can 400 mm retain credible service and access margins? If not, revise routing or test a larger gap rather than deleting obstructions or reducing requirements silently. |
| **5. Build and validate the reduced-gap subsystem union** | Replicate the chosen connected design and combine ECAL with actual neighboring material where available. Produce native geometry, material, identifier and transport receipts plus a residual-omissions list. | Pass construction/containment/overlap, transforms/counts/masses/material closure, readout references and targeted navigation/readback. Resolve unintended clashes and quantify intended contacts. Scan sensitive depth and passive material across eta/phi, seams, both signs and specified vertex offsets. | Freeze a candidate whose geometry/material assumptions are explicit. An absent neighbor must remain a bounded interface control; it cannot be reported as integrated. |
| **6. Quantify response and robustness** | PhysVal freezes a prospective protocol; SoftEng runs pilots, then the required matched samples. Separate endcap translation, new service material and calibration effects, as detailed below. | Adequate precision in the transition and service sectors, retained zeros/tails, uncertainty and numerical/material sensitivity controls, and geometry-bound calibration evidence. | Does the candidate meet the predeclared coverage/response requirements? Improved average response alone does not decide the gap. Investigate adverse regional changes before selection. |
| **7. Review and select the maintained gap** | Assemble dimensions, interface disposition, service/material budgets, physics comparison, alternatives and remaining uncertainties into a DES-032/033 amendment and baseline decision. | Independent technical/physics assessments and identified human review of the exact candidate and permitted claim. Any critical unresolved interface prevents an integrated claim; deferred details carry an explicit applicability limit. | Select 400 mm, a larger feasible gap or retain 1000 mm. After authorization, update the selection manifest, exporter, drawings, validation references and calibration/reconstruction conditions together. Maintain the original control. |
| **8. Optional: compact HCAL as a separate change** | Only after the service concept is stable, assess inward HCAL repacking against the same exit/access requirements. Rebuild native geometry, material/IDs and matched hadron response if pursued. | New finite directional depth, service fit, supports, FCAL/magnet/muon interfaces and shower evidence. | Decide whether detector-length savings justify new HCAL coverage/material changes. This is not required to establish the ECAL gap and is not included in the first comparison. |

Dependencies are **1 → (2 and 3 in parallel) → 4 → 5 → 6 → 7**. Cheap geometry/response pilots can inform options earlier with their missing material stated, but cannot close the final physics gate. Step 8 is an optional branch after the service/interface constraints are stable. This proposal provides no calendar or compute-time estimate before those constraints and the pilot precision are known.

## What the missing service and mechanics work must actually show

Use the restored geometry, not the old larger-radius routing numbers, for every new check. The [side-neck concept](DES-032-side-rear-routing.md) and [standalone material-preserving pipe prototype](DES-032-routing-dd4hep.md) are reusable methods and historical controls; neither establishes fit in the restored barrel.

1. **Connectivity and capacity:** locate real header origins and distinct nitrogen, LAr fill/drain/vent/relief, cooling, HV, power, grounding, control and data routes where required. Preserve separate circuits. Match physical frontend/planning capacity, channel counts and warm/cold heat loads; logical cell counts and digital merging do not automatically reduce pipe dimensions or frontend services.
2. **Penetrations and obstructions:** show sealed cold/warm interfaces, insulation/vacuum continuity, reinforcement/support representation and swept bundle volumes. Resolve board/H-ring conflicts explicitly; preserve a load path and the required installed electronics capacity. The historical 28-spare-slot statement is not a verified capacity margin for the restored repacking.
3. **Packing and access:** include individual utilities or a justified conservative/effective bundle, separation, trays, supports, connectors and insertion/disconnection space. Check actual phi sector faces and neighboring utility stations; annular cross-sectional area alone cannot prove routability.
4. **Thermal, hydraulic and structural plausibility:** size loads/flow/pressure drop, relevant warm-to-cold heat leak, contraction/flexibility and support loads to the accuracy needed for the reference simulation. Use public component data or conservative engineering ranges. Detailed certification/CFD/FEA is needed only where a claimed margin or simulation conclusion depends on it; otherwise record the bounded approximation.
5. **Material closure:** distinguish explicit solids, effective bundles and omitted items. Preserve constituent mass/composition and directional placement at the required accuracy; never fill an empty cable envelope with an unexplained mixture or count local services twice.

The [400 mm record](DES-032-gap400-prototype.md) screens a 1000 mm pre-end band at absolute z 3000–4000 mm with actual 400 mm bend radii. Its largest revised S-bend envelope is 878.542 mm including two face clearances. That is nominal envelope feasibility, before the physical obstacles and penetrations above are resolved.

Its exterior annular lanes occupy radii 2969.5–3109.5 mm between the 2949 mm endcap and 3130 mm HCAL apothem, leaving 20.5 mm radial clearance at each face. A 100 mm jacket with 400 mm bend radius and two 20 mm face clearances needs **490 mm** at the rear turn. The remaining **10 mm in the 500 mm window is nominal screen slack**, not a proven connector or installation allowance. Actual tolerances and hardware may force an explicit larger exit window or local passage, even if the front gap remains 400 mm.

## Missing physics studies and their controls

**Proposed NODD DESIGN CHOICE — study sequence:** first determine where depth/material changes occur, then spend shower statistics there. Retain the full acceptance context to find displaced losses, not only a previously favorable transition bin.

| Comparison / study | What it answers | Required interpretation |
| --- | --- | --- |
| **A: restored 1000 mm control; B: restored 400 mm with the same currently modeled local services** | What does the rigid endcap translation change? Reuse identical existing artifacts where their identities and required statistics qualify. | B remains an idealized missing-external-material control, not a physical service design. The existing 24-event smoke is not this precision comparison. |
| **C: reduced gap with connected route/support/port material** | What is the cost of the physically credible implementation relative to B, and the total change relative to A? | A/B/C share primaries and compatible transport assumptions, with all physical differences inventoried. Compare a credible 1000 mm routed model too if the adoption claim requires the total physical-design tradeoff; an asymmetric omission cannot prove superiority. |
| **Finite depth/material/sensitive-path survey** | Where are partial-depth transitions, new service concentrations, seams and forward losses? | Separate sampling, wall, service and upstream contributions in X0/lambda and sensitive crossings; refine the grid at actual native boundaries. Axial gap alone does not measure projective dead depth. |
| **Fixed-energy electrons and photons** | Mean response, efficiency/zero fraction, tails, longitudinal containment and position-dependent width across the transition and services. | Sample low/mid/high energies within the retained 10–80 GeV context initially; define the actual points, eta/phi bins and independent statistics in the protocol. Extend the range only against the intended application. A mixed-energy raw width is not intrinsic resolution. |
| **Pions with the ECAL–HCAL interface represented** | Change in ECAL/HCAL energy sharing, leakage and non-Gaussian losses; consequences of service passages. | Standalone ECAL or HCAL samples cannot establish combined hadronic response. Broader jet/pileup tests become necessary if a localized HCAL passage or the intended use case requires them. |
| **Calibration and robustness controls** | Are improvements geometric, material-induced, calibration-induced or numerically unstable? | Keep raw and reconstructed observables separate. Train/refit on independent or properly held-out data; bind calibration and positions to each geometry. Study cuts/step policy, material/bundle hypotheses, adverse positions and relevant field/upstream conditions. |

PhysVal and the project responsible must agree numerical acceptance margins, material/depth requirements, minimum detection/response behavior, tail definitions, binning and uncertainty precision before production. Choose pilot/sample sizes from the desired confidence in those decisions, rather than prescribing another uniform 10k sample. Reuse the retained common 10k primary input for continuity where it serves those requirements, supplementing it with targeted statistics. Keep every generated primary, zero and tail in denominators. Use paired whole-primary inference where appropriate; matching initial primaries does not make the shower histories identical. Retain correlations between angular/energy comparisons and refit calibration in uncertainty estimates when it contributes. State whether intervals are pointwise or support a simultaneous decision. For zero observed rare failures, report a binomial upper bound rather than interpreting a degenerate empirical-bootstrap interval as zero risk.

Retain separate accepted-step, native-cell and saved-hit energy closure. The historical gap study measured rare midpoint-to-cell assignment failures and explicitly left a readout-policy fix open. Audit the current implementation for that behavior and either bound its impact in the candidate or fix/revalidate it as a separate change; do not fold a scoring change into the geometry comparison without a control.

The restored control already reports a different weak-region structure from the original geometry. Locate the barrel/endcap transition and the restored endcap shoulder from frozen geometry and prior controls before defining confirmatory regions. Do not transfer the old 800→400 mm improvement or the restored 1000 mm gain table to the new geometry. Upstream tracker material and an installed field need their own validation stage if included in the selected scope; the existing controls are ECAL-only at B=0.

## Decisions and consequences to retain explicitly

| Decision | Alternatives and consequence |
| --- | --- |
| Nominal gap and margin policy | Treat 400 mm as a candidate, not a fitted performance parameter. A larger gap may buy credible installation/services margin at the cost of changed transition coverage. Quantify both. |
| Service topology | Pre-end side egress requires real vessel/support/board changes; a local HCAL passage creates a localized hadronic inactive/material region; new headers or smaller pipes require fresh hydraulic/process evidence. |
| Forward requirement | The prototype overlaps the historical collar reservation over R301–450 mm and absolute z 4500–4850 mm. Redesign or explicitly limit forward coverage; simply dropping the collar does not close the requirement. Its current standalone FCAL evidence remains useful within its original scope. |
| Material fidelity | More realistic ports, insulation, supports and bundles add/redistribute passive material. They can offset a geometric acceptance gain and introduce phi dependence. Effective representations require a preserved-quantity and uncertainty contract. |
| Fixed HCAL versus compact HCAL | Fixed HCAL leaves the 6260/6760 mm exit coordinates and 6760–9350 mm endcap unchanged: gap reduction alone does not shorten this HCAL envelope. Compaction changes barrel length/packing, directional depth, masses and potentially field/outer-system interfaces. |
| Selection and conditions | Local cell identifiers/counts can remain stable under translation while world positions and geometry/material hashes change. Validate hit/reference maps and refresh conditions/calibration before reuse. Default exports, drawings and published evidence must identify the same selected variant. |

**INFERENCE:** a fixed-radii endcap moved toward the IP changes the directions intersecting its aperture and its barrel handover. Smaller axial separation is not proof of better response at every eta or preserved forward coverage.

The separate [HCAL compaction screen](DES-046-axial-compaction-screen.md) proposes preserving the existing 80 mm module/flange allowance: HCAL barrel half-length 5740 mm and endcap 6240–8830 mm, versus 6260 mm and 6760–9350 mm. The **1040 mm total axial saving is a proposal**, not a result of the ECAL shift alone. It retains the 500 mm exit window but predicts different whole-row counts and lower sampled steel depth in parts of the transition. These changes require their own native and hadron validation; the nominal 1200 mm envelope saving obtained by exact alignment has zero module/flange allowance and is not an assembly solution.

## First bounded follow-up package

Start with **Steps 1–3**, before a new large shower campaign:

- A frozen requirements/comparison sheet and source manifest for A/B.
- A dense, source-bound geometry/material map locating both models' transition regions and service concentrations, to define the shower pilots.
- A restored-geometry service inventory and dimensioned worst-sector route, with cold/warm endpoints, board/H-ring obstacles, rear elbow and receiving envelope shown.
- A collar/FCAL/beam-pipe alternative and explicit acceptance/ownership decisions, retaining current HCAL coordinates.
- A pilot protocol linking each unresolved design choice to a geometry/material or shower observable and a proposed acceptance rule.

This package ends with a reviewable choice of the route and interface concept to prototype, including what happens if 400 mm fails. Later implementation, simulation campaigns, baseline replacement and optional HCAL compaction are separate authorized work packages. The [session record](../../../logs/design/SESSION-2026-12-16-ecal-reduced-gap-plan.md) retains the independent SysArch/PhysVal contributions, source revision, actual documentation checks and remaining limitations.
