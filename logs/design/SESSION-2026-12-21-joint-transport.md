# SESSION-2026-12-21-joint-transport — Joint DD4hep tracker and calorimeter transport pilot

## Scope and evidence

[PR #180](https://github.com/asalzburger/nodd/pull/180) uses a clean worktree at
`a5244df885ce59811be33c832567c2b0a3d69f49` after #178. The separate
#179 layout PR was open at collection. This isolated implementation
follows [the protocol](../../docs/validation/joint-transport/protocol.md).
The main agent owns the observer, transport, analysis and integration.

## Selected conversation

User (verbatim) — “Ok, we need a joint Geant4 campaing, what do you suggest here ?”

Assistant (summary) — Start with the sensitive tracker and calorimeters
in one world, a small particle sample and complete hit readback. Compare a
calorimeter control, the active tracker and the passive signal additions.

User (verbatim) — “Let's start with PR1, please also monitor the available storage usage”

Assistant (summary) — Build the isolated prototype and monitor free
space through the runs. Record the matched controls and event displays.

## Decisions and outcomes

Use three matched samples, a smaller independent worker replay and
production-region controls. The initial volume reading was 189 GiB free.
Log free bytes and local output every five seconds during DDSim and stop
the child below a 20 GiB reserve. Monitor the wider build separately.
See the [recipe](../../docs/validation/joint-transport/reproduce.md).

## Commands and validation

The node setup and lock fingerprints had changed. Reverified the active
Spack installation, runtime imports and 12 datasets. The first read of C
raced regeneration of material aliases and hit a truncated XML file.
Discarded it, added atomic XML replacement and restarted against complete
hash-checked inputs. The first observer compilation needed a scoped JSON
alias. An extra shell between the environment runner and launcher lost
plugin discovery. Calling the environment runner directly loaded the XML
plugin. The offline test discovery collision was fixed by importing the
legacy overlap module only inside native validation.

The A control passed all 128 events and the two C commissioning prefixes
matched 16 saved event fingerprints. The first C prefix spent much of
startup in production-cut table construction. Reusing the world cuts on
one region of repeated carrier roots preserved the A and C control hits.
The three native screens found no overlaps at 0.001 mm. All 384 main
events passed readback with 339,895 saved hits in total. A, B and C
contributed 104,622, 116,683 and 118,590 respectively. All 13 readouts
were populated in both joint samples. All 160 control fingerprints
matched the corresponding main events. The initial failed A launch and
an extra A commissioning run are excluded from the comparison. The
[report](../../docs/validation/joint-transport/README.md) gives the
checks and both pairs of SVG and PNG figures.

Every accepted log contains 153 ROOT vertex reordering errors, including
the A control. No Geant4 navigator diagnostics were observed. The
one-worker results do not predict four-worker setup. A sample of the
four-worker C run showed production-cut table setup before the map hook.
The first C observer stream opened after about 596 s of 618 s total.

The separate monitor recorded free space and campaign size approximately
every 30 s, including the concurrent native screens. Free space reached
a low of 170.5 GiB as system swap grew. The lowest five-second DDSim
reading in the six retained samples was 178.0 GiB. The joint directory
contained 2.41 GiB after readback and the filesystem had 179.3 GiB free.
The campaign monitor stopped after readback. The next stage needs a
separate physics study with adequate statistics.

The joint suite includes 13 offline tests, including replay of both
figures. The related calorimeter, tracker, logging, inventory and usage
suites passed, totalling 158 Python tests plus two dashboard checks.
The token site rejected reuse of a stale output and a destination outside
the site tree. A fresh build under `_site/token-site-pr180-final` passed.
The session, project, inventory, interaction and usage validators passed.
Initial CI required the
PR tracking records. The updated draft passed those checks before the
results were published.

## Changes and revision links

See the paired JSON file inventory. The baseline selector is unchanged.
Each recorded commit is a precursor to the final bookkeeping commit.

## Token accounting

Four closed turns, the campaign proposal and three explicit assignments,
contribute 10,599,753 input and 16,654 output tokens. The [recovery
inventory](../usage/USAGE-2026-12-21-joint-transport.json) includes only
these 10,616,407 tokens. Used explicit thread IDs, verified the parent
links, and dry-ran then imported with `session_log.py import-usage`.
The implementation turn was still active at the first collection. #179 remains a
separate account. At collection on this branch there were 743 disjoint
turns, 4,288,817,440 observed tokens and 111 journals without usage.

## Follow-up

Review the controls and material exclusions before any extended campaign.
Recover the remaining coordinator turn once closed.

## Assignments

Explicit roles from .codex/agents on a5244df885ce59811be33c832567c2b0a3d69f49.
Use .agents/skills/nodd-coordinate and nodd-review-validation. No nested delegation.

- JOINT-XML · SoftEng · write only tools/joint_transport/geometry.py and tools/joint_transport/test_geometry.py plus ignored build/joint/geometry and build/joint/tracker. Use tools/tracker_dd4hep, tools/hcal_entry, tracker_panels and DES043 integration recipe. Assemble the active tracker, beam pipe, #178 and optional #176 compact. Deliver generated XML, sources, checks and exact build paths to coordinator. No transport.
- JOINT-IF · SysArch · read only, no owned files. Inspect DES043, #176 and #178 interfaces and combined worlds. Return evidence of likely conflicts, material assumptions and targeted checks.
- JOINT-PHYS · PhysVal · read only, no owned files. Assess earlier combined shower protocol, tracker and calorimeter readouts. Return proposed checks, poison cases and limits for a 100–1000 event smoke pilot.

### Specialist handoffs

- JOINT-XML supplied the isolated builder and five offline tests. Both
  worlds preserve tracker-specific epoxy, aluminium, CFRP and foam.
  The positive pixel endcap uses an independent collection name.
- JOINT-IF identified the beam pipe and F1 radial clearance, the two
  distinct pipe solids, and the concentrated 346.25° tracker route.
  The protocol includes that point and the utility-slot comparison.
- JOINT-PHYS identified five-system assumptions in the previous observer,
  the extended HCAL layer indices and the tracker system width. The
  new checks distinguish hit types, preserve repeated tracker cells and
  include the signed F1 seam. These are separate technical contributions,
  with no claim of native profile loading or approval.

## Follow-up accounting on 2026-12-21

The [closed implementation turn](../usage/USAGE-2026-12-21-joint-implementation.json)
adds 37,952,410 input and 65,814 output tokens. The five completed
turns now total 48,552,163 input and 82,468 output tokens, or 48,634,631
combined. The HCAL winding follow-up has a separate journal. None of its
live counters enter this record.
