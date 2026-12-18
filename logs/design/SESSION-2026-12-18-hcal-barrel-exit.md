# HCAL Barrel naming and service exit

## User request

Ok, the step layout it is then, no need to call it differently, if the step volume and HCAL barrel volume are the same technology, just call them HCAL Barrel.

Also, CMS shows an interesting Barrel/Endcap Split for the HCAL with an almost 45 degree routing of cables outwards - is this something that could help us ?

## Outcome

[Draft #171](https://github.com/asalzburger/nodd/pull/171) already hosts this
prototype. We updated that draft at the user's direction. The [drawing](../../docs/validation/stepped-hcal/layout.svg)
uses one HCAL Barrel outline and colour. The dimensions, technology,
readout keys, DD4hep solids and previous native results are unchanged.
The two technical ID ranges remain distinct to avoid collisions.

The [service screen](../../docs/validation/stepped-hcal/exit.md) records
two primary CMS sources, both angle conventions, sector-face limits
and an extra-row proposal. CMS identifies a 53° service gap to the beam
line. Across the full radial span that costs 1944 mm in axial run. After
the existing turn, one additional row per end of the outer 52 layers
would leave a 340 mm opening with 30 mm of turn-position slack after
the access test. Two extra rows fail. The smaller opening is an analytic
proposal. No geometry change, new transport result or sign-off follows.
The axial handoff and two-plane collector require engineering work.

The independent SysArch check on b67e671f reproduced the short tangent
limits, full radial handoff bounds and sensitivity to collector depth
using arithmetic and sampled paths. The coordinator separately evaluated
the one-row extension. Agent role assigned explicitly. Native profile
loading unverified. The coordinator inspected CMS references and the
prior drawing, regenerated the figures and checked the published numbers.
The existing authenticated CLI handled GitHub metadata and discussion
capture after the integration's earlier write limitation.

## Usage

The [recovery inventory](../usage/USAGE-2026-12-18-hcal-barrel-exit.json)
selects only two closed turns by exact visible ID. The previous coordinator
turn adds 10,491,913 tokens to its original session. The SysArch turn here
adds 1,100,106, with 1,095,329 input and 4,777 output. The current active
coordinator is excluded. Historical turns are excluded from these additions.
No estimates, private model state or raw tool output are included.

### EXIT-ANGLE assignment

```json
{
  "id": "EXIT-ANGLE",
  "role": "SysArch",
  "input_revision": "b67e671f43955a8def534eb5c2ce3599046a655c",
  "inputs": [
    "tools/hcal_response/sector_model.py",
    "docs/validation/service-sector/README.md",
    "docs/validation/stepped-hcal/README.md"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Check whether a 45 or 53 degree to beam straight diagonal in the existing E/600 service window can improve egress. Include 400 mm turns split around a finite tangent and full-depth slope, keeping the collector and access stress bound. Do an independent geometry arithmetic review, no native or online work. Return concise results promptly. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Numerical limits, possible benefits and adverse effects for this small follow-up.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```
