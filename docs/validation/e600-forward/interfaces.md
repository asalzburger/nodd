# E600 forward interfaces and exclusions

**DRAFT / PROTOTYPE · 2026-12-17 · E600-INTERFACES**

Source `a145c72383c5091dc8860cdd1d386523de29aaf6`.
This note precedes [e600_services.py](../../../tools/forward_calorimeter/e600_services.py).
It applies the [DES-039](../../design/DES-039-common-forward-calorimeter.md)
and [ADR-010](../../decisions/ADR-010-common-forward-calorimeter.md) interfaces
to ECAL u4500–5660, HCAL6340–8930, and a new rear handoff8980–9130 to R5950.
Here u=abs(z); every table applies to both signed ends. The negative end uses
the proper Rx(pi) rotation: global z=−u, phi=−phi_local, determinant+1, retaining
sampling/readout order. The [E600 sector result](../service-sector/results.json)
has90 mm nominal window slack and40 mm after its chosen motion/access allowance;
it does not qualify this forward assembly, its structure or hydraulic system.

All existing dimensions are **model facts**, arithmetic is **inference**, and
new route/support/shielding fixtures are **proposed nODD design choices** without
human sign-off. No new materials, installed machine pipe or load capacity are
asserted. Existing common core remains u4850–6650, R50–290.

## Four explicit alternatives

| Option | Collar body / collector u [mm] | Principal interface result |
| --- | --- | --- |
| F0 | absent | Clean no-collar control; forward coverage remains an explicit deficit |
| F1 |3950–4390 /4390–4440, R450 |60 mm collector-to-ECAL front;100 mm beyond conditional solenoid end3850 |
| F2 |4350–4790 /4790–4840, R281 |20 mm to normal ECAL R301 bore;10 mm collector-to-core-front axial allowance; new sampling/optics/collector design |
| F3 |4400–4840 /4840–4890, R450 |Needs an ECAL inner pocket R470 through u4500–4910;20 mm radial to collar and20 mm after collector |

F1 is821.9 mm beyond the last retained tracker sensitive bound3128.1; F2 and F3
give1221.9/1271.9 mm. These sensitive bounds omit passive services. Solenoid axial
clearances are500/550 mm for F2/F3. The core starts1000 mm beyond3850. These are
envelope separations, not proof of mounting/access or complete magnetic geometry.

F3 cannot retain the original LAr inner-front geometry unchanged: its pocket
crosses cold/warm walls and the inner first-wheel region, including the first
300 mm of sampling from4610 to4910. The pocket wall, vacuum, support and readout
must be designed and its lost sampling accounted for. The returning R301 bore
after4910 must still pass the R298 service neck.

## Corrected collar takeoffs and separate services

**Model discrepancy:** [inputs.json](../../../tools/forward_calorimeter/inputs.json)
sets the full collar's actual cooling takeoff at **R444**, while the historical
`service_screen` in [model.py](../../../tools/forward_calorimeter/model.py)
hardcodes435. Its old435-based path is not connected to the physical takeoff.
The corrected two18 mm elbow path444→426→312→294 has a114 mm radial straight,
not105; its6 mm tube reaches R447, not438. In a50 mm collector, use centreline
u offsets7→25→25→43; tube bounds are4…46, leaving4 mm at either face.

F2's275→294 outward offset is only19 mm. Two complete18 mm quarter-elbows would
require a negative17 mm radial straight and **fail**. A proposed two-arc S bend
uses angle `acos(1−19/36)` and31.733 mm axial advance; its6 mm tube needs37.733 mm.
Centre this in50 mm, giving6.133 mm nominal axial margin per face. This is bend
arithmetic, not a qualified tube process or a new native fitting.

Keep core services at their source R284 and collar services at R294, at the
source supply/return azimuths11.25/191.25°. Their two separate6 mm circuits have
4 mm nominal surface separation. Separate4 mm purge lines at101.25° and6 mm
square electrical bundles at56.25° have their own radial lanes. The outer collar
bundle corner is R297.015, leaving0.985 mm inside R298; that neck has only3 mm
to ECAL and2 mm to HCAL. These margins do not include clips, insulation or motion.
The core cooler and collar takeoffs retain different axial origins; no shared
fluid manifold is implied.

**Proposed receiving allocations:** core coolant radial-turn envelope8990–9032,
collar coolant9050–9092, and dry/electrical routing9100–9120, all inside8980–9130.
Use distinct phi sectors and outward receivers at R5950. The allocations keep
18 mm between coolant bands and8 mm before the last data band; actual connector,
valve, bend and shared-muon/magnet capacity remain open. They do not borrow ECAL
rear-window space. The old7905.9–8055.9 plane lies inside this deep HCAL.

## Machine, shielding and supports

The configured R27.8 pipe ends at4000; extending it through the R50 bore is a
conditional machine control with22.2 mm radial space. Additional support/shield
envelopes of10/20 mm leave12.2/2.2 mm. A25 mm allowance exceeds the aperture by
2.8 mm and **fails**. None is a selected shielding thickness or material; beam
heat, radiation/backscatter, vacuum transitions and real downstream aperture
remain unknown. The same machine checks apply to F0; removing the collar does
not approve a beam line.

**Proposed mount exclusions:** four10 mm tangential ×5 mm radial keys at phi
0/90/180/270°, R290–295, in50 mm axial sockets at core4850–4900 and6600–6650.
Their outer corner295.042 leaves4.958 mm to the HCAL R300 circle and5.958 mm to
the ECAL R301 bore. Place collar keys at R450–455 (F1/F3) or281–286 (F2), near
its front/rear ends, with independent sockets and no loads on the pipe or LAr
closure. F3 keys still require its enlarged pocket. These are unmaterialised
exclusions; they are not support strength or stiffness results.

The retained partial inventories are4.8402 tonnes/core and1.1052 tonnes/full
collar per end, giving approximately47.48/10.84 kN gravity loads. They omit
external mounts and detailed electronics. F2 needs a new inventory. Load sharing,
cantilever span, magnetic/seismic loads, cooldown, deflection and withdrawal
remain open. The R290–298 service neck and mount-key radial ranges overlap, so
their distinct phi sectors and finite sweeps must be retained; an annular drawing
cannot allocate their complete volume twice.

## Verification boundary

The stdlib screen checks both signs, collar/collector versus normal or pocketed
ECAL envelopes, correction of444 versus435, F2 quarter-turn failure, finite bend
bounds, angular separation, downstream bands, machine-aperture sensitivity and
mount-corner arithmetic. It preserves failed controls and unknown engineering
quantities. No native construction, material subtraction, installed service,
hydraulic, structural, shielding or physics acceptance follows. CaloTech owns
local endpoints, SysArch shared space, and human machine/mechanical/magnet/muon
owners must close their respective interfaces.
