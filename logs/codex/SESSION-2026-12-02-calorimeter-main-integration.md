# Deliver side-merged calorimeter studies to main

2026-12-02 follow-up to the user’s calorimeter merge-readiness request and “those are merged … resolve #153 … and we go on”. GitHub records show PR152 merged to main at062b6370, followed by PR154→codex/ecal-raw-angular-restored, PR155→codex/ecal50gev-central, PR156→codex/hcal-restored-pion50 and PR157→codex/hcal-barrel-sector-xy. Those targets were already merged; main0c89e72e includes only the PR152 part. Main’s canonical usage625turns versus final reviewed stack665turns independently corroborates the missing later study/accounting delivery.

Prepare one direct-to-main draft from the final user-merged source c69cfd9c9db3fba192b1b648c911e727c804c4a4, containing reviewed source216b3d6f6989fd6fe4a47ced1a9d3d16596914aa, then ordinary-merge current main0c89e72e9d3837bcc5b39116048d265bf21afdd6. This also retains the newly merged PR160 chart implementation. Reconcile observed PR merge metadata and add the actual integration-preparation task. No scientific values, source producers, native receipts, figures, detector defaults or engineering states are retuned.

Original separate SoftEng/PhysVal and full CI results are retained in SESSION-2026-12-02-calorimeter-pr-readiness. New validation checks source-tree equivalence, project/session/interaction/software inventories, exact unique accounting and complete Pages build. No native or full-event simulation is repeated. The draft gives the user one merge target directly into main. PR153 remains its separate historical accounting deliverable.

All43closedstudyturns remain uniquely owned as before; current preparation is unmeasured and excluded. No raw events/client rollouts or human sign-off are introduced.

## PR153 dependency

Ordinary-merge resolved PR153 source02513eac into this draft as well. Both PRs target main; merge153first, then this follow-up, without branch retargeting. This preserves the original audit and prevents another round of shared-ledger conflicts. The source153audit remains byte-identical to its Nov19snapshot; its four historical observations add46,612,051tokens once. Current integration counters remain unobserved.

## Draft publication and validation

Created draftPR161 directly againstmain at source5fa38a1a. Merge153first, then161; both targetmain. Add own project/interaction references after number assignment. Final combined validators pass:119tasks/56documents/24reviews,334pairedsessions,138priorledgers,669uniqueturns/3,867,056,716observedtokens,665dated/4originalauditundated. CompletePagespreview builds. Eleven reviewed scientific trees match216b3d6f; whitespacepasses. Newhistory554blobs,largest1,740,614BvectorPDF;noROOT/NPZ/NPY/XML.GZpayloadpaths. Existingpublications/plots and sourcequalifications preserved. HostedCI runs afterfinalmetadata push; draft status and scientificsign-off states are unchanged.
