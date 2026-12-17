# DES-039 · E with a 600 mm exit and the forward transition

**DRAFT / isolated PROTOTYPE · 17 December 2026 · human sign-off pending**

The user chose E after [the service comparison](../../validation/service-sector/README.md).
Carry the recommended 600 mm exit into this study. Keep the 400 mm warm
ECAL gap and the 43-row HCAL with half-length 5740 and endcap at 6340–8930.
This direction fixes the working geometry for the next experiment. Baseline
adoption and engineering approval remain separate decisions.

## Model inputs and proposed nODD design choices

Use the project inputs at `a145c72383c5091dc8860cdd1d386523de29aaf6`.
[DES-039](../DES-039-common-forward-calorimeter.md) and
[ADR-010](../../decisions/ADR-010-common-forward-calorimeter.md) supply the
fixed R50–290 core at |z| 4850–6650, finite tungsten and fibre matrix, services
and material references. [Earlier options](../../validation/coupled-calorimeters/interfaces.md)
supply the translated collar and R281 constraint. Dimensions in mm.

Compare four separate assemblies. F0 omits the collar to measure the deficit.
F1 shifts the full R450 body upstream to 3950, giving 60 from the end of its
collector to ECAL. F2 narrows the package to R281 for 20 clearance to R301.
Keep 20 of outer radial allowance, hence sampling to R261. Start at 4350 to
fit the 440 body and 50 collector before the core with 10 to spare. F3 keeps
the original collar at 4400 and reserves a stepped ECAL pocket to R470 and
|z| 4910, leaving 20 beyond the R450 body and 4890 collector. The unchanged
historical placement in the unmodified vessel is an interference control.

For F3 bound the loss by removing the original ECAL contents inside R569
from the 4500 front through 5010. The outer limit is 470 plus the existing
25/49/25 radial wall stack. The downstream limit is 4910 plus the 25/50/25
front stack. Restore a stepped aluminium and vacuum closure on this footprint.
Count no speculative replacement sampling. This analytical construction
requires new wheels, supports, cooling and readout before implementation.

## Tests before choosing a forward candidate

Trace both ends through the native ECAL, repacked HCAL and finite FCAL
components on common straight rays. Separate total radiation and nuclear
interaction lengths, sampling material and finite silica crossings. Test
aligned seams and the high-|η| aperture, pipe continuation, possible shielding,
mount envelopes and the updated rear service handoff. Show losses as well as
gains against F0. All reported comparisons are **inferences** conditional on
these choices. No shower, machine clearance, optical efficiency, sealed vessel
or fully integrated detector claim. Leave existing exports and defaults intact.

[Study and reproduction](../../validation/e600-forward/README.md)

For the rear interface test use the [service allocation](../../validation/e600-forward/interfaces.md).
Turn the R294 collar line first, at u8993, and the R284 core line at u9053,
through radius 18 to R5950. This order avoids crossing the outer axial line.
Use a 20 X₀ diagnostic threshold to show partial depth near a transition,
without treating it as an efficiency requirement.
