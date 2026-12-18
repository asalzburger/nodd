# Tracker signals through the 400 mm ECAL gap

**DRAFT / passive DD4hep prototype · 2026-12-18** ·
[Design input](../../design/inputs/DES-043-signal-panels.md) ·
[Results and hashes](results.json) · [Reproduce](reproduce.md)

**Fourteen signal bundles per end reach R5950 in this fixture.**
The 28 passive panels and their onward routes preserve the
[interface study](../layout-174/README.md) inventory. Added material
is concentrated in narrow directions. The largest sampled contribution
is **0.742 X₀** on the positive end. The inherited pixel trunk and neck
still fail their capacity screen. Keep the maintained tracker and
[ADR-014](../../decisions/ADR-014-hcal-barrel-bends.md) unchanged.

This view predates the compact HCAL Endcap and later ECAL bend. See the
[merged tracker and calorimeter views](../../layouts/LAYOUT-002-tracker-3t-lar.md).

[![Signed R–Z layout, upstream connections and end view of the fourteen panels](layout.png)](layout.svg)

[Layout SVG](layout.svg) · [PNG](layout.png)

## What the geometry contains

**NODD DESIGN CHOICE.** Continue signal material from three different
tracker handoffs. Distances are mm, u = |z|. All angles are global φ on
both ends. The [source and allocation ledger](results.json) records
integer counts per source sector and destination slot.

| Source per end | Handoff and new extension | Signal inventory |
| --- | --- | ---: |
| Pixels | Three 90° sectors at R620–680, u3300–3510 | 5328 / 5396 reference link equivalents (−z / +z) |
| Short strips | Twelve 22.5° sectors at R717.5–781, u3500–3510 | 792 optical groups |
| Long strips | Twelve 22.5° sectors at R1144.5–1168.5, u3500–3510 | 604 harness optical packages |

The new pieces start at the old exits. Existing trays, strip power,
cooling and embedded service payload are excluded. The pixel extensions
use only the outer part of the rear turn. The two strip extensions fit
between existing tray skins. A material-equivalent annulus at R620–1170
and u3510–3570 bridges the three patterns to fourteen leads. This part
requires tracker coordination inside u3600. The passive faces belong to
a separate services bay at u3600–3700.

We divide pixel demand evenly to within one link among three source
regions. The strip source distributions use their twelve existing sectors.
For each family, divide integer packages over fourteen outputs with at
most one package of imbalance. Test cyclic assignments in azimuth and
keep the shortest total length among these assignments. Within the annulus
charge each package the radial distance from its source midpoint to R850,
the shorter arc at R850 to its destination and 60 axial. The resulting mean
lengths are 729 for pixels, 345 for short strips and 592 for long strips.
The combined equivalent solids occupy about 3.6% of annulus volume.
A full annulus spreads this material in φ. It leaves crossovers, connector
access and local bending unresolved.

Each 240 tangential × 180 radial panel at R850 and u3650 has three
contiguous sheets of 1 Al, 2 polyimide and 0.035 Cu. A lead terminates at
each face. Beyond u3700, each bundle follows four straight tubes and
three circular bends. The two R150 turns cross the warm gap at u4300.
The R3039.5 side lane turns through R400 at u5825 to reach R5950 at
u6225. Each bundle has a 90 diameter envelope with 80 usable bore.
The 5 radial jacket allowance has no assigned jacket mass. The route ends
at the receiving radius. No receiver or active conversion is modelled.

## Signal and material accounting

**FACT about the implemented geometry.** Each sign has 27 source sectors,
one redistribution annulus, 28 leads, 42 sheets and 98 outward segments.
The four straights and three bends total **7324.557 mm per route**.
Use the [same per-package recipes and PDG source IDs](../layout-174/README.md#how-much-material)
as the original screen. Divide constituent volumes by each placement's
capacity and fill the remaining volume with air. The table excludes air.

| Added mass in kg | −z | +z |
| --- | ---: | ---: |
| Source extensions | 1.834 | 1.855 |
| Redistribution allowance | 13.662 | 13.735 |
| Leads to and from panel sheets | 3.473 | 3.486 |
| Passive panel sheets | 3.540 | 3.540 |
| Outward routes after u3700 | 200.382 | 201.111 |
| **Total per end** | **222.891** | **223.726** |

The last two component rows match the previous panel and cable estimates.
The new connections add 18.969 / 19.075 kg per end. A normal hit through
the sheets alone gives 2.0678% X₀ using ROOT material lengths, versus
2.0677% from the pure-material reference. This local check excludes the
cable and any overlap in projection with other service material.

## Directional material

[![Map of the largest added radiation lengths in each azimuth slice and azimuthal means of radiation and interaction lengths](material.png)](material.svg)

[Material SVG](material.svg) · [PNG](material.png)

**INFERENCE from native geometry navigation.** Trace straight rays from
the origin through the fixture only. Sum path divided by native radiation
and interaction length in every traversed piece, including internal air
and excluding world air. For each sign, use 200 |η| values from 0.805 to
2.795 in steps of 0.01 and 360 azimuths from 0.25° to 359.25° in steps
of 1°. Each map cell takes the largest of five azimuth samples. The curves
use all 360 samples including zeros.

| Added depth | −z | +z |
| --- | ---: | ---: |
| Largest sampled X / X₀ | 0.738 | 0.742 |
| Largest sampled X / λᵢ | 0.208 | 0.209 |
| Largest azimuthal mean X / X₀ | 0.160 | 0.161 |
| Largest azimuthal mean X / λᵢ | 0.045 | 0.045 |

Both sampled maxima occur near |η| = 2.245 and φ = 346.25°, close to
the last occupied slot. A trajectory can follow a lead nearly along
its axis. A normal sheet crossing or a circumferential average therefore
cannot represent the largest local material. Finite sampling and the
homogeneous redistribution model limit these results. No shower response
or continuous worst-case bound follows.

## Checks, failures and next decisions

* **Native fixture.** DD4hep loaded 392 passive placements. Both mothers
  returned zero ROOT overlap findings at 0.001 mm. All 1842 point checks
  passed, including both sides of interfaces and the open endpoints.
  Native capacities and densities agree with the independent geometric
  and mass calculations to relative differences below 10⁻⁸.
* **External envelope screen.** Against the [signed layout](../../layouts/LAYOUT-002-ADR014.json),
  onward paths retain a lower bound of 25.0 mm beyond the 45 jacket
  radius and 20 external allowance at the ECAL Endcap and HCAL Barrel.
  The four forward HCAL additions retain at least 39.4 mm. Expanding the
  polygons to circumscribed outer radii makes this conservative. A separate
  angular check of 2352 bundle and [ECAL line](../service-sector/results.json)
  pairs per end leaves at least 84.8 mm after both physical radii and
  one 20 clearance. The fixture omits the surrounding detectors. Hardware
  around the takeoffs, mounts and collectors needs an integrated check.
* **Load and controls.** The busiest positive panel uses 198 of 432 trial
  cells. Its bundle needs 1768 mm² including 25% spare against 2011 mm²
  usable at 40% fill. Doubling only pixel demand requires 2250 mm² and
  fails. Utility sectors 0 and 8 fail the angular screen. The inherited
  pixel trunk reaches 103% and the neck 140% of capacity. A viable upstream
  design still needs new pixel routing and a current signal inventory.
* **Before integration.** Resolve the concentrated material around |η| ≈ 2.25,
  cable bending and strain relief, terminations, the annular crossovers,
  access to the panel and the receiving boundary. Repeat material and shower
  studies with explicit supports and the combined geometry. No technical
  sign-off or production change is implied.
