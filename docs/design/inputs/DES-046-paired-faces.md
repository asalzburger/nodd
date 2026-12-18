# HCAL Barrel and Endcap service interface

**DRAFT / isolated PROTOTYPE · 18 December 2026**

The user selected a CMS-inspired stepped interface and asked to optimise
both faces together. This is a follow-up to the [HCAL Barrel](DES-046-stepped-barrel.md)
and the [service screen](../../validation/stepped-hcal/exit.md).
Engineering ownership, approval and production integration remain open.

**FACT about the model.** At `2b5f0b1e5f8247778511924d6ba487d93fd1ae9a`
[ADR-012](../../decisions/ADR-012-e600-f1-calorimeters.md) E/600 F1 has a
5740 mm barrel half-length, endcap faces at 6340 and 8930, a 300 mm bore
apothem, 60 full 43 mm repeats, 16 sectors and a 6-bit HCAL layer field.
[DES-038](../DES-038-hcal-endcap-common-module.md) and
[DES-046](../DES-046-hcal-sector-edge-coverage.md) supply the common
carrier, quarter-plate construction and edge units. Retain the ECAL,
the F1 assembly, outer envelope, central 20.3 mm clearance, all installed
sensors and their addresses. Use the [E/600 service study](../../validation/service-sector/README.md)
for both signed ends. The CMS precedent and source identifiers are in the
linked service screen. No CMS dimensions are imposed on these faces.

**NODD DESIGN CHOICE.** Keep the 400 mm radius exit turn, limiting OD100
jacket, 20 mm reserve, 120 mm barrel collector and 50 mm combined motion
and extraction test. Compare whole additional rows at both ends of a
contiguous outer group of barrel layers. Prefer the greatest feasible row
extension, then preserve as much turn-position range as possible. Among
ties extend the most barrel layers. For each barrel alternative fit the
largest endcap faces through its retained turn range, rounded inward to a
10 mm grid (one inner-frame thickness). Keep up to four extra whole
sampling periods, the available layer codes, with a shared backing from
the existing endcap. Do not clip a cassette. Compare with the limiting
50 mm interval and a full-radius advance. These priorities favour access
and sampling coverage. Additional mass, cost and structural support
are review items.

**INFERENCE.** The outer barrel extensions constrain the earliest turn,
while the endcap noses constrain the latest. Projecting each endcap
polygon to its circumscribed radius protects the worst azimuth. A
full-radius extension can fit at a fixed turn and still fail the movement
test. Require physical stack closure, both end signs, identifier checks,
native overlap and material checks and a comparison with the unchanged
#171 scan. External services are clearance envelopes only.
