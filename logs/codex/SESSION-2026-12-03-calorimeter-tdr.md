# Calorimeter chapter and task accounting

## User requests

The user requested a maximum 20-page description of the implemented calorimeter system, excluding discarded alternatives and references to GitHub decision documents. They clarified that this is a chapter after the existing tracker, rather than a new TDR. They then explicitly authorized pushing the completed chapter to upstream Overleaf and requested a PR capturing the task and token usage.

## Sources and scope

The implementation input is merged main `d2b7e382c993804b0654f6ec88e16449ae6455da`. The existing TDR input was `80a6c998cb9002d0d116bd8c4a414193e904bbd2`. A dedicated worktree preserved other work.

The maintained exporter selects `restored-sampling.json` with a 1000 mm front gap. This scope was stated to the user and matched to its retained response evidence. The opt-in 400 mm configuration was not substituted for that response sample. The deep HCAL and FCAL are described as their actual standalone native assemblies. Their envelope drawings and deposition results do not imply common detector construction or engineering acceptance.

The chapter has no cover, contents, development chronology, discarded technology comparisons or GitHub decision bibliography. Public technology references remain in the chapter; source hashes and implementation identity are external in `evidence.json`. No detector parameters or scientific reference results were changed, and no new simulation was run.

## Specialist assignments

Prepared assignments in the same-stem `assignments` directory record the full input revision, mandate, read-only scope, deliverable and completion condition before dispatch. Explicit instructions were supplied to generic agents; native profile loading was not claimed. No child received file ownership or permission for further delegation.

- **CaloTech** checked ECAL compartments, transforms, materials and counts, together with HCAL and FCAL inventories. The barrel presampler uses an LAr core; physical sensitive elements, logical cells and installed electronics capacity are distinct quantities.
- **SysArch** checked maintained ECAL bounds, deep HCAL apothems, service interfaces and the separate FCAL position and identifier namespace. Old shallow HCAL context was not used for the deep model.
- **PhysVal** checked protocols, saved statistics, observable definitions and calibration/evaluation populations. Deposited-energy widths and gain diagnostics are distinguished from digitized or reconstructed detector performance.
- **PubDoc** reviewed concrete chapter revision `383955af12393cc2b0d296185d9e2cf73a3bdc17`, independently of its author. The review found an unqualified analytic FCAL interaction-length average and a minor fabrication implication. The optional material averages were removed and the wording changed to cassette geometry variants. No other material claim error was found.

The coordinator authored the chapter, generated five vector figures, reconciled findings and handled integration and publication.

## Rendering and validation

The chapter-only normal pdfLaTeX build passed in CI run `47087999368`: **14 pages including references**, resolved references and no overfull boxes. The final PDF was downloaded and every page visually inspected. Source/figure hash checks and the chapter contract check pass. The proportional HCAL carrier diagram uses its actual face dimensions.

Local Tectonic rendered the complete existing TDR with the new chapter: **46 pages**, with the calorimeter opener on PDF page 33, no unresolved references and no overfull boxes. Its temporary XeTeX wrapper disables pdfTeX-only preview features; the upstream house style is unchanged. Existing tracker chapters and style were verified byte-identical to the input. Online Overleaf UI recompilation was not observed.

Initial cached rendering lacked TeX resources. Network permission enabled their download. Local preview compatibility required wrapper-only handling of pdfTeX primitives and microtype features; a deprecated math font command was corrected in the chapter. One figure regeneration invocation used the wrong working-directory path and was rerun correctly. A tracking-role mismatch was corrected before final project validation.

The GitHub connector rejected PR creation with HTTP 403; the authorized CLI fallback created draft PR163. Initial token-site CI failed because the new interaction record was absent. Capture and synchronization supplied that record; the subsequent token-site run passed. The hosted chapter build and unrooted check passed; the source-head project build also passed. Final project, software, session, interaction and token validators, plus token-site generation, pass locally.

## Overleaf publication

The user's explicit publication request superseded the earlier local-review-only scope. Ordinary fast-forward pushes published the chapter after the tracker and updated the TDR introduction to include calorimetry. Independent `git ls-remote` verified upstream main at:

`069276c13b26567b4c42a4617591dd72fa63cc0d`

`overleaf-publication.json` records the exact source, hashes, compilation scopes and remote receipt. The parent gitlink is updated. The chapter sources, five vector figures, publication receipt, paired session, tracking and interaction records are retained in draft PR163. No human design or engineering acceptance was recorded.

## Exact partial token accounting

The app listing identified this task as **Write 20-Page Calorimeter TDR**, thread `01a23a57-f5cd-7fc1-bbc6-b9308d0bb9e9`. Usage-only recovery selected that parent and its three verified spawn-edge children. It did not query conversation items or retain raw private rollouts.

Five closed turns are imported into the paired JSON: the initial interrupted coordinator turn, CaloTech geometry, SysArch interfaces, PhysVal response and PubDoc review. Separate per-thread request observations were reconciled against cumulative increases and persisted turn ordinals; no parent aggregate was added to child totals.

| Counter | Observed closed-turn sum |
| --- | ---: |
| Input | 11,267,542 |
| Cached input, subset of input | 10,703,488 |
| Output | 28,474 |
| Reasoning output, subset of output | 4,786 |
| Total | 11,296,016 |

These cover five closed turns and 88 usage requests. The active coordinator continuation and later closeout calls are provisional and excluded until their turn boundary closes. This is a partial observed total, not the final task total. Execution model labels are unavailable. Counts include repeated and cached context; no cost estimate or guessed counters are supplied.

The source inventory and attribution are `logs/usage/USAGE-2026-12-03-calorimeter-chapter.json` and its same-stem Markdown file. Initial statements that counters were unavailable describe the collection state before this recovery; exact closed-turn observations now supersede them. Canonical usage ownership remains unique and synchronized with `interactions/pr-0163.json`.

Closeout corrections: the session validator required a UTC timestamp ending in Z, and token-site generation required output under `_site/`. Both command inputs were corrected before the final validation and publication of this accounting update.
