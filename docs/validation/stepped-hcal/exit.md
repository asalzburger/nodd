# Can the CMS service split help the HCAL Barrel?

**DRAFT / PROTOTYPE · 18 December 2026** · [Selected layout](README.md) · [SVG](exit.svg) · [PNG](exit.png) · [Numbers](exit.json)

[Follow-up DD4hep study of both faces](../hcal-interface/README.md)

**Keep the radial exit and test a shorter opening beyond the bend.**
The ECAL service turn needs room at the inner edge. Farther out, a straight
radial run needs less axial space. A single additional row at each end
of 52 outer layers could recover 260 mm there. This proposal leaves the
selected central gap of 20.3 mm unchanged. It has no effect on the current
DD4hep model or its [material maps](paths.svg).

![A full diagonal intersects the endcap. A local extension keeps the original bend.](exit.png)

## CMS precedent

**FACT.** CMS describes a 53° passage relative to the beam line between
its barrel and endcap hadron calorimeters for ECAL and inner-tracker
services. The orientation keeps the gap from aiming at the interaction point.
The CMS design study compared energy response and low-energy tails for
different widths. See the [CMS Physics TDR I, §1.5.4, p. 16](https://cds.cern.ch/record/922757/files/ptdr1_final_colour.pdf#page=42)
and the [HCAL TDR, chapter 1, HB–HE boundary and Fig. 1.48](https://www.uscms.org/uscms_at_work/dmo/hcal/hcal_tdr_ch01.html),
recorded as `SRC-CMS-PHYSICS-TDR-2006-V1` and `SRC-CMS-HCAL-TDR-1997-CH1`.
The specified angle describes the gap. Individual cable paths can differ.

## What fits our existing geometry?

**INFERENCE** from the [E/600 sector](../service-sector/README.md#how-to-read-the-exit-test)
at `b67e671f43955a8def534eb5c2ce3599046a655c`. All lengths are in mm.
Use u = |z| and θ from the beam axis. The common radial span at the
sector face is 5710 − 3130 = 2580. A straight line across it needs
Δu = 2580 / tan θ even before adding its width or clearance.

| Test | 45° | 53° |
| --- | ---: | ---: |
| Axial run across common span | 2580 | 1944 |
| Axial run from R3039.5 to R5950 including two bends | 2911 | 2292 |
| Maximum local tangent length with access allowance | 56.6 | 66.5 |
| Radial advance along that tangent | 40.0 | 53.1 |

A full diagonal requires reshaping the faces and redistributing absorber
between barrel and endcap. The two 400-radius arcs on either side of a
tangent together use 400 in u and 400 in R. The remaining radial rise
to the handoff costs (5950 − 3039.5 − 400) / tan θ in u. The available
advance is only 490 before the separate 50 access and motion test.

A short tangent of length L costs L cos θ of the original 90 turn-position
range. After reserving 50, only 40 remains. A tangent can dodge a local
obstruction but reduces access slack. A cable-only route with smaller
bend radii could behave differently. It would need its own termination,
bend and packing data. No mixed bundle is assigned a cable-only radius.

## Trial outer row

**NODD DESIGN CHOICE for the next comparison.** Retain the existing
quarter turn starting at u5825 and ending at (u6225, R3439.5). Keep
the first eight full-length layers at u5740. The next plate starts at
3130 + 8 × 43 = 3474, beyond the bend. From there, test an extra 260 mm
row per end, bringing the outer 52 layers from 43 to 45 rows. The HCAL
Endcap still starts at u6340. The trial changes the barrel end profile,
independently of the shorter layers next to the ECAL.

| Extra rows per end | Outer face | Outer opening | Collector rear | Slack after access test |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 5740 | 600 | 5860 | +40 |
| 1 | 6000 | 340 | 6120 | +30 |
| 2 | 6260 | 80 | 6380 | −230 |

**INFERENCE.** At the trial outer face the 120 collector reservation
leaves 6225 − 50 − 6120 = **55** to the OD100 jacket. The opposing
endcap leaves **65** and the original inner collector corner leaves
**38.53**. For a movable turn start 5740 + t, require
5740 + t + 400 ≥ 6120 + 50 + 20. This raises the lower bound on t
from 40 to 50. The upper bound remains 130. Subtracting the 50 access
test leaves 30. This is the *range of turn placement* left after a
budget debit, distinct from the fixed-position clearances. Do not add
the maximum diagonal tangent and the extra row without recalculating.

The [calculation](../../../tools/stepped_hcal/exit_screen.py) covers a
sector-face envelope. The original single-plane HCAL manifold would need
a connection between two axial planes. The unallocated axial feed from
the central layers still has to reach this exit. Check real flanges,
support loads, extra mass and cooling, crossed services, extraction and
azimuthal packing before adopting the extension. Then compare material,
leakage and the low-energy response tail across the transition in matched
showers. No CMS performance result has been transferred to nODD.
