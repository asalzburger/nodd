# Preserve the combined shower study in the HCAL Barrel merge

The user requested conflict resolution on [#171](https://github.com/asalzburger/nodd/pull/171)
and baseline selection and token reconciliation in [#172](https://github.com/asalzburger/nodd/pull/172).
The HCAL worktree was clean at 2b5f0b1e5f8247778511924d6ba487d93fd1ae9a.

The #169 and #170 merges went into branches whose parent PRs had already
closed. The #171 base advanced to b54479ca. Ordinary merges preserve the
#170 shower evidence, #169 merge 9c2ee193 and main at c451ce06 on the
path to main. Reconciled project tasks and PRs by ID and updated merge
metadata from GitHub. Retained both sets of usage, instructions, code
paths, evidence and PRs for VAL-HCAL-RESTORED. Regenerated the software
index. No detector source or measurement was changed during resolution.

The original five-collection [pilot](../../docs/validation/combined-showers/README.md)
remains attached to its source geometry. The [HCAL Barrel](../../docs/validation/stepped-hcal/README.md)
has separate validation. All 53 combined software, analysis, HCAL and
stepped-profile tests passed. No new native run or sign-off. The live
turn has no closed counters. Account for previously closed turns in #172.
