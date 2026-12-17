# Publication and accounting for the paired calorimeter study

## Selected conversation

User, verbatim — “Please make this study a PR, include token counting and labelling.”

The coordinator opened [draft PR #165](https://github.com/asalzburger/nodd/pull/165) against the open planning branch for #164. Applied the existing enhancement, campaign:calorimeters and scope:baseline-design labels, consistent with previous HCAL design studies. This describes a prototype option and conveys no human design acceptance.

## Scope and publication

Started clean at 1a41238f4f0ba7f2d7eb96be13a8e4c2c0077b01. The previous submission had been blocked pending explicit authorization. After the user's follow-up, the GitHub connector returned 403 for PR creation and labelling. The authenticated GitHub CLI performed the requested writes and verified the draft, base and labels. The first token-site run lacked the newly numbered ledger. This update adds the ledger and study accounting. The captured PR had no discussion or reviews. The paired record lists changed files.

## Attribution and checks

Ran the project recovery tool against the coordinator and three verified specialist threads only. The [filtered inventory](../usage/USAGE-2026-12-16-pr165-coupled-study.json) keeps the exact closed study turns. Matched app turn IDs, parent metadata, visible assignments, specialist results and the reviewed source revision. Reused specialist threads also contain earlier work which is excluded. The app's read_thread results were filtered through tools/interactions/visible.py and reviewed. Only visible messages, redacted local links, operation metadata and verified relationships were retained.

The import preview and actual import each reported five new observations in the [canonical study account](../design/SESSION-2026-12-16-coupled-calorimeter-maps.md). Its PR165 link labels the dashboard contribution. This journal owns no copy. A repository summary after import showed 683 observations, 3,959,915,508 input and 16,094,066 output tokens, with 113 sessions lacking usage. Those are repository-wide figures. The publication turn is still active and excluded.

Use the standard session, project records, interaction ledger, software inventory and token dashboard validators, the committed coupled-map regression tests and the token site build. The PR snapshot records its observed head before the accounting commit. Git history identifies the enclosing revision.

## Closed counters for PRs 164–167 · 17 December 2026

The [reconciliation](../usage/USAGE-2026-12-17-pr164-167-completion.json) supersedes earlier missing-counter statements. Verified 1 additional completed turn(s) for this session. The canonical session now contains **6,177,998 tokens**. Cached and reasoning subsets are already included.
