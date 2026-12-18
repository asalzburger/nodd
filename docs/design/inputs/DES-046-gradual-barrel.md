# HCAL Barrel lengths along the service bends

**DRAFT / working PROTOTYPE · 2026-12-18**

The user asked to lengthen successive radial layers gradually around both
bends. Preserve [ADR-013](../../decisions/ADR-013-combined-calorimeter-baseline.md)
as the comparison control. On 2026-12-18 the user selected the first
profile, following only the inner and outer bends, as the new working
baseline in [ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md).
The fully gradual case is rejected. Human technical review is open.

**FACT about the model.** At `8b217d9b79cbbb8256718abc890a1a1fd3805ac6`
the [service paths](../../../tools/hcal_response/sector_model.py) have
opposing 400 mm arcs from R2547 to R3039.5 and a final 400 mm bend
to the radial exit. Apply the [inner constraints](../../validation/stepped-hcal/README.md)
and [outer window](../../validation/hcal-interface/README.md) together.
Retain both signs, all ECAL and forward components, both endcaps, layer
radii, the 20.3 mm central gap and the 6000 mm maximum barrel half-length.

**NODD DESIGN CHOICE.** Use the existing 10 mm machining grid for end
positions. Keep the 20 mm flange and 80 mm minimum cassette clearance.
Keep paired, intact 260 mm pitch rows with their original phase and
address. Append new pairs only where both ends fit. Keep 120 mm for a
collector beyond each face and 20 mm clear of the OD100 envelope.
Preserve the full exit-turn range 5790–5870, including the 50 mm access
test. Project entire radial bands onto the bend plane. No new service
hardware, cable allocation or structural credit is implied.

Compare two trial profiles in the same native model. First follow the
inner bend as far as possible and extend the next eight layers without
losing existing rows. Use increments up to 50 mm there, comparable to
the 43 mm radial pitch and sufficient to reach the first new paired row
at layer 5. Ease the last three increments into the fixed outer length.
Then limit every rise across the long straight service run to one
260 mm row pitch. Extend as far as this limit permits until the exit
region, then taper the rise. Test the sampling cost before changing
the baseline.

**INFERENCE.** The straight bus separates the two sets of radial layers.
Keeping the same bus and every cassette can leave a large discontinuity
even after both bends have been followed. Compare absolute clearances,
channel inventories and paired finite path changes for both proposals.
