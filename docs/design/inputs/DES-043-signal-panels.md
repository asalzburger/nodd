# DES-043 · Passive tracker signal panels and radial exits

**DRAFT / isolated DD4hep PROTOTYPE · 2026-12-18 · engineering approval pending**

Use [the interface study](../../validation/layout-174/README.md) and
[its design input](DES-003-layout-174.md) at
`fb6f1be60f59cf6ced66a00810ce5448c43adbfc`. Keep
[ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md), its 400 mm
warm ECAL opening and the [maintained tracker](../../../detector/config/tracker.json)
unchanged. Use mm and outward distance u = |z|. The new fixture owns
only passive material after existing handoffs. The panel bay starts at
the tracker boundary u3600. Its upstream links would require coordination
inside the tracker region.

## Inputs and decisions

**FACT about the frozen models.** [DES-043](../DES-043-short-strip-service-redesign.md)
and the [integration ledger](../../validation/DES-043/integration/summary.json)
give 792 short-strip optical groups per end. The final
[long-strip trunk](../../validation/DES-023/inventory.json.gz) carries 604
harnesses per end. The [reference pixel screen](../../validation/DES-019/service-accounting.json)
and [barrel link allowances](../../validation/DES-012/PR34/engineering/screening.json)
imply 5328 negative and 5396 positive unit link footprints. These are
inherited budgets. The pixel trunk and neck still exceed capacity.
The short-strip and long-strip exits have different sector origins.
The pixel rear turn has three 90° source regions. See
[the pixel configuration](../../../detector/config/pixel-detector-balanced.json)
and the two [short](../../../tools/short_strip_redesign/integrated_services.py)
and [long](../../../tools/long_strip_endcap/export.py) service builders.

**NODD DESIGN CHOICE.** Implement the 14 ordinary slots of the interface
study per end, leaving utility sectors 0 and 8 free of outward bundles.
Use the positive 470 mm arc offset at R3039.5 for both signs. Place
one 240 × 180 panel centred at R850 and u3650 per slot. Use contiguous
1 Al, 2 polyimide and 0.035 Cu equivalent sheets, centred within the
100 axial bay, with a signal lead to each face. Retain the 90 outer
diameter, 80 clear diameter, 20 external allowance and two trial R150
bends. Use the R400 outer turn and stop at R5950. The 5 mm radial
jacket allocation has no assigned solid mass. Keep strip power, cooling,
active conversion, mounts, receiver hardware and installation slack out
of the signal ledger.

**NODD DESIGN CHOICE.** Continue the three handoffs axially to u3510.
Use the outer 60 mm of the pixel rear face and the interiors between
the two 0.5 mm walls of each strip tray. Test a shared redistribution
annulus at R620–1170, u3510–3570, leaving 30 mm to the bay and 70 mm
to the conditional vessel bore. This location clears both strip trays.
Equalize the reference pixel inventory across its three source regions.
Route integer groups to balanced slots around the ring, retaining
source counts. Charge one radial leg to R850, a shorter azimuthal arc
at R850 and the full 60 mm axial depth per link. Dilute the resulting
material over the annulus to expose the mass cost of angular redistribution.
This bounded material model does not resolve individual crossovers,
bend radii, strain relief or in-plane packing. It cannot certify buildability.

## Evidence contract

**INFERENCE.** Multiply each new centreline length by its assigned
constituent areas. Use the [interface table](../../validation/layout-174/README.md#how-much-material)
for densities and radiation lengths (SRC-PDG-ALUMINUM-2025,
SRC-PDG-COPPER-2025, SRC-PDG-MATERIALS-DES002 and SRC-PDG-FUSED-SILICA-2020
in the [manifest](../../../reference/manifest.yaml)). Treat unfilled
capacity as air. Compare non-air mass after u3700 along the route to
the previous analytical ledger separately from all new upstream material.
Keep normal-incidence sheet budgets, azimuth averages and track integrals
distinct. Verify positive capacities, proper rotations, signed endpoints,
overlaps, routes and the failing doubled-pixel control. Report the native
geometry test separately from analytic checks against surrounding envelopes.
A full detector union, actual connectors, an updated pixel netlist and
routing qualification remain open. No change to the production export or
human approval is implied.
