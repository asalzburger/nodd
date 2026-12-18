# DES-046 · Later ECAL Barrel service entry

**DRAFT / PROTOTYPE · 2026-12-18** · Parent `6a2cc67a11e26253ee2dd287b1dbb0300320ca62`
includes [tracker panels](../../validation/tracker-panels/README.md) and
[compact Endcap](../../validation/compact-hcal/README.md). The user requested
the 3660 mm option after comparing a first bend at 3700 mm. Keep the
[working selector](../../decisions/ADR-014-hcal-barrel-bends.md) unchanged.

**Design choice.** Mirror u = |z| at each end. Translate the ECAL Barrel
takeoff by 560 mm. Start at u3560 on R2547 with a 100 straight. Begin
the first R400 arc at u3660. Allow the second arc to finish outside the
vessel in the existing 400 opening. This explicitly replaces the earlier
requirement to complete both bends before u4000. Keep the R3039.5 lane,
R400 exit starting at u5825, 120 collector and 20 jacket clearance.
Extend all 11 inner HCAL Barrel half-lengths by 560. Fit only complete
260-pitch pairs using the existing phases, keep every installed ID and
pose, and leave systems 10, 11, 13, 14 and 15 unchanged.

**Checks before adoption.** Compare the shifted entry to u3100 and u3700.
Check wall windows, occupied cold hardware, full tracker route and
collector envelopes. Treat external lines as a routing prototype. Do not
open the cryostat or silently remove hardware. Require native overlap,
identifier, material and passive-panel checks. Compare signed IP paths
to the exact #177 control including seams and scintillator. Changes
outside the new acceptance must be explained. Do not infer calibrated
response or a pressure-qualified connection from these tests.
