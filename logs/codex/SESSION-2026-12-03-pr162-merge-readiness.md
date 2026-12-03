# PR162 merge readiness — 2026-12-03

User, exact: “Ok, prepare this for merging.” This bounded follow-up starts at
42a2818549d14e9366521ae2ce1bd568ea002e09 on the existing PR162 branch. Main remains
5245574fbc4be0ee638f6b430200445b8aef1b43; worktree was clean. The original dirty
nodd-main/publish.py checkout was untouched. The user authorizes preparation and
ready state; no merge or human scientific/engineering approval is inferred.

## Review and outcome

Connected GitHub metadata shows PR162 already open, non-draft and mergeable at
entry, with no public review comments. Project validation run46901841914 and
Token usage Pages run46901841919 pass on exact42a28185. Existing enhancement /
campaign:calorimeters labels are preserved. No ready-state toggle was needed.

The separate PhysVal/SoftEng assessments and all physics source/results remain
unchanged. A direct tree comparison against independently reviewed8ded943521b0315ab81b5e527008a1b44eb18410
passes for tools/fcal_response, prototypes/fcal_response,
software/analysis/fcal_response and docs/validation/fcal50. No physical design, transport, calibration or retained statistical/figure result
is changed. No new shower sample is run; only offline tests and render replay
are executed.
No native runtime or shared dependency installation was invoked for readiness.
The coordinator performed this small coupled CI/accounting pass; no new separate
scientific review is claimed. DES039/ADR010 remain DRAFT/PROTOTYPE.

A merge-preparation gap was fixed: the30offline FCAL tests were not in hostedCI.
Added7geometry/export tests to the standard-library build job, and23transport /
analysis tests plus retained-figure replay to the existing plotting job. Existing
pinned plotting requirements are reused, with no new dependency. Local exact
commands pass: both suites,30total, and all9PNG/PDF/SVG exports plus render.json
replay byte-identically in the existing analysis venv. Inventory10tests pass;
software inventory and its reviewed workflow fingerprint/page are refreshed.

## Finalized study accounting

Verified completed app turn01a236d9-71b0-7b43-9598-d2ca096e1b9a in thread
01a2366b-c189-7b33-8f9a-db65956bcc79, then used the repository usage-only recovery
on that exact thread. Only that stable turn is retained in
logs/usage/USAGE-2026-12-03-pr162-study-coordinator.json. Earlier PR turns and this
active readiness turn are excluded. Imported previously unowned49501052input,
156170output,49657222total into the existing study's canonical owner
SESSION-2026-12-02-fcal-energy-response. The eight existing specialist turns stay
in that owner unchanged. Total study coverage:9disjoint completed turns,
87077648input +301192output =87378840total;86301184cached inputsubset, not extra
tokens. Per-turn model/clientversion remain unavailable; no estimated counters.
Selected visible parent messages/operation metadata were allowlisted via the
existing visible.py helper and reviewed, excluding hidden reasoning, rawtool
arguments/results and private state. Verified child IDs preserve parentage.

## Publication and checks

The PR body now describes finalized accounting, added CI coverage and ready state,
while retaining raw-quartz, cut-sensitivity, historical-layout and no-optical /
engineering-acceptance limits. Connected PR info/comments supply the fresh
sanitized public snapshot. Interaction records synchronize both affected sessions.
Project/session/interaction/software/token-site validation and payload checks are
run before push. Only this PR's session, usage/visible evidence, inventory,
tracking, PR body and six workflow lines change. The scientific payload is
byte-identical to the reviewed source. Raw events and libraries remain ignored.

Final commit freezes this preparation record before hostedCI. CI on that commit
will be observed live and reported to the user after push; no future green result
is written into this journal or inferred from the earlier passed head. The
readiness turn has no finalized token usage while active. No merge is performed.
