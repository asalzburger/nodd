# DES-046 amendment — HCAL Barrel

**DRAFT / isolated PROTOTYPE · 18 December 2026**

The user selected the stepped profile to minimise the barrel radial gap. Detailed
dimensions and engineering approval remain open. This extends
[DES-046](../DES-046-hcal-sector-edge-coverage.md) for the
[ADR-012](../../decisions/ADR-012-e600-f1-calorimeters.md) F1 prototype only.

**FACT about the starting model.** At `11872c8081135401682ef3532e7db7cc10d7f730`
the [combined geometry](../../validation/combined-calo/interfaces.md) has a
2641.7 mm warm barrel radius and a 3130 mm inner HCAL apothem. Retain both
end regions, all 60 long layers, the 5720 mm outer apothem, the 400 mm ECAL
axial break, 600 mm exit and F1. DES-046 uses 30 mm steel, a 12 mm cassette,
1 mm installation space and a final 10 mm rear cover.

**NODD DESIGN CHOICE.** Use one HCAL Barrel with 16 sectors and the same steel, scintillator and
readout technology throughout. The extra central layers back directly onto
the full-length layers. Keep its own rear cover. Require a provisional
20 mm to the warm vessel, borrowing the scale of the service study for
a clearance sensitivity test. Actual tolerances, deflection and relative
motion have yet to be budgeted. Maximise whole cassettes then minimise
remaining space, allowing one half plate on the entrance face to retain
the regular sampling positions and avoid a family of new steel thicknesses.
Test full plates as controls. Use system 16 and a dedicated tile table
because the existing six-bit layer field cannot encode 71 distinct layers.
Keep the existing five subsystem definitions and channel numbers intact.

**INFERENCE.** Ten full periods leave 48.3 mm. Eleven leave 5.3 mm.
Removing 15 mm from the front of the first absorber gives 20.3 mm,
with 315 mm total added steel. The residual 0.3 mm above the screen
is too small to claim installation clearance. Use the full ten-period
case if a larger allowance is required and repeat the checks.

**NODD DESIGN CHOICE.** Retain the 260 mm pitch, odd row count, ±60 mm
maximum phase and 20 mm flanges. Allow 80 mm beyond the extreme cassette
before the flange, then reserve 120 mm for the
[collector concept](../../validation/service-sector/hcal.md) against the inside of the first
[side bend](../../validation/service-sector/ports.md).
With a 2662 mm face, the OD100 bend about (3100, 2947) permits
a corner up to 3100 + √(330² − 285²) mm in |z| including 20 mm
clearance. This allows 23 rows with a flange at 3140 and a reservation
through 3260. Restricting the entire envelope to |z| ≤ 3000 would
leave 21 rows. The short section has its own end faces. Its collectors cannot run radially
through the long barrel. Require a separate takeoff design before adoption.
Test native overlaps, readout, installed mass and material paths, including
the step and seam, before making a shower comparison.

## Local service exit study

**NODD DESIGN CHOICE for screening only.** Keep the selected HCAL Barrel
profile as the reference. Test an inclined passage over the common radial
span, a tangent between two parts of the current bend, and one extra 260 mm
row per end where the services have already turned radially. Start the extra
rows at the first full 43 mm period beyond the bend. Preserve the 120 mm
collector provision on both faces. Compare clearances and access before
considering any new geometry. See the [angle study](../../validation/stepped-hcal/exit.md).
