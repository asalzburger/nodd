# Where the tracker and services add material

**DRAFT / PROTOTYPE · 2026-12-21 · [PR #181](https://github.com/asalzburger/nodd/pull/181)**

The beam pipe and tracker added **1.303 X₀** on average before the
first active ECAL layer. The extra signal routes added **0.014 X₀**
on the same 650,000 directions. Their contribution is concentrated near the
patch panels. One targeted bundle crossing adds **0.742 X₀**, compared with
**0.021 X₀** through the utility slot at the same positive η.

The smallest total calorimeter depths occur along the forward seams.
All three geometries have the same **824 of 1,000,000** grid directions
below one interaction length of total calorimeter material. The HCAL Barrel
also has a narrow seam that the regular grid misses. Both need shower tests.

[Protocol](protocol.md) · [Reproduce](reproduce.md) · [Run receipts](results.json) · [Map bins](maps.json) · [Targeted rays](targets.json)

## What changes between the three configurations

We fired identical neutral geantinos from the interaction point through
the [corrected pilot geometry](../joint-transport/README.md). Each configuration
uses one million directions uniform in signed η and global φ, plus 452
dedicated probes. The tables below exclude the probes unless indicated.
These are angular averages at zero field. They carry no collision weighting.

| Configuration | Mean before LAr (X₀) | Median before LAr (X₀) | Mean before LAr (λᵢ) |
| --- | ---: | ---: | ---: |
| A · Calorimeters | 3.465 | 0.639 | 0.240 |
| B · A + pipe and tracker | 4.768 | 1.928 | 0.552 |
| C · B + signal fixture | 4.781 | 1.946 | 0.556 |

All three geometries give the same first active ECAL system on every grid
ray. Of the million rays, 306,000 first enter the barrel and 344,000 first
enter the endcap. The other 350,000 have no upstream measurement. Near
|η| = 3 the F1 collar precedes the ECAL, raising the mean even in A.
The differences between matched directions isolate what the added components
contribute.

[![Integrated material, nuclear depth, first ECAL entry and peak signal material](atlas.png)](atlas.svg)

| Range in absolute η | A mean before LAr (X₀) | B mean (X₀) | C mean (X₀) | Median calorimeter λᵢ | No active calorimeter crossing | Below 1 λᵢ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0–1.25 | 0.299 | 0.753 | 0.753 | 19.318 | 0 | 0 |
| 1.25–1.6 | 0.740 | 2.028 | 2.030 | 15.171 | 0 | 0 |
| 1.6–2.9 | 0.736 | 2.637 | 2.671 | 14.246 | 0 | 0 |
| 2.9–3.25 | 27.630 | 29.760 | 29.760 | 14.788 | 0 | 0 |
| 3.25–3.6 | — | — | — | 13.293 | 4 | 0 |
| 3.6–4 | — | — | — | 15.439 | 3,160 | 24 |
| 4–5 | — | — | — | 11.973 | 29,072 | 800 |

The final three columns use calorimeter material and sensitive paths in C.
A missing active crossing is a different observable from low total depth.
A straight path through the [forward absorber](../combined-calo/README.md)
can miss every silica fibre. The crossing count is not a detection efficiency.

## Where the signal material matters

Of the million regular directions, 141,156 crossed the [additional signal material](../tracker-panels/README.md)
somewhere along the ray. Of those, 3,612 exceeded 0.5 X₀.
Before the first sensitive ECAL step, 132,996 rays crossed the signal
material. They averaged 0.067 X₀ from that material alone. A further 8,160
encountered it only after ECAL entry.
The largest sampled full-path contribution was 0.742 X₀ at
η = +2.245, φ = 346.50°. The peak before LAr was also 0.742 X₀. The two maps use the same global azimuth.
Maxima preserve local concentrations that disappear in azimuthal averages.

[![Signal material maxima at both ends](services.png)](services.svg)

| Target | Absolute η | φ | Signal X₀ before LAr at +z | At −z |
| --- | ---: | ---: | ---: | ---: |
| Panel | 2.164 | 31.36° | 0.476 | 0.474 |
| Bundle | 2.245 | 346.25° | 0.742 | 0.738 |
| Utility slot | 2.245 | 8.86° | 0.021 | 0.021 |

The utility slot still crosses the material-equivalent redistribution
annulus. The fixture spreads part of its inventory over φ. It omits
local connections, unassigned jacket mass and the external ECAL payload
currently represented by air. These results quantify the implemented
model. They cannot certify the final cable or cooling budget.

## Integrated depth and localized gaps

| C, mean over the entire regular grid | X₀ | λᵢ |
| --- | ---: | ---: |
| Pipe and tracker | 1.025 | 0.267 |
| Signal panels and routes | 0.011 | 0.003 |
| ECAL | 24.763 | 1.707 |
| HCAL | 97.186 | 10.241 |
| FCAL including core | 94.476 | 3.282 |
| Full detector | 217.460 | 15.500 |

These means include zeros outside each subsystem's angular reach.
Both barrel identifiers contribute to HCAL Barrel. World material is excluded.
Use the profiles for depth at a given η and the fine scan for narrow seams.

[![Subsystem depths and first ECAL means versus signed pseudorapidity](profiles.png)](profiles.svg)

- **HCAL Barrel** at |η| = 0.94 and φ = 11.25° gives 0.00583 λᵢ on the seam
  and at ±0.01°. At ±0.02° it already gives 10.33 λᵢ. At +0.08° it gives
  about 18.4 λᵢ at both ends. These values describe HCAL alone.
- **F1 collar** at |η| = 3.4 gives 0.113 X₀ through φ = 90° ± 0.20°.
  The first samples at ±0.21° give 28.71 X₀. HCAL still provides about
  11.2 λᵢ at the centre of that scan.
- **Far forward**, all 824 thin calorimeter directions sit at |η| ≥ 3.975
  and φ = 89.82°, 90.18°, 269.82° or 270.18°. The minimum is
  0.051 λᵢ. This is consistent with the
  [aligned clamshell seams](../e600-forward/README.md). The sampled fraction
  depends on the grid spacing and phase.

[![HCAL and F1 angular scans at 0.01 degree spacing](seams.png)](seams.svg)

## Navigation and reproducibility

[![Fraction of rays in each bin with positive sensitive path length](crossings.png)](crossings.svg)

| Main run including probes | Mapped placements | Distinct addresses crossed | Steps | Zero-length steps | Minimum free GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 498,352 | 446,681 | 877,507,447 | 5 | 177.4 |
| B | 545,034 | 493,363 | 1,079,490,506 | 1,504 | 177.3 |
| C | 545,034 | 493,363 | 1,079,964,418 | 1,504 | 176.4 |

Each of the 3,001,356 main rays exited the world once. Both independent
serial replays matched all 452 target records in their respective main
runs, including every stored material sum and navigation field. Zero-length
steps contributed no material. In B and C, each of the 1,296 affected
regular rays had at most two zero steps. No run triggered the consecutive-zero guard
or reported a ROOT vertex correction or Geant4 navigation exception.
Every sensitive step with positive length resolved to a mapped address.
The count refers to physical placements, including HCAL carriers.

The largest path error was 2.73e-10 mm.
The largest Be wall path discrepancy was 1.82e-09 mm.
For both B − A and C − B, no direction differed from the independently
summed added material by more than 10⁻⁶ in either X₀ or λᵢ. This holds
over whole paths and for common ECAL entries. No calorimeter crossing
mask or below-one classification changed.

The launcher sampled storage every five seconds against a 20 GiB reserve.
The minimum across all five runs was 176.4 GiB.
After a requested reboot between B and C, all four saved runs passed
hash checks. The same executable, software versions and grid were reused.
The local campaign directory occupied 2.8 GiB after transport.
Raw transport logs and per-ray records remain local.

**Next test.** Compare matched showers through the signal bundle and utility
slot, on and off the HCAL seam, and across the collar and forward core seams.
Include directions on both ends. A geantino measures path length alone.
Shower leakage, response, resolution and design acceptance remain open.
