# LAYOUT-002 — Restored LAr and combined calorimeter working baseline

## Tracker and calorimeter prototype · 2026-12-18

The 400 mm warm ECAL opening carries tracker signals at |z| = 4300 mm.
The ECAL Barrel route bends at 3660 mm and reaches R3039.5 at 4398.54 mm.
The two routes share the exit in projection and use different azimuths.
The outer HCAL opening is 316 mm. The central radial clearance stays 20.3 mm.

[![Signed R–Z and enlargements of the two HCAL Barrel bends](figures/LAYOUT-002-prototype-rz.png)](figures/LAYOUT-002-prototype-rz.svg)

[R–Z SVG](figures/LAYOUT-002-prototype-rz.svg) · [PNG](figures/LAYOUT-002-prototype-rz.png) ·
[PDF](figures/LAYOUT-002-prototype-rz.pdf) · [Drawing inputs](LAYOUT-002-prototype.json)

[![Tracker patch panels and the separate service lanes on the axial run](figures/LAYOUT-002-prototype-xy.png)](figures/LAYOUT-002-prototype-xy.svg)

[End views SVG](figures/LAYOUT-002-prototype-xy.svg) · [PNG](figures/LAYOUT-002-prototype-xy.png) ·
[PDF](figures/LAYOUT-002-prototype-xy.pdf) · [Bend detail](../validation/hcal-entry/entry.svg) ·
[Measured depth changes](../validation/hcal-entry/paths.svg)

### What the drawings combine

| Merged study | Contribution at each end |
| --- | --- |
| [#176](https://github.com/asalzburger/nodd/pull/176) · [Tracker signals](../validation/tracker-panels/README.md) | 14 panels at R850 and abs(z) = 3650 mm. Slots 0 and 8 remain available to ECAL utilities. |
| [#177](https://github.com/asalzburger/nodd/pull/177) · [Compact Endcap](../validation/compact-hcal/README.md) | 12 stepped periods followed by 46 full periods. The rear moves inward by 626 mm. F1 coolant lines reach R5950. |
| [#178](https://github.com/asalzburger/nodd/pull/178) · [Later entry](../validation/hcal-entry/README.md) | 11 short HCAL Barrel layers gain 560 mm each. The step to the longer layers is 1640 mm. |

The end views use global azimuth on both sides. The panel faces and
jacket sections use independent scales. In R–Z the teal band shows the
100 mm ECAL jacket with 20 mm clearance on each side. The violet tracker
line and blue F1 lines mark centrelines. The service curves include
proposed connections inside the vessels. The ECAL cold connections
still need engineering work.

### Before joint Geant4 campaigns

The [native receipt](../validation/hcal-entry/results.json) covers six
calorimeter systems, including the two readout systems labelled HCAL
Barrel here. A separate overlap check adds 392 passive tracker pieces
and 1512 external ECAL jacket volumes filled with Air. Both checks found
zero overlaps or extrusions at 0.001 mm. Those jacket volumes reserve
space only. The [DES043 tracker](../validation/DES-043/integration/README.md)
supplies the sensitive bounds shown here. The active tracker and
conditional 3 T solenoid are absent from the overlap fixture.

Before transport, assemble and check the intended sensitive systems in
one world, verify readouts and decide how to model service material.
The pixel trunk and neck reach 103% and 140% of capacity. The
[wet launch](../validation/hcal-entry/ports.md) conflicts with boards
and nitrogen connections. Record any exclusions alongside the campaign
geometry. The straight-ray results alone cannot establish shower response.

### Reproduce the views

From the repository root, use standard Python and librsvg. The
[generator](../../tools/hcal_entry/prototype.py) reads the committed
receipts and service models. Use `--check` to verify the manifest and
both SVGs without writing files.

```sh
python3 -B tools/hcal_entry/prototype.py
for view in rz xy; do
  f=docs/layouts/figures/LAYOUT-002-prototype-$view
  rsvg-convert -w 2750 "$f.svg" -o "$f.png"
  rsvg-convert -f pdf "$f.svg" -o "$f.pdf"
done
python3 -B tools/hcal_entry/prototype.py --check
```

## Selected control · ADR-014

[ADR-014](../decisions/ADR-014-hcal-barrel-bends.md) selects the HCAL
Barrel following the inner and outer service bends. The 2200 mm change
beside the straight cable run preserves existing rows. The paired Endcap,
E/600 warm gap and service exit, and F1 collar and core are unchanged.

[![Signed R–Z with both HCAL Barrel bends](figures/LAYOUT-002-ADR014-rz.png)](figures/LAYOUT-002-ADR014-rz.svg)

[SVG](figures/LAYOUT-002-ADR014-rz.svg) · [PNG](figures/LAYOUT-002-ADR014-rz.png) ·
[PDF](figures/LAYOUT-002-ADR014-rz.pdf) · [Drawing input](LAYOUT-002-ADR014.json) ·
[Selected compact](../../detector/config/combined-calorimeter-baseline.json) ·
[Native checks](../validation/hcal-gradual/README.md) · [Reproduce](../validation/hcal-gradual/reproduce.md)

The drawing combines DES043 sensitive bounds, beam pipe and conditional
3 T solenoid with the six-collection calorimeter prototype. The insets
show the nominal service route at |z| = 5825 mm for the exit turn.
The separate tracker plus ECAL export retains its 1 m control. Full
integration, engineering sign-off and matched showers remain open.

[Tracker patch locations and the two marked endcap gaps](../validation/layout-174/README.md)
explains the services omitted from this view, possible cable routes and
the limits of stepped faces. These trials leave ADR-014 unchanged.

## Components in the merged prototype

The user selected the restored LAr technology on 2026-11-18.
The [selection record](../design/inputs/ECAL-baseline-selection-2026-11-18.md)
identifies the restored PR148 model. Its updated barrel fits the retained
tracker/solenoid reservation and keeps 1.8 mm Pb and ALLEGRO-style inclination.

| Component | Prototype dimensions and inputs | Scope |
| --- | --- | --- |
| Tracker | Maintained DES043, 46,682 sensitive planes | Included in maintained tracker+ECAL export. [Passive signal panels and routes](../validation/tracker-panels/README.md) are a separate prototype through the same 400 mm opening. |
| LAr barrel | 1248 periods, 50.18°, sampling R1772.8–2350 mm; warm R1700–2641.7 mm, half-length4100 mm | Actual restored geometry and local services |
| LAr endcaps | 650 mm sampling, three turbine wheels, warm R301–2949 mm, abs(z)=4500–5660 mm | Merged PR151 variant: 400 mm warm barrel/endcap gap; local services retained |
| Solenoid | Conditional3T, 1640 mm outer assembly reservation +60 mm interface | Envelope context; not built in tracker+ECAL compact |
| HCAL Barrel | 20.3 mm central radial clearance, 71 layers | Half-lengths of 3700–4100 and 5740–6000 mm around the bends, 316 mm outer opening |
| HCAL Endcap | Twelve periods from 5800 mm, full stack at 6316–8304 mm | 140 mm from the ECAL rear to the first inner period |
| FCAL | F1 full collar and core | Shared forward interfaces and seam response remain under review |

## November composite and tracker plus ECAL control

![Earlier tracker, solenoid reservation, 400 mm-gap LAr and standalone HCAL](figures/LAYOUT-002-DES046-gap400-rz.png)

[November composite named input](LAYOUT-002-DES046-gap400.json) · [SVG](figures/LAYOUT-002-DES046-gap400-rz.svg) · [PDF](figures/LAYOUT-002-DES046-gap400-rz.pdf) ·
[Baseline export and validation recipe](../../tools/calorimeter_baselines/README.md) ·
[Restored 10k controls/calibration](../validation/lar-restored/README.md) ·
[Updated native sector comparison](../validation/sector-gap-restored/README.md)

The November drawing explicitly uses the 400 mm-gap recipe merged in
[PR151](https://github.com/asalzburger/nodd/pull/151), with both complete endcaps
translated 600 mm toward the IP. The maintained default export manifest still
points to the 1 m variant; the two recipes remain distinct. HCAL stays at its
actual independently validated coordinates. The physical ECAL envelopes and retained tracker sensitive
bounds use equal axial/radial scales. Tracker passives are omitted visually.
The maintained compact contains tracker+ECAL. HCAL is independently constructed
in its standalone prototype; the composite drawing does not imply a shared
native detector. The solenoid remains an unconstructed allocation.
No field or combined-detector response is inferred. Calibration models retain
ECAL-only identity guards; they are not automatically transferred to this union.

The [compact Endcap prototype](../validation/compact-hcal/README.md) preserves the 400 mm ECAL opening and tests a rear face at |z| = 8304 mm. ADR-014 remains the control.

## Deep segmented HCAL proposal — 2026-11-20

[DES-045](../design/DES-045-hcal-restored-ecal-pion50.md) adapts the unchanged
DES-036 common hardware to these restored ECAL envelopes. The isolated HCAL
has60 sampling layers,30mm steel per layer and30mm tile pitch. Its barrel
spans apothems3130–5720mm and |z|≤6260mm; endcaps span |z|6760–9350mm with
300/5710mm bore/outer apothems. For that original 1 m ECAL recipe the rear-service interval was500mm. With
the merged400mm ECAL gap and unchanged HCAL coordinates, the ECAL rear to
HCAL front interval is1100mm; the HCAL barrel/endcap exit window stays500mm.
This2590mm depth proposal supersedes the old1495.9mm outline for this study;
it is not inserted into the maintained tracker+ECAL compact.

![HCAL envelope and physical segmentation proposal](../validation/hcal50/figures/hcal-fit-segmentation.png)

[Named physical inputs](../../tools/hcal_response/config.json) ·
[Standalone export](../../tools/hcal_response/README.md) ·
[50GeV pion protocol](../validation/hcal50/protocol.md).
Outer service handoff5950mm, FCAL and outer magnet/muon interfaces require
separate integration. DRAFT/PROTOTYPE; no engineering sign-off.

[DES046](../design/DES-046-hcal-sector-edge-coverage.md) subsequently amends
barrel sector-edge coverage with small physical cassettes and2mmguides.
The global HCAL outline and this R–Z envelope context do not change; the
[new standalone sample protocol](../validation/hcal50-edge/protocol.md)
keeps the previous study as a dated control. Structural and external service
qualification remain separate.

## Historical original LAr / FCAL context

The following dated candidate and figures retain the original larger-radius
LAr geometry and previous FCAL interfaces. They are historical controls, not
the current baseline dimensions. In particular, their rear FCAL handoff precedes
the new HCAL back and needs redesign/validation before integration.


**Historical ECAL selection · DRAFT / PROTOTYPE · recorded 2026-11-17.**
[Human review direction and selection record](../design/inputs/ECAL-baseline-selection-2026-11-17.md) chose ALLEGRO-style LAr with a 400 mm warm gap before the restored 2026-11-18 selection above. Its warm endcaps occupy abs(z)=4500-5460 mm. The full-layout figure and component table below retain the independently validated 800 mm integration control (4900-5860 mm), including the old collar proposal; they do not establish a fit for the new selected design. The tracker and conditional inner magnet are shared with 01. The LAr component envelopes remain pinned to their independent proposal; DES039 adds a common forward body and a short EM collar.

![LAYOUT-002 with common forward body and short EM collar](figures/LAYOUT-002-DES043-rz.png)

| Component | Candidate features | Evidence / status |
| --- | --- | --- |
| Tracker | Gen3 mixed pixels and strips, 46,682 sensitive planes (DES043) | [DES025](../design/DES-025-tracker-dd4hep-gen3.md); [PR104 — selected baseline](https://github.com/asalzburger/nodd/pull/104) |
| Inner solenoid | 3 T central target; unchanged inner allocation | [PR64](https://github.com/asalzburger/nodd/pull/64); conditional |
| LAr ECAL | ALLEGRO-style inclined barrel and three-wheel turbine endcaps; reusable solid period mothers in the maintained DD4hep export; package R301–2949 mm, abs(z)=4900–5860 mm | [DES032](../design/DES-032-allegro-lar-barrel.md), [DES033](../design/DES-033-allegro-lar-endcaps.md); [placement investigation PR138](https://github.com/asalzburger/nodd/pull/138), [default-export checks](../validation/lar-placement-default/README.md) |
| HCAL | Steel/scintillator context; endcap abs(z)=6360–7855.9 mm, minimum bore300 mm | Pinned DES033 envelope; detailed neighbouring HCAL not imported |
| Common FCAL | Tungsten/quartz fibres, R50–290 mm, abs(z)=4850–6650 mm; 1200 mm sampling | [DES039](../design/DES-039-common-forward-calorimeter.md); isolated prototype |
| EM collar | Same technology, R50–450 mm, abs(z)=4400–4840 mm; 100 mm sampling | [ADR010](../decisions/ADR-010-common-forward-calorimeter.md); bridges geometric EM handover |
| Forward services | Collar collector4840–4890 mm, new R298 mm neck; rear radial handoff7905.9–8055.9 mm to R4850 mm | Explicit draft additions; complete manifold/load/cooling qualification pending |
| Muon system / magnets | Absent | Future work |

The R50 mm bore is an explicit amendment of the former empty R80 mm allocation. The collider pipe is described only to absolute z4000 mm; machine protection, downstream pipe, shielding and beam heat remain unresolved. Collar service neck clearances are only 2 mm to HCAL and 3 mm to the cryostat; these are ideal geometric checks before engineering tolerances.

The native FCAL checks cover both ends, body/collar component solids and conservative neighbouring guards. This drawing combines pinned envelopes with the FCAL proposal; it does not establish complete LAr/FCAL construction, a magnetic field solution, optical response or calorimeter performance. Core and collar seams, transition depth and eta5 edge leakage require joint shower validation.

[FCAL design and results](../design/DES-039-common-forward-calorimeter.md) · [Named inputs](LAYOUT-002-FCAL.json) · [Vector drawing](figures/LAYOUT-002-FCAL-rz.svg) · [Independent original layout source](https://github.com/asalzburger/nodd/blob/72d37ee9a56182e4ba974791a848a738c19cf092/docs/layouts/LAYOUT-002.json) · [All layouts](README.md)

Reproduce with `python3 -B tools/forward_calorimeter/draw.py` in an environment with matplotlib. Full source revisions and hashes are retained in the named inputs.

The current tracker overlay is extracted from the maintained DES043 combined DD4hep export in [tracker-baseline-des043.json](tracker-baseline-des043.json). It updates the sensitive bounds while retaining the independently pinned calorimeter and magnet context. The physical short-strip module/services redesign remains an unqualified working prototype. See the [layout main page](README.md) for the exact regeneration recipe and historical controls.


[PR110 — short-strip integration, open for merge preparation](https://github.com/asalzburger/nodd/pull/110) retains fixed implementation source `d6c4d0d`, full native/payload/ACTS checks and the published TDR receipt. Human review/merge and engineering qualification are distinct.

## Historical original integration and gap-response studies

The original selector exported the maintained tracker with the source-era LAr geometry described in this historical section. The [current baseline selector](../../tools/calorimeter_baselines/README.md) exports the restored 2026-11-18 geometry described at the top of this page. [Integration and remaining review gates](../design/inputs/ECAL-baseline-integration-2026-11-04.md) distinguish runnable geometry, the shared HCAL/FCAL design stages and initial EDM4hep I/O.

The LAr DD4hep hierarchy uses one reusable barrel period and three turbine
period templates, with the existing physical leaves, material definitions and
readout IDs. The drawing and its pinned inputs retain the same physical bounds;
the hierarchy change requires no R–Z geometry update. The
[serial placement benchmark](../validation/lar-placement/README.md) and the
[maintained-export validation](../validation/lar-placement-default/README.md)
have separate scopes from the first matched 10k response comparison.

The [first matched 10k electron study](../validation/lar10k/README.md), proposed
in [PR140](https://github.com/asalzburger/nodd/pull/140), retains all events and
compares raw active deposits with original and staggered Si–W. The LAr
candidate has a narrower inclusive raw distribution in that sample, with a
remaining broad barrel/endcap transition. This is prototype characterization;
charge collection, noise, digitization, calibrated resolution and engineering
qualification remain open.

The separate [conditional gap response study](../validation/lar-gap10k/README.md)
tests a rigid 400 mm inward endcap translation against the maintained 800 mm
warm gap with the same 10,000 primaries, material and local readout. This is an
isolated ECAL sensitivity study. The 2026-11-17 decision selected that 400 mm target at the time; the 2026-11-18 restored selection supersedes it. This historical full-layout drawing retains the source-era 800 mm integration control. The tracker plus ECAL export retains its 1000 mm gap. The combined calorimeter baseline above uses 400 mm.
