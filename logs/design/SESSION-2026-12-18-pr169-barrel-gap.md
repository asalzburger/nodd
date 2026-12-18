# Barrel service space in the combined E/600 drawing

User request, verbatim — “For PR #169: What will fill the radial gap between ECAL and HCAL in the barrel and can you update the drawing for that ?”

## Evidence and change

The coordinator started from the clean [PR #169](https://github.com/asalzburger/nodd/pull/169)
branch at `0180539e50833dfb1f644d6ad40aa5bd696e13ed`. The request concerns
an existing figure. The PR was already open for review. Its state was preserved.
The [interface note](../../docs/validation/combined-calo/interfaces.md#barrel-service-space)
traces the radial separation to the combined envelopes and the proposed
takeoffs to the E/600 sector study. The [updated overview](../../docs/validation/combined-calo/overview.svg)
shows the 488.3 mm barrel gap, the 3000–4000 mm takeoff zone, the 140 mm
lane in the narrower 181 mm endcap passage and the 600 mm outward exit.
The central span has no specified continuous fill. Actual service penetrations,
support and access remain unresolved. The drawing conveys a reservation only.

## Verification

The initial import of both geometry studies in one Python process selected
the forward model for an HCAL import. The overlay now reads the existing
E/600 path calculator in a separate interpreter. It compares the regenerated
record to the committed case and cross-checks the combined dimensions.
The coordinator completed this bounded illustration change directly.
No new physical proposal, formal assessment or sign-off was made.

Regenerated SVG and PNG from the retained #169 scans with NumPy 2.5.4
and Matplotlib 3.11.2. Inspected the rendered SVG, checked the PNG and
local links, and verified byte identity of the numerical report and both
material figures. Six combined and six service-sector tests and the software
inventory check passed. No new native detector or transport run was needed.
The GitHub connector returned 403 on the description edit. The authenticated
CLI checked the previous text, updated it and refreshed the discussion
snapshot at `09ad91febc1b4ca53e9953c6dbbbb33caef9f06e`.

## Usage coverage

The current coordinator turn has no closed counter yet. No new specialist
turns were used. Existing observations remain with their original session.
