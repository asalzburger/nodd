# Forward calorimeter integration for E with a 600 mm exit

**DRAFT / PROTOTYPE · 17 December 2026 · DES-032/033/039/046 and ADR-010**

**Take F1, the full collar moved 450 mm upstream, into the combined geometry
trial.** It fills the forward sampling gap on the regular grid, retains the
existing ECAL vessel and leaves 60 mm between the collector and ECAL. The
aligned seams still miss the sampling matrices. The added upstream
material also changes where showers start. Test those effects before
adopting this layout.

The [selected working point](../service-sector/README.md) has a 400 mm
warm ECAL gap, a 43-row HCAL barrel ending at |z| = 5740 mm and an HCAL
endcap at 6340–8930 mm. The exit is 600 mm. The 840 mm length saving
compares the two HCAL rear faces with A. It excludes external receivers.
The new forward service allocation reaches 9130 mm at each end. This study
does not change the maintained export or sign off E.

[![Median depth and the aligned seam](figures/coverage.png)](figures/coverage.svg)

[Coverage SVG](figures/coverage.svg) · [PNG](figures/coverage.png) ·
[Study input](../../design/inputs/DES-039-e600-forward.md) ·
[Numeric record](results.json) · [Reproduction](reproduce.md)

## What the three changes buy

The unchanged historical body and collector interfere with the warm
endcap over 340 and 50 mm respectively. We retain that failed envelope
as a control and exclude it from the ray sums. The alternatives below
all use the same core at 4850–6650 mm and the same E/600 HCAL.

| Option | Change | Regular rays without EM sampling, 3.20 ≤ abs(η) ≤ 3.60 | Consequence |
| --- | --- | ---: | --- |
| F0 | Remove collar | 3,332 / 4,018 | All azimuths miss EM sampling at 3.25–3.58. |
| F1 | Move full collar to 3950–4390 | 0 / 4,018 | Minimum of the per-bin medians is 28.58 X₀ in this band. |
| F2 | Narrow to R281 at 4350–4790 | 2,548 / 4,018 | Saves 704 kg per end in the partial inventory. Leaves 3.25–3.50 uncovered. |
| F3 | Keep full collar at 4400–4840 and step the ECAL bore | 0 / 4,018 | Introduces a separate low-depth region at 2.84–3.02. |

Coverage means a straight path through EM sampling material. It does not
measure deposited energy, optical detection, containment or efficiency.
The quoted ranges are sampled |η| bin centres. The regular grid intentionally
excludes the additional seam and service probes.

[![Collar alternatives in the forward R–Z region](figures/layouts.png)](figures/layouts.svg)

[Layouts SVG](figures/layouts.svg) · [PNG](figures/layouts.png) ·
[Collar design, electronics and mass](collar.md)

## What limits the recommendation

* At |η| = 3.40 F1 adds 28.60 X₀ of median EM sampling. The path through
  all included material is 147.26 X₀, including HCAL. Counting the whole
  path as EM depth would hide the F0 deficit.
* At |η| = 5 the translated collar misses the ray. The common core
  still provides a median 323.19 X₀ of sampling. F1 also intercepts rays at lower
  |η| that already pass through ECAL. At |η| = 3.0
  the combined median rises from 33.65 to 62.32 X₀. Study the resulting
  energy sharing, passive losses and calibration.
* At φ = 90° the aligned clamshell seams leave zero EM sampling from
  |η| = 3.25 through the scan limit 5.40 at both ends. Rotation can
  separate the seams where both modules contribute. In the collar-only
  interval it merely moves the loss in φ. Investigate seam overlap or
  staggered sampling and repeat the local scan.
* Only 446 of 3,332 regular F1 rays at |η| = 3.25–3.58 cross silica
  directly. Showers produce secondary tracks, so this ratio cannot be
  interpreted as a light yield or inefficiency.
* F3 removes up to 21.88 X₀ along individual regular rays. The stepped
  wall is an analytical material replacement. It requires reworked wheels,
  readout, support, cooling and cryostat closures. The 20 X₀ line in the
  profile is an illustrative comparison threshold.

[![Signed material, EM sampling and nuclear interaction length maps](figures/material.png)](figures/material.svg)

[Material SVG](figures/material.svg) · [PNG](figures/material.png)

## Interface decisions

[![Forward collar and core cooling turns](figures/coolant.png)](figures/coolant.svg)

[Coolant SVG](figures/coolant.svg) · [PNG](figures/coolant.png) ·
[Beam pipe, shielding, supports and service budgets](interfaces.md)

The nominal full-size takeoff is R444. The older R435 sketch misses it by
9 mm. The new native tubes run from each cold plate through the collector
and neck to R5950. The outer line turns before the inner one. ROOT reported
zero overlaps at 0.001 mm in the four forward fixtures with ECAL and HCAL
bore guards. All 128 external water-line midpoint probes found the intended volume.
The neck envelope leaves only 2 mm to HCAL and 3 mm to the ECAL bore.
Clearances for clamps, thermal motion, connectors and removal remain open.

The configured beam pipe stops at 4000 mm. Continuing R27.8 inside R50
leaves 22.2 mm. Adding a trial 20 mm radial allowance for shielding and
supports leaves 2.2 mm. A 25 mm allowance fails. Neither the machine
interface nor shielding, mount loads, purge and electrical routing have
been qualified. They enter the space checks only.

**Next decision.** Bring F1 and the F0 control into the combined DD4hep
prototype. Keep the seam and service probes, the missing downstream pipe
specification and the [open main calorimeter service issues](../service-sector/README.md)
visible. Compare response with and without the collar before selecting
an integrated geometry.
