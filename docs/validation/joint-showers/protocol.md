# Protocol for the joint 50 GeV shower scan

**DRAFT / PROTOTYPE · 2026-12-21 · [Results](README.md) · [Reproduction](reproduce.md)**

## Fixed designs and controls

We use the same verified DD4hep worlds as the [joint pilot](../joint-transport/README.md)
and the [material study](../joint-material/README.md). No compact or
detector plugin changed. The 400 mm ECAL gap, later HCAL service bend,
compact HCAL Endcap and F1 forward calorimeter are common to all runs.

| World | Contents | Matched comparison |
| --- | --- | --- |
| A | ECAL, HCAL and F1 | Calorimeter control |
| B | A plus the beam pipe, DES043 sensors, supports and existing services | B − A isolates the modelled pipe and tracker |
| C | B plus 392 passive tracker signal pieces | C − B isolates the additional fixture at the same angle |

Use **50 GeV total energy** at the origin, one e⁻, γ or π⁻ per event. The
Geant4 transport uses FTFP_BERT at zero field, a 0.7 mm range cut, a
5 mm maximum charged step in sensitive calorimeter volumes and the
existing tracker limits. The [pilot region](../joint-transport/protocol.md)
groups 124 HCAL carrier roots with the world production cuts. Passive
material, including tracker cables, is the material actually present
in these prototypes. The unresolved external ECAL payload in the air
jackets, magnet and muon material are absent. The tracker service model
uses [equivalent volumes](../tracker-panels/README.md).

## Pointings

The [generator](../../../tools/joint_showers/campaign.py) sends 32 showers
per particle, pointing, sign and world. Each block of 114 events steps
through the table, positive then negative η, and within each sign e⁻, γ,
π⁻. Thirty-two repetitions give 3,648 primaries per world. DDSim run seed
21261222 and event seeding match each event ID across A, B and C. They
do not force identical random histories after an interaction changes.
Different pointings use distinct event seeds. A serial 114-event replay
of the first block in A is excluded from the means.

| Probe | Absolute η | Angles in degrees | Convention |
| --- | ---: | --- | --- |
| Bundle and utility slot | 2.245 | 346.25, 8.86 | Global φ |
| Panel centre | asinh(3650/850) | 31.359686254696065 | Global φ |
| HCAL Barrel | 0.94 | 11.25, 11.00, 11.50, 5.625 | Global φ |
| F1 collar | 3.40 | 90, 89.70, 90.30, 10 | Local φ |
| F1 collar and core | 4.00 | 90, 88.50, 91.50, 10 | Local φ |
| F1 core | 5.00 | 90, 88, 92, 10 | Local φ |

In the four-angle rows, the order is seam, lower flank, higher flank and
sector interior. These are discrete pointings. They do not measure
a continuous angular width or an acceptance-weighted loss. F1 rotates
by π around x on the negative end. Local φ therefore maps to global φ
at +z and 360° − φ at −z, as in the [earlier F1 control](../combined-showers/README.md).
The negative-end F1 seam here is at global 270°. At |η| = 5 the nominal
primary misses the collar sampling matrix. Secondaries need not miss it.

The angular controls distinguish a narrow straight-ray gap from shower
spread. The tracker utility target crosses the redistribution annulus.
It is not an empty reference. Bundle and utility rays also differ in B.
We compare C − B at each direction before taking the difference of
those two effects. The panel centre is a separate test at different η.

## Energy accounting

The [additional observer](../../../tools/joint_showers/Score.cpp) resolves
the DD4hep volume trees to Geant4 logical volumes once. Each pre-step
volume has one owner. Every energy deposit counts, including a deposition
on a zero-length step. At every world exit the observer takes the
post-step kinetic energy **before** checking for zero deposit. All
secondaries are included. The box extends to ±13 m in x and y and
±20 m in z. Exiting kinetic energy is measured beyond the calorimeters.
Interactions in the remaining air, neutrinos, nuclear energy changes
and particle rest masses prevent interpreting the sum as an incident
energy balance.

| Key | Observable in GeV |
| --- | --- |
| `lar`, `tile`, `silica`, `silicon` | Positive sensitive step deposits, respectively ECAL, HCAL, FCAL and tracker |
| `saved_lar` | Sum of saved LAr cell energies, for the step-to-hit check |
| `core_hit`, `collar_hit` | Saved silica energies split by F1 cell ID bit 10, 0 core and 1 collar |
| `ecal`, `hcal`, `fcal` | All material in each calorimeter, including its sensitive material |
| `calo` | Sum of those three all-material deposits |
| `pipe`, `tracker`, `signals`, `air_world` | Pipe with bore, tracking systems 1–7, additional system 17, and residual world |
| `all_deposit` | Sum of the seven disjoint material owners |
| `escape`, `neutrinos` | World-exit kinetic energy excluding neutrinos, and the separate neutrino term |

HCAL Barrel includes IDs 13 and 16. HCAL also includes the Endcap (14).
Sensitive deposits are subsets of all-material deposits. The silica hits
are deposited energy in fibres, without a light-production or photosensor
model. None of these signals includes calibration, thresholds, digitisation,
pileup, reconstruction or magnetic deflection.

## Statistics and files

- [Bins](bins.json) retain each world, sign, angle and particle. The metric
  tuple is mean, sample standard deviation and number of zero values.
  Zeros are included in all averages. The separate `escape_over_25`
  count describes events with more than half the incident energy leaving
  the world as non-neutrino kinetic energy. This is an exploratory flag.
- [Paired bins](paired.json) contain the mean and sample standard deviation
  of event-wise B − A and C − B. Pair by generated ID, never file order.
- [Contrasts](contrasts.json) report differences and their standard errors.
  For a sign with n events, the standard error is s/√n. Give the two signs
  equal weight. The error of their mean is half the quadrature sum of
  their errors. Apply the same rule to the two independent flanks. For
  distinct angles add errors in quadrature when subtracting. The fixture
  contrast uses event-wise differences within each pointing.
- Uncertainties describe finite sampling only. They exclude model and
  geometry uncertainties. Zero observed escapes do not bound the physical
  tail. A fixed stratum with zero successes in 32 has a two-sided 95%
  Wilson upper limit of about 10.7%. No significance threshold, global
  scan correction or engineering acceptance criterion is applied.
- [Run records](results.json) preserve the launch revision, source and
  binary hashes, compact identifiers, event seed list hashes, geometry
  counts, worker diagnostics, readback checks and available storage.
  Full event records and ROOT files remain local.
