# Vector figures for the coupled calorimeter study

## Selected conversation

User, verbatim — “Can you make sure the PRs also have the images as svg and not only png ?”

The coordinator checked the two open drafts. [PR #164](https://github.com/asalzburger/nodd/pull/164) already referenced both compact drawings in SVG. Added links to both in its description. [PR #165](https://github.com/asalzburger/nodd/pull/165) now has a matching SVG for each of eight PNGs, linked from the description and the [comparison sheet](../../docs/validation/coupled-calorimeters/README.md).

## Scope and changes

Started clean on the existing study branch at aae011bdd453a20fd8241d08324e9d1fec849bd3. This is a plotting and publication follow-up. The geometry, all reported values and the eight PNGs remain unchanged. Commit a9c87b47e7b4601cb2ed53020d3e64f60239a6f4 adds the vector exporter, figures, figure index, tests and updated tooling and tracking records. The result receipt changes only the plotting source hashes.

## Checks

Ran the two plotting commands from the [recipe](../../docs/validation/coupled-calorimeters/reproduce.md) with the retained local scans. The second pass reproduced all 16 files byte for byte. Rendered the ten SVGs with rsvg-convert and inspected them. Reconstructed the colour runs in each of the 70 map panels and compared masks and opaque colours to Matplotlib's original grids. All matched. No embedded image is needed for the heatmaps.

The first tracking check rejected a directory as evidence. Replaced it with all eight file paths. Project, software and figure tests then passed. Reviewed new Git objects and staged formatting. The GitHub connector could read the PRs but declined the description update with HTTP 403. Used the authenticated GitHub CLI and verified both descriptions and all ten SVG links against the published heads. The PR #165 discussion snapshot contained no comments or reviews.

## Accounting

The active export turn has no final token measurement. The five study observations retain their original owner and counts. The repository summary showed 683 observations with 3,959,915,508 input and 16,094,066 output tokens. 114 sessions had no usage observations. These totals describe the repository across sessions.

## Closed counters for PRs 164–167 · 17 December 2026

The [reconciliation](../usage/USAGE-2026-12-17-pr164-167-completion.json) supersedes earlier missing-counter statements. Verified 1 additional completed turn(s) for this session. The canonical session now contains **7,427,028 tokens**. Cached and reasoning subsets are already included.
