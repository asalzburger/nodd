# E/600 forward integration

## Request and scope

User, verbatim — “Ok, let go with E and move to the next PR”

The preceding recommendation paired E with a 600 mm exit. The user chose E and requested the next PR in the agreed sequence. The coordinator interpreted this as the forward integration study. [Draft PR #167](https://github.com/asalzburger/nodd/pull/167) is based on the clean #166 head a145c72383c5091dc8860cdd1d386523de29aaf6 while #166 is open. The original workspace is untouched. The authenticated CLI published the branch and draft with enhancement, campaign:calorimeters and scope:baseline-design.

## Results and review

The [study](../../docs/validation/e600-forward/README.md) compares the three forward collar designs and the no-collar control. The coordinator built the native E/600 geometry components, connected the curved coolant paths, traced six independent signed scans, checked the pocket replacement, generated four SVG/PNG pairs and inspected all four rendered SVGs. The full upstream collar F1 removes the regular-grid EM gap without rebuilding the ECAL. The aligned seam, mounting, machine clearance and physics validation remain open.

SysArch checked the beam pipe, supports, handoffs and clearance assumptions. The coordinator identified a potential crossing of the two lines at the downstream turn. The finished fixture and corrected interface ledger turn the outer line first. CaloTech rebuilt the narrow collar, checked the optical allocations and found a valid partial bend. PhysVal independently reduced the six raw scans at 9642530a06e3c9a9b8761fb4efcbdb727ca682e5, confirmed the core entered once and reproduced all four options’ medians and missing-coverage intervals. Subsequent changes included the service ledger correction, the direct silica diagnostic, figures and records. Role assignments follow below. Execution model and native role profile loading remain unverified.

## Execution evidence

The changed ACTS setup and Spack fingerprints prompted a fresh check. The sandbox limited shell detection and the setup reported an unavailable Geant4 dataset path. ROOT and DD4hep imports and native plugin builds passed. No shower transport was required. The original 400 mm exporter rejected changing only its HCAL reference to a 600 mm window. Used its unchanged physical ECAL solids and a separately rebuilt HCAL at 6340–8930. Early scans failed on incomplete XML and ROOT symbol initialisation. After export completed, compiling the trace after geometry loading resolved those failures. The [recipe](../../docs/validation/e600-forward/reproduce.md) records the working sequence. All 17 forward tests passed, including six new tests. ROOT reported no overlaps in the four forward fixtures and 128 coolant probes passed. The PR evidence snapshot precedes its accounting commit.

## Token accounting

The [inventory](../usage/USAGE-2026-12-17-e600-forward-integration.json) contains the selected three closed turns. The recovery tool read token metadata only. The app verified the exact turn IDs, role and completion. The canonical session import dry run and import added three records. Input 10,103,688 plus output 26,375 gives **10,130,063 observed tokens**. Cached input 9,840,259 and reasoning output 8,235 are subsets. The coordinator turn remains open and excluded until its final counter is available. Earlier PR work is excluded.

| Assignment | Tokens |
| --- | ---: |
| E600-INTERFACES | 5,821,738 |
| E600-COLLAR | 2,075,268 |
| E600-REVIEW | 2,233,057 |

### E600-INTERFACES assignment

```json
{
  "id": "E600-INTERFACES",
  "role": "SysArch",
  "input_revision": "a145c72383c5091dc8860cdd1d386523de29aaf6",
  "inputs": [
    "docs/design/DES-039-common-forward-calorimeter.md",
    "docs/decisions/ADR-010-common-forward-calorimeter.md",
    "docs/validation/coupled-calorimeters/interfaces.md",
    "docs/validation/service-sector/results.json",
    "tools/forward_calorimeter/inputs.json",
    "tools/forward_calorimeter/model.py"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/forward_calorimeter/e600_services.py",
    "docs/validation/e600-forward/interfaces.md"
  ],
  "task": "Write proposed choices in note before code. Quantify both-end E600 forward machine pipe/shielding, support/mount envelopes, tracker/solenoid, service sweeps and clearances for F0 no collar, F1 existing full collar u3950–4390 +50 collector, F2 narrow R281 collar u4350–4790 +50 collector with R275 cooling takeoff, F3 ECAL pocket R470 u4500–4910 with historic R450 collar u4400–4840 +50 collector. Common core unchanged u4850–6650 R290. Endcap HCAL 6340–8930, new rear handoff 8980–9130 out to R5950. Check physical R444 full collar takeoff vs 435 discrepancy, R294 neck, distinct services, support loads or exclusions. Use pure stdlib and no model-name conflicts, no native runtime needed. Explicitly identify failures and unknowns. Timebox work to ~5 minutes. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Provide e600_services.build() returning compact serializable dict and note.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### E600-COLLAR assignment

```json
{
  "id": "E600-COLLAR",
  "role": "CaloTech",
  "input_revision": "a145c72383c5091dc8860cdd1d386523de29aaf6",
  "inputs": [
    "docs/design/DES-039-common-forward-calorimeter.md",
    "docs/decisions/ADR-010-common-forward-calorimeter.md",
    "docs/validation/coupled-calorimeters/interfaces.md",
    "docs/validation/service-sector/results.json",
    "tools/forward_calorimeter/inputs.json",
    "tools/forward_calorimeter/model.py"
  ],
  "mode": "write",
  "writable_paths": [
    "tools/forward_calorimeter/e600_collar.py",
    "docs/validation/e600-forward/collar.md"
  ],
  "task": "Write design note before code for F1 translated full collar 3950–4390, F2 new narrow collar u4350–4790 (collector ends4840 before fixed core), F3 historical collar at 4400–4840 and new ECAL pocket R470 through u4910. Implement narrowed R281, sample R55–261, R275 coolant, 100 sampling after 10 front, existing 5mm pitch. Rebuild fibre, readout, routing, thermal and mass ledgers for narrow vs original with credible revised cartridge rows/bands. Check full/narrow component limits. No native required. Local model imported normally from tools/forward_calorimeter. Timebox work to ~4 minutes. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Provide e600_collar.narrow() returning model.build(config) model object for ray_sample, and e600_collar.summary() compact JSON dict for full and narrow ledgers, plus note.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

### E600-REVIEW assignment

```json
{
  "id": "E600-REVIEW",
  "role": "PhysVal",
  "input_revision": "9642530a06e3c9a9b8761fb4efcbdb727ca682e5",
  "inputs": [
    "docs/design/DES-039-common-forward-calorimeter.md",
    "docs/decisions/ADR-010-common-forward-calorimeter.md",
    "docs/validation/coupled-calorimeters/interfaces.md",
    "docs/validation/service-sector/results.json",
    "tools/forward_calorimeter/inputs.json",
    "tools/forward_calorimeter/model.py",
    "docs/design/inputs/DES-039-e600-forward.md",
    "tools/forward_calorimeter/e600_native.py",
    "tools/forward_calorimeter/e600_scan.py",
    "tools/forward_calorimeter/e600_reduce.py",
    "docs/validation/e600-forward/results.json"
  ],
  "mode": "read-only",
  "writable_paths": [],
  "task": "Independently check the signed E600 material comparisons, closure and recommendation limits. Review scan arithmetic for core counted once, eta gaps and seam handling. Native collector is outer R294 first at u8993 then inner at u9053. Superseded ordering in interface ledger is already being updated separately. No native rebuild, use ignored build/e600/*.dat for independent review if useful. No delegation, publication, commits or edits outside assigned files. Use repository-local skills.",
  "deliverable": "Return concise findings and checks within ~3 minutes.",
  "completion": "Report exact input revision, actual checks, key numerical conclusions and limitations to coordinator. No design sign-off."
}
```

## Closed counters for PRs 164–167 · 17 December 2026

The [reconciliation](../usage/USAGE-2026-12-17-pr164-167-completion.json) supersedes earlier missing-counter statements. Verified 1 additional completed turn(s) for this session. The canonical session now contains **25,679,990 tokens**. Cached and reasoning subsets are already included.
