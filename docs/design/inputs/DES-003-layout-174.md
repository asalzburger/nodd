# DES-003 · Tracker exits and two endcap interfaces

**DRAFT / analytical PROTOTYPE · 2026-12-18 · unapproved**

[Issue #174](https://github.com/asalzburger/nodd/issues/174) marks three
regions on [ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md).
Use the [drawing inputs](../../layouts/LAYOUT-002-ADR014.json) at
`8b480f59a5d3de4fb9e93dc19315b573e445503a` on both ends. The annotation is a
locator, never a dimensional input. Its PNG SHA-256 is
`e6ae9079fb359bd304a585df01e99a8288489063a75378731ad939f47260f15e`.
Use mm, outward u = |z| and HCAL face apothems.

## Proposed nODD design choices for the screen

1. Keep DES043 handoffs. Test a passive signal patch in the brown box,
   downstream of the strip trays and inside the 1240 bore. Reserve u3600–3700
   under common mechanics outside the tracker, at R850. Use one 240 × 180
   face per ordinary ECAL sector, leaving both utility sectors alone.
   The tangential width fits inside 22.5° at the inner radius of 760.
   A 100 axial allowance tests plugs and access separately from material.
   Bound a sparse support, insulating carrier and contacts by 1 mm equivalent
   Al, 2 mm polyimide and 0.035 mm Cu, and vary all together by ×0.5 and ×2.
   These are round fixture budgets to expose sensitivity, without a selected
   connector, vendor, PCB or active conversion technology. Use 10 mm pitch
   for strip packages and 5 mm for individual pixel link footprints as
   a separate capacity test. No credit for optical multiplexing.
2. Try a constant-azimuth OD90 bundle envelope with 80 clear bore, 40%
   fill and 25% spare. Use the DES-010 packing stress on reference counts.
   The 5 radial difference allows wrapping, with mass unspecified. Leave
   20 outside the jacket. Test two R150 bends at the midpoint of the cyan
   band, then use the ADR-014 R400 exit geometry in separate azimuthal
   slots. R150 is a trial for individual flexible lines without rigid conduit.
   Compare R400 at the second corner. Do not shrink the ECAL service lane
   or assume power, cooling or all upstream links fit.
3. Test 100 inward at the outer ECAL wheel only (one quarter of the warm
   gap), carrying its full 650 sampling depth. Check both corner clearance
   and rays across wheel edges. Retain the F1 collector and central wheels.
   Compare with rigid endcap translation. No cryostat redesign is implied.
4. Test an inner HCAL step at apothem 2800. Its polygon corners stay below
   the bus. Advance in whole 43 periods, keeping at least a trial 120
   service/access depth plus 20 at the ECAL rear. This borrows the scale
   of the Barrel collector as a sensitivity, without assigning a real
   Endcap manifold. Compare adding periods and moving a fixed-depth core.
   Check rigid motion against the full sweep and the 50 access test.

## Evidence contract

**FACT.** Pure-material densities and radiation lengths come from the
density and radiation-length rows of the PDG tables catalogued in the
[manifest](../../../reference/manifest.yaml). See the table in the report.
Use the repository inventories for provisional package counts and fractions.

**INFERENCE.** Use area × equivalent thickness for panel mass, constituent
area × new path length for cables and Σ thickness / X₀ for a normal hit.
Separate local, azimuthal, and whole-end quantities. Compare changes in
straight path through sampling envelopes against unchanged controls at
the same η. A loss falsifies a simple thickness argument. Success alone
does not qualify X₀, interaction depth, reconstruction or energy response.
Require a new design review before changing [the selector](../../../detector/config/combined-calorimeter-baseline.json).
