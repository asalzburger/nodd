# DES-046 · Close the front of the HCAL Endcap and trim the back

**DRAFT / DD4hep PROTOTYPE · 2026-12-18** · [Approved study #175](https://github.com/asalzburger/nodd/pull/175)
at `fb6f1be60f59cf6ced66a00810ce5448c43adbfc`. Human direction is to implement
both service and compactness studies. Preserve the 400 mm warm EM gap
for EM and tracker services. Keep [ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md)
as the comparison and leave its compact intact. No production approval.

## Predeclared choices

**FACT about the model.** The [existing depth requirement](../../validation/hcal50/protocol.md)
is at least eight nuclear interaction lengths of actual absorber on nominal
full-depth face-normal rays. Report cracks and transitions separately.
[Steel235](../../validation/hcal50/README.md#geometry-and-depth) has
171.928151 mm in ROOT and 170.194699 mm in the prior Geant4 material audit.
DES-045 chose 60 periods. This study explicitly varies that count. Retain
the proven 30 mm plate, 12 mm cassette, 1 mm installation gap and 10 mm rear
cover. Count no air, upstream material, electronics or services toward eight.

**INFERENCE.** At the outer face the partial plates do not help. Round
8 × the longer material length / 30 up to 46 full periods. Compare 45,
46 and 60. Check against native material and finite rays at both signs.
This is a minimum within the retained technology, not a universal
containment criterion. Preserve all Barrel layers and both ECAL packages.

**NODD DESIGN CHOICE.** Take the [eight-period trial](../../validation/layout-174/README.md)
at apothem 2800, then the four existing staggered fronts, then the full
stack. Maximise the inward translation of this package while retaining
140 mm before the first plate (120 provisional service/access + 20),
the 50 mm exit-motion screen, the fixed 5825 turn and its 400 mm bends.
Compare an unchanged-sweep control. The resulting 24 mm advance uses
part of the former adjustment range. Do not remove the last 140 mm
without an actual rear interface design. Keep the 300 bore and the F1
coolant clearances. Move rear coolant takeoffs and receiver reservations
with the HCAL rear, shortening only the straight feeds. Keep F1 fibres fixed.

Preserve the original layer and carrier keys for surviving assemblies,
document the axial realignment and remove the rear 14 layers. Assign
the new plates layers 46–53 with a separate high carrier range to prevent
aliasing the retired rear cells. Verify native placement IDs at both ends.
Require exact parent hashes, unchanged ECAL and Barrel subtrees, counts,
mass, finite paths, overlap and readback controls before reporting.
Expose losses in depth, sampling and service margin. Require matched
showers, structural and routing review before adopting the prototype.

## Follow-up test after the aligned control

The first compact scan found 358 regular samples below eight through
|η| = 3, concentrated near repeated quarter splits. Test a second geometry
at identical length. Within each group of four consecutive periods, keep
the existing 22.5° phase sequence and shift only the steel cuts. Cycle the
offsets −8.4375°, −2.8125°, +2.8125°, +8.4375° between groups. This spaces
16 directions uniformly modulo 90°. Keep the 20 mm gap perpendicular to
each cut, the polygon, cassettes and support rings fixed. Recheck all native
controls. Splitting the steel away from the cassette seam requires a new
mounting and assembly review. This test cannot qualify those interfaces.
