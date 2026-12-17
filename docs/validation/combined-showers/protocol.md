# Combined shower pilot protocol

**DRAFT / PROTOTYPE** · 2026-12-17 · DES-032, DES-033, DES-039, DES-046

The user requested transport on the unapproved [ADR-012](../../decisions/ADR-012-e600-f1-calorimeters.md)
prototype. Use the two [combined geometries](../combined-calo/README.md)
at `0180539e50833dfb1f644d6ad40aa5bd696e13ed` and the launcher at
`e662a7a0cdea0ed7a91c97166b7d8278b69a660d`. The E/600 HCAL endcaps
occupy 6340–8930 mm. The earlier [pilot plan](../coupled-calorimeters/protocol.md)
used 500 mm for E. F1 adds the upstream collar and dedicated cooling to
F0. All other represented components, world and primary records are common.

## Sample and controls

[Primary generation](../../../software/analysis/combined_calo/transport.py)
enumerates 12 repeats × 3 total energies × 2 signs × 12 pointings × 3 species.
Shoot e⁻, γ and π⁻ from the origin at 10, 50 and 80 GeV at zero field.
The angle table uses global φ. Sign reversal flips only longitudinal momentum.

| Probe | Absolute η | φ [degrees] |
| --- | ---: | ---: |
| Barrel bulk | 0.30 | 10 |
| HCAL transition and sector boundary | 0.94 | 10, 11.25 |
| ECAL shoulder | 1.65 | 10 |
| Endcap | 2.50 | 10 |
| Forward transition | 3.20, 3.40, 3.60 | 10 |
| Exact seam and neighbour | 3.40 | 90, 90.21 |
| Forward core and high η | 4.00, 5.00 | 10 |

Use FTFP_BERT, range cut 0.7 mm, active charged step cap 5 mm, eight
workers per case and event seeding with run seed 17261217. Check the first
72 events (the complete 50 GeV sign × angle × species grid once) with
one worker. Test a shorter 1 mm active step and a smaller 0.35 mm range
cut separately on that same prefix. Controls never enter the pilot counts.

## Observables

Keep each primary, including empty collections. Require five mapped
sensitive systems, valid IDs and closed native-to-saved hit counts and
energy. Record all positive sensitive step sums independently, including
any [midpoint assignment loss](../lar-gap10k/README.md). Keep LAr, tile
scintillator, core silica and collar silica signals separate. Tabulate
mean, spread, zero counts and layer profiles. Use total deposit in all
materials and kinetic energy at the air world boundary only as additional
diagnostics. Escaping rest energy and invisible nuclear energy prevent a
general incident-energy closure interpretation.

The principal comparison is F1 versus F0 at |η| = 3.4, with the exact
seam, its finite neighbour and 10° reported separately. Use 50 GeV for
the main comparison and retain the other energies. Match on generated
event ID. Compute F1 minus F0 per primary before summarizing. Treat the
two signs as fixed equally weighted strata. Report pointwise statistical
standard errors from within-sign sample variances. Event seeding does
not ensure identical cascades in different solids. No detector response
threshold, calibrated energy estimator, low-tail acceptance cut or
confirmation sample is defined here. There is no engineering or physics
sign-off from this pilot.

## Post-pilot end check

The 10° results prompted an exploratory F1-only check after the pilot.
Use a fresh run seed 17261218, 50 GeV electrons at the five absolute η
values 3.2, 3.4, 3.6, 4 and 5 and both global azimuths ±10° at each end.
Take 12 showers per combination with four workers and nominal settings.
Compare −z at −φ with +z at φ for the same local azimuth, keeping both
orientations. Report the end difference with the two sample variances
divided by their counts and added in quadrature at the standard-error
level. Keep these 240 showers separate from the pilot and its estimates.
