# DES-039 — standalone response experiment

DRAFT / PROTOTYPE, 2026-12-02. The user authorizes a comparable FCAL energy-response
study with50GeV electrons and negative pions. The [prospective protocol](../../validation/fcal50/protocol.md)
keeps the existing common-body geometry and source IDs intact, adds isolated
DD4hep/Geant4 transport/readback, and measures quartz-core energy deposition.
The experiment does not select an optical detector model or amend geometry.

FACT about the current proposal: DES-039 defines tungsten with long/short quartz
fibres intended for Cherenkov readout. Its existing native evidence is ROOT
geometry, not DD4hep transport. INFERENCE: complete raw quartz energy deposition
can characterize shower sampling and geometric losses but cannot establish
captured Cherenkov photons, photoelectrons, optical weighting or reconstructed
FCAL energy resolution. NODD DESIGN CHOICE: perform that deposition diagnostic
first, with independent fixed-point scale calibration and full angular controls.
All numerical sample and transport choices are explicit in the protocol.

The original body placement is historical LAYOUT-002 context. This FCAL-only
experiment establishes no combined fit with the restored LAr/HCAL envelopes,
external services, machine pipe, optical fanout, heat or background qualification.
Physical changes, optical response and production integration remain separate
reviewed work. Governing DES-039/ADR-010 lifecycle states are unchanged.
