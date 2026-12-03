# Calorimeter TDR chapter

## Requests and scope

The user requested a maximum20-page description of the implemented calorimeter system, excluding discarded alternatives and references to GitHub decision documents. The user then clarified that the deliverable is a chapter following the already-described tracker, not a new TDR. The resulting package uses the existing TDR house style, chapter3 extract wrapper, no cover/contents, current component descriptions and public technology references. No Overleaf publication was requested or performed.

## Inputs and boundaries

Merged main input: d2b7e382c993804b0654f6ec88e16449ae6455da. Existing TDR input:80a6c998cb9002d0d116bd8c4a414193e904bbd2. A dedicated task worktree preserves other work. The maintained exporter uses restored-sampling.json with1000mm front gap. The coordinator stated this scope to the user. Opt-in400mm geometry is not substituted for matched1m response. DeepHCAL andFCAL remain explicitly separate native assemblies; no combined detector or engineering acceptance is inferred.

## Specialist assignments and findings

Three prepared read-only assignments in the same-stem assignments directory pin the merged source before dispatch, grant no file writes or further delegation, and return evidence to the coordinator. Explicit generic-agent role instructions were supplied; no native-profile loading is claimed.

- CALOTDR-CaloTech-20261203 independently recomputed maintained ECAL compartment boundaries, logical counts and transforms, and checked HCAL/FCAL component inventories. The presampler uses LAr core rather thanPb; physical sensitive counts differ from logical readout. HCAL powered electronics channels differ from connected tiles.
- CALOTDR-SysArch-20261203 distinguished maintained1000mm-gap export from the400mm opt-in union, verified deepHCAL apothems separately from old shallow context, and identified FCAL standalone placement/namespace. Envelope differences do not certify engineering service clearances.
- CALOTDR-PhysVal-20261203 checked retained statistics/protocols and arithmetic. ECAL mixed10–80GeV widths and held-out gain diagnostic are conditional deposition results; HCAL2k+10k and FCAL species2k+10k scales are independent of evaluation. Raw deposition is not digitized optical/charge response. No simulations were run by reviewers.

The coordinator owns chapter prose, five deterministic vector figures, evidence manifest, preview wrapper, rendering and repository closeout. Independent PubDoc audit follows a concrete chapter revision.

## Work and checks

The chapter has no internal decision citations, development chronology or discarded technology comparisons. Provenance is external in evidence.json. Existing copied style remains byte-identical to the published tracker TDR. No detector parameters, accepted evidence or source geometry were modified.

Source pins and all five vector figure hashes pass the standard-library check. Chapter scope, public citations, figure presence and local cross-reference checks pass. Local Tectonic required network permission to fetch missingTeX resources. Cached-only initial render lacked size11.clo; pdfTeX-specific style primitives and microtype features required preview-wrapper-only XeTeX compatibility handling. The house style and deployable chapter stayed unchanged. HostedCI uses the normalpdfLaTeX build. Final render/review results will be recorded after inspection.

## Accounting

Exact per-turn client usage counters and stable turn identifiers are not exposed in this active session. Usage remains empty rather than estimated, including separate agent counters. No raw private client state was collected.

Independent publication audit CALOTDR-PubDoc-20261203 prepared before dispatch at chapter revision 383955af12393cc2b0d296185d9e2cf73a3bdc17; read-only; no file ownership or further delegation.

PubDoc reviewed383955af12393cc2b0d296185d9e2cf73a3bdc17. Geometry/count/material/readout/response tables and chapter constraints passed. A medium finding identified analytic FCAL reference interaction lengths being presented without distinction from native transport lengths; those optional averages were removed. A low fabrication implication was corrected to cassette geometry variants. No other material finding. Existing records/prose were not treated as engineering acceptance.

## Authorized Overleaf publication

The user subsequently requested: Once done, please push it to the upstream overleaf. This explicitly authorizes publication after completion and supersedes the earlier no-publication scope. Upstreammain fetched at80a6c998cb9002d0d116bd8c4a414193e904bbd2. The chapter is inserted after tracker; existing tracker sources/data stay unchanged. NormalpdfLaTeX hostedCI for the chapter passed at78130fe7 with14pages, resolved references and no overfull boxes. LocalTectonic14pages was visually inspected page by page; a schematic carrier face was then made proportional to its actual dimensions before final rendering. Source contract/inventory/project/session checks pass after correcting a tracking role mismatch. ConnectorPR creation returned403; authorizedCLI fallback created draftPR163. Initial token-siteCI failed because the newPRinteractionfile was absent; capture/sync supplies that file before finalCI.
