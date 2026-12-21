# Joint transport smoke protocol

**DRAFT / PROTOTYPE · 21 December 2026** · DES-032, DES-033, DES-043 and DES-046 · Issue [#174](https://github.com/asalzburger/nodd/issues/174)

This is the first integration test ahead of the joint physics campaign.
The three isolated worlds share the [later HCAL entry](../hcal-entry/README.md)
and the [compact staggered HCAL Endcap](../compact-hcal/README.md). The
[ADR-014 selector](../../decisions/ADR-014-hcal-barrel-bends.md) stays unchanged.

| Case | Physical content | Purpose |
| --- | --- | --- |
| A | Restored LAr, HCAL Barrel systems 13 and 16, HCAL Endcap and F1 | Check the six calorimeter readouts on the present prototype |
| B | A plus the DES043 active tracker, its existing support and service material and DES024 beam pipe | Check the tracker and calorimeters in the same sensitive world |
| C | B plus all 392 passive [tracker signal pieces](../tracker-panels/README.md) | Exercise the patch panels and onward routes |

The tracker builder preserves the separate beam pipe wall and vacuum
bore. Both pixel ends have identical encoding. In B and C only, positive
system 3 uses `PixelEndcap3Hits` to keep it distinct in EDM4hep. System 2
retains `PixelEndcapHits`. Material aliases preserve the tracker recipes
for aluminium, epoxy and the dependent CFRP and foam. The separate Air
witnesses for external ECAL services in #178 are omitted. They carry no
service payload. The cold launch, upstream capacity fixes, unmodelled
supports, solenoid, muons and toroids remain outside this test.

## Sample and checks

The [launcher](../../../tools/joint_transport/pilot.py) fixes the order.
Shoot μ⁻, e⁻, γ and π⁻ at 50 GeV **total** energy from the origin at
both signs of z, holding global φ fixed. The 16 directions below give
128 primaries per geometry. Seed 21261221 uses per-event seeding. Identical
inputs allow replay. Material changes can change subsequent shower histories.

| Target | Absolute η | Global φ in degrees |
| --- | --- | --- |
| Bulk, added rows, exact sector edge, longer Barrel | 0.30, 0.98, 0.94, 1.06 | 10, 10, 11.25, 10 respectively |
| Exit and ECAL shoulder | 1.35, 1.65 | 10 |
| Panel centre | asinh(3650 / 850) | 31.359686254696065 |
| Concentrated bundle and tracker utility slot | 2.245 | 346.25 and 8.86 |
| Endcap and inner forward transition | 2.50, 3.20 | 10 |
| F1 collar, mirrored direction and seam | 3.40 | 10, −10 and 90 |
| Forward transition and core | 3.60, 4.00 | 10 |

Match the [previous pilot](../combined-showers/protocol.md) at zero field,
FTFP_BERT, 0.7 mm range cut and a 5 mm maximum charged step in sensitive
calorimeter volumes. Preserve native tracker limits. Four workers run each
main sample. One worker repeats C's first 16 events with and without the extra region. The calorimeter
control repeats A with one production region. The joint launcher groups
the repeated HCAL carrier templates into one extra [Geant4 region](https://geant4.web.cern.ch/documentation/dev/bfad_html/ForApplicationDevelopers/Detector/Geometry/geomLogical.html)
that reuses the world production-cuts object. See SRC-GEANT4-DOCS in
the [source manifest](../../../reference/manifest.yaml). After assignment,
the region limits repeated traversal of the carrier contents for
unrelated materials. Four-worker initialization can build the first
production-cut table before this hook. Geometry and cuts are identical. Check sorted saved-hit fingerprints across the replay controls.

- Check each world's distinct ROOT mothers and rigid transforms at
  0.001 mm overlap tolerance, seed 43. A short commissioning prefix may run
  while screening. Require a matching successful screen for main samples.
- Require clockwise HCAL Barrel faces at the DD4hep solid constructor.
  Apply the same corner order to the two planes. Reject a ROOT
  `TGeoArb8::ComputeTwist` diagnostic, including on a successful exit.
  Compare the [native templates and saved events](winding.json)
  with the earlier automatic correction using unchanged XML.
- Require unique placement addresses, sensitive DD4hep contexts and
  Geant4 map counts by system. The tracker uses five low system bits,
  the calorimeters eight. Test field samples and charged step limiters.
- Require native and saved event IDs to cover the input list exactly.
  Verify the primary species, origin and momentum. Keep empty collections.
  Check native tracker sensor membership and allow repeated tracker cells.
  Check calorimeter membership against LAr segmentation, HCAL carrier and
  tile tables including the extended layer indices, and the F1 fibre list.
- Compare hit multiplicities and sorted 64-bit addresses exactly. Check
  finite positions and nonnegative energies. Require per-hit and summed
  native-to-saved agreement within 10⁻⁷ GeV plus 2 × 10⁻⁶ of saved energy.
  Count discrepancies above 10⁻⁸ GeV between accumulated positive steps
  and native deposits separately. Inspect any discrepancy before using
  those samples for performance studies.
- Occupancy is the number of events with one or more saved hits in each
  collection out of eight fixed primaries at a pointing. Secondaries count.
  No thresholds beyond the positive-deposit filter, optical response,
  digitisation, calibration or track reconstruction are applied. This
  grid cannot measure resolution, efficiency, leakage or design acceptance.
