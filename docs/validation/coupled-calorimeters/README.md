# Five coupled ECAL and HCAL layouts

**DRAFT / isolated PROTOTYPE · 16 December 2026 · DES-032/033/039/045/046**

[Joint plan](../../design/inputs/DES-032-reduced-gap-development-plan.md) · [Criteria and pilot](protocol.md) · [Services and forward options](interfaces.md) · [Numeric results](results.json) · [Reproduce the study](reproduce.md)

**Keep C and D together for the next engineering comparison.** Both shorten the HCAL envelope by 520 mm and use the same 45-row HCAL. C gives more ECAL sampling depth at η = 1.40 and 260 mm more rear space. D retains twice C’s median ECAL sampling depth at η = 3.20 and reduces interference with the historical forward collar. E is the compact limit to test if the extra 520 mm saving matters. A and B remain essential controls. This is a proposed study priority. The maintained 1000 mm ECAL selection is unchanged.

## SVG figures

| Geometry and profiles | Material and depth |
| --- | --- |
| [R–Z layouts and overlay](figures/layouts.svg) | [Sensitive paths and combined depth](figures/depth.svg) |
| [Services and forward interfaces](figures/interfaces.svg) | [Radiation lengths](figures/material.svg) |
| [Transition profiles](figures/profiles.svg) | [Interaction lengths](figures/interaction.svg) |
| [Forward weak regions](figures/forward.svg) | [ECAL passive material](figures/passive.svg) |

The PNG previews below use the same data and scales. Open the SVG files to zoom in on individual cells or use the figures in a document.

## The comparison sheet

All lengths are mm. The gap is the nominal axial separation of the ECAL warm packages. H is the HCAL barrel half-length. Saving compares both ends of the **HCAL envelope** with A. The last three columns give medians over 97 global φ values at each specified positive η. The middle depth column sums both calorimeters ray by ray before taking the median.

| Pair | Warm gap | H | HCAL rows | Saving | ECAL sampling X₀ at 1.40 | Pair λᵢ at 0.94 | ECAL sampling X₀ at 3.20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · reference | 1000 | 6260 | 47 | 0 | 35.49 | 20.13 | 34.74 |
| B · ECAL translation | 400 | 6260 | 47 | 0 | 63.19 | 20.13 | 13.34 |
| C · intermediate HCAL | 400 | 6000 | 45 | 520 | 63.19 | 18.71 | 13.34 |
| D · intermediate pair | 660 | 6000 | 45 | 520 | 52.59 | 18.71 | 26.95 |
| E · compact pair | 400 | 5740 | 43 | 1040 | 63.19 | 17.14 | 13.34 |

![Five dimensioned R–Z sections and an overlay of the moving boundaries](figures/layouts.png)

The sections show one half of the symmetric envelopes at a sector face. The maps below trace both ends independently. The shared [input dimensions and axial offsets](interfaces.md#five-paired-layouts-and-the-space-they-actually-reserve) preserve the ECAL barrel, the 650 mm endcap sampling stack, 60 HCAL layers, radial dimensions, sector-edge hardware and a 500 mm exit. B/C/E reuse the same local ECAL solids. A/B and C/D respectively share an HCAL. External service reservations carry no material in this calculation.

## What changes with angle

![Four transition profiles with common directions](figures/profiles.png)

- **ECAL displacement, B versus A.** Moving the endcaps inward increases barrel–endcap overlap near η = 1.40. The median sensitive liquid-argon path rises from 378 to 752 mm there. At η = 3.20 it falls from 280 to 91 mm as the ray approaches the inner opening. The last sampled |η| with any sensitive ECAL path moves from 3.34 to 3.24. D reaches 3.28. These grid points locate regions to rescan with a forward solution.
- **HCAL repacking, B → C → E.** At η = 0.94, φ = 10°, native steel paths are 2651.57, 2412.49 and 2193.96 mm. Scintillator paths fall from 163.1 to 147.2 to 129.6 mm. Total depth falls from 20.12 to 18.57 to 17.11 nuclear interaction lengths. The ECAL is unchanged on this ray. The corresponding median over all regular directions in 0.90 ≤ |η| ≤ 1.04 falls from 19.22 to 18.42 to 17.87.
- **Sector seams.** At η = 0.94 all five have zero scintillator path on the 11.25° and 191.25° seams and at the sampled ±0.005° and ±0.04° offsets. At ±0.10° the paths recover to 112.6, 95.0 and 77.3 mm for 47, 45 and 43 rows. A finite set of offsets cannot establish a continuous crack width. Run dedicated shower scans there even if a coarse map looks uniform.

## Signed material and sensitive-depth maps

Each panel uses 401 signed η points from −4 to +4 in steps of 0.02 and 97 global φ centres. Each pixel represents a straight path from the interaction point. All pairs use the same directions and colour scales. Another 8,421 targeted probes per pair cover the control ray, utility directions and seams separately. The combined quantities add non-overlapping DD4hep component paths on identical rays. No connected assembly, beam pipe, tracker, solenoid, FCAL, external pipes or cables are included.

![LAr, scintillator and combined interaction depth](figures/depth.png)

![ECAL sampling, ECAL total and HCAL total radiation lengths](figures/material.png)

![ECAL and HCAL interaction lengths and combined radiation lengths](figures/interaction.png)

![ECAL vessel and supports, local services and upstream material](figures/passive.png)

“Sampling” sums all explicit ECAL sampling pieces, including absorber and electrodes. Only native sensitive volumes contribute to active path in mm. Total X₀ and λᵢ include local passive material. The upstream integral runs to the first ECAL sampling piece and can include structures and services shown separately. A white upstream pixel has no sampling intersection. Greater material depth alone cannot establish signal recovery, resolution or containment.

## Coincident losses and adverse configurations

![Forward flags on each signed end](figures/forward.png)

**Diagnostic choices.** Flag ECAL sampling below the [25 X₀ study target](../../../tools/lar_calorimeter/gap400-prototype.json) and full HCAL depth below 10 λᵢ on the same ray. The latter is a round diagnostic near the [nominal 10.73 pure-iron depth estimate](../../design/DES-045-hcal-restored-ecal-pion50.md). The maps use native material properties. Neither threshold is an approved physics limit. The separate zero-path count uses no depth threshold.

| Pair | First joint flag, abs(η) | Both flags | First zero path in both, abs(η) | Both paths zero | Both flags at z₀ = −20 / +20 mm | Both flags with HCAL rotated 11.25° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 3.28 | 2436 | 3.72 | 1038 | 2430 / 2430 | 2432 |
| B | 3.16 | 2520 | 3.72 | 1038 | 2514 / 2514 | 2524 |
| C | 3.16 | 2844 | 3.70 | 1280 | 2849 / 2849 | 2852 |
| D | 3.22 | 2802 | 3.70 | 1280 | 2807 / 2807 | 2804 |
| E | 3.16 | 3190 | 3.66 | 1560 | 3194 / 3194 | 3199 |

Each count is out of 38,897 equally weighted directions. These counts depend on grid choice and are unsuitable as expected event fractions. No nominal joint flag occurs within |η| ≤ 3. Near the bore the absent FCAL and collar are decisive omissions. E’s first coincident zero moves inward by 0.06 in |η| relative to A. The displaced origins use one HCAL row gap as a stress scale. Rotating the HCAL by half a sector moves its seams relative to the ECAL. Each stress is independent, with no assumed beam distribution or engineering misalignment tolerance.

## Engineering consequences

![Service clearances, sector-side access and collar alternatives](figures/interfaces.png)

| Pairs | HCAL steel [t] | Sensitive tiles | Powered channels | Nominal local heat [MW] | Historical collar + collector interference [mm] |
| --- | ---: | ---: | ---: | ---: | ---: |
| A / B | 7828.1 | 23,157,216 | 53,839,968 | 2.126 | 0 / 390 |
| C / D | 7622.4 | 22,511,520 | 52,284,960 | 2.063 | 390 / 130 |
| E | 7416.7 | 21,865,824 | 50,729,952 | 2.001 | 390 |

The [HCAL model](../../../tools/hcal_response/model.py) recomputes each inventory at the retained 2 μA/device nominal scenario. E removes about 411 t of steel and 1.29 million sensitive tiles relative to A. The model omits a qualified external cooling system and shared supports. Heat is an input scenario.

1. **Choose the forward concept before freezing the gap.** With the historical collar, B/C/E intersect 340 mm of body and 50 mm of collector. D intersects 80 + 50 mm. The [upstream and reduced-radius options](interfaces.md#forward-alternatives-for-ae) require a new beam-pipe, support and forward-coverage check. None is installed in the maps.
2. **Demonstrate the busiest service sector.** A 490 mm elbow leaves only 10 mm in every 500 mm exit. Separate utility sectors fit the nominal ECAL area budget. Coincident utilities exceed it. HCAL collectors, supports and disconnects still need allocated space. The side neck crosses populated boards and support rings. A wider window costs twice its increase in full HCAL length at fixed H.
3. **Freeze criteria, then pilot the survivors.** Review the [step 1 requirements and matched pilot](protocol.md) with the [step 3 sector and forward options](interfaces.md). Prioritise η near 0.94, 1.30–1.50, the previous 1.5–1.8 shoulder, both seams and the forward handover. Require connected geometry, matched services and combined shower evidence before selecting a pair.
