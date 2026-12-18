# Cold ports and hardware at the later Barrel entry

**DRAFT / analytical PROTOTYPE · ENTRY-PORT · 2026-12-18.** Input revision
`b8cadbebf69add0d3610b13c658b5e63f7542478`. This implements the screen
requested by [DES-046](../../design/inputs/DES-046-hcal-entry.md), without
cutting a wall or removing hardware. The [code](../../../tools/hcal_entry/ports.py)
returns a JSON-serializable `report()`. The reducer writes it to
`results.json["ports"]`. All lengths below are mm. Use u = |z|. Use the same global
azimuths at the other end.

## Walls and the limiting corner

**INFERENCE from the pinned model.** Translate only the launch and two
R400 arcs. Keep the R3039.5 bus and exit at u5825. Begin the selected
100 straight at 3560 and first bend at 3660. The S ends at 4398.542.
Completing the second bend in the 400 warm opening is intentional.
The [original wall-window construction](../service-sector/ports.md) translates
by 560. The following windows cover the full shell thickness for OD100.

| Boundary | Radial interval | Required projected u interval |
| --- | ---: | ---: |
| Cold aluminium | 2560–2590 | 3560–3933.954 |
| Vacuum | 2590–2639 | 3560–3988.079 |
| Warm aluminium | 2639–2641.7 | 3826.241–3990.593 |

Each shell needs its own swept opening.
Its angular half-width is asin(jacket radius / shell inner radius).
The inlet already intersects the cold shell. Its OD100 radial margin is
−37. Bare OD20 leaves 3. A thin wet sleeve/nozzle, vacuum thermal break
and reinforced sealed transitions remain necessary. Full OD100 could start
only after R2711.7, at u3983.47, for 20 beyond the warm cylinder. This is a
trial transition that needs pressure qualification.

The restored axial closure is cold-side end 4017.2, vacuum-side end 4021,
warm-end inner face 4070 and outer face 4100. The vacuum end corner at
(u,R)=(4021,2639) limits the largest jacket. Its skin distance is
sqrt((4021 − first-bend-u)² +308²) −400 −50. Requiring 20 gives a maximum
first bend of about 3666. The 3700 case exceeds this limit.

| First bend | S end | OD100 vacuum-corner skin |
| ---: | ---: | ---: |
| 3100 | 3838.542 | 350.500 |
| **3660** | **4398.542** | **24.537** |
| 3700 | 4438.542 | **−5.135** |

The corner formula applies where its nearest point lies on the first arc.
The code checks finite arcs and straights, hence also handles 3100 correctly.
At 3700 the vacuum window reaches 4028.079 beyond the side's 4021 end.
It cannot be described as an unchanged side-only penetration. Even OD80
has only 4.865 skin there, below 20. At 3660 the OD100 cold and warm inner
corner skins are 55.016 and 62.800. The limiting 24.537 leaves just 4.537
beyond the trial 20. Contraction and installation still need review.

## Installed hardware and proposed interventions

**Model facts and conditional contact results.** The three restored board
banks start at 2365, 2410 and 2455. Each has ten columns and 350 mm long board envelopes
on 500 pitch. At 3660 and 3700 the launch intersects the u3500 row, positive
index 14 / negative index 0. The 3100 control concerns u3000, indices 13 /1.
No board is silently removed by the screen.

| Station | Outer-bank columns contacted | Existing nitrogen branches contacted |
| --- | --- | --- |
| Ordinary | None | loom (0) |
| Barrel utility | 0,1,2,7,8,9 | loom (0), N2-out (+1) |
| Endcap utility | 0,1,9 | loom (0), N2-in (−1) |

The contacts retain the old 0/6/3 counts but move their slot identities.
If retaining the earlier ten-slot intervention, clear the **new u3500 bank
row** and keep the u3000 row. This would leave 221
positions/station and 113152 channels against 93750 required. It proves
capacity only. Retermination, local heat and routing require a design.

The actual end-bath boards occupy u3926.1–4001.1 and clear all three
trajectories. H-rings also clear. Their outer radius 2475 lies at least 22
below an OD100 jacket throughout the route. All finite board boxes in the
local and adjoining stations are screened. A 1-Lipschitz subdivision bounds
point-to-box distance over each line or arc. Any unresolved 0.001 arc interval
is blocked. Board contacts use jacket skins without positioning allowance.
Three local OD20 branches still run through u3905. Their 1/2/2 conflicts
remain. Add explicit supply/return headers or reroutes. Do not terminate
cooling merely by stopping its drawing.

The rear ECAL endcap ports are unchanged. Their OD100 launch still leaves
only 10 to the support against 20. The later barrel entry does not fix it.
Neither cold counts nor these windows provide seals, bellows, relief paths,
load reinforcement or a thermal/hydraulic design. Debit displaced wall,
board solids and old branches exactly once before adding replacements.
Validate the tracker route, station packing, collector takeoffs and clamps
in the connected three-dimensional geometry before adoption.

## Reproduction

Run the analytical checks with the Python standard library.

```sh
python3 -B tools/hcal_entry/ports.py
python3 -B -m unittest discover -s tools/hcal_entry -p test_ports.py
```

The focused tests preserve the old hardware contacts, new slot identities,
finite end-bath exclusions, shifted windows, fixed exit and failed 3700
corner. No native geometry, pressure, flow, shower or engineering acceptance
is implied. Hardware coordinates follow the pinned
[barrel services](../../../tools/lar_calorimeter/barrel_services.py) and
[barrel closure](../../../tools/lar_calorimeter/barrel_geometry.py).
