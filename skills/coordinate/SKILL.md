---
name: coordinate
description: Coordinate engineering work that splits into two or more independent workstreams. One coordinator plans, dispatches runtime-matched owner sessions, supervises them, verifies their results through a durable ledger, and integrates. Use when the user says "coordinate", "parallelize", "delegate", "babysit", "run overnight" or "run a fleet".
---

# Coordinate

The user states a goal once. You split it into independent workstreams while keeping the
original intent visible. Each workstream gets a bounded brief, one owner and an acceptance
bar. Progress, open questions and decisions survive compaction or a dead session because they
live in the run ledger. You reconcile owner results into one answer the user can act on.

The architecture is fixed at two levels:

1. **One coordinator**, accountable to the user, owns planning, scheduling, the ledger,
   supervision, verification, integration and the single user-facing answer.
2. **Independent owners**, one per workstream, own implementation reasoning and keep their
   session through review and every fix. Each owner may run bounded subagents and at most
   the profile's number of reviewer sessions of its own agent kind.

Paths to `scripts/`, `adapters/` and `profiles/` resolve from this repository's root, two
directories above this file's real path. Hosts usually load the skill through a symlink, so
resolve the link first (`realpath`). Call them by that absolute path from whatever directory you work in.

## When to coordinate

Coordinate when you can name at least two independent workstreams whose parallel execution
has clear value, or when the user explicitly directs you to coordinate this work.

Work locally, with no ledger and no owners, when the request is a read-only investigation,
one reasoning chain dominates, the change is compact and tightly coupled, delegation would
duplicate most of the context, or the user asks you to do it directly.

A trigger phrase is an explicit direction only when it asks for this workflow on the work at
hand ("coordinate this", "run a fleet on these three fixes"). When a request matches the
local-work conditions above and a trigger word appears in it incidentally (a code concept, a
quoted name, a passing remark), propose doing it locally, give the reason in one line, and
proceed locally unless the user answers with an explicit direction to coordinate. An explicit
direction decides either way: "coordinate this" starts a run even for compact work, and "do
it yourself" keeps work local even when it splits cleanly.

The user's current instruction wins over everything below.

## Before the first dispatch

1. **Resolve a run profile.** Start from `profiles/default.toml` or the user's own profile.
   It fixes topology, who pushes, opens PRs, merges and releases, review requirements, lane
   reuse, successor spawning, cleanup, concurrency, supervision windows and evidence age.
2. **Record authority per run.** Grant or withhold each of `local-edit`, `peer-create`,
   `subagent-create`, `push`, `pr-create`, `merge`, `release` and `cleanup`, quoting the
   user instruction behind each grant. A grant from an earlier run is not authority for this
   one. A later approval is recorded with `amend-authority`, and reaches a workstream only
   through `amend-permissions` naming it.
3. **Choose a state root** outside any personal assistant checkout and host skill
   directory, and pass it as `--state-root` or `COORDINATE_STATE_ROOT`. There is no default.
4. **Start the run, then add workstreams in dependency order.** Record the user's words
   verbatim and what each workstream must deliver. See
   [references/planning.md](references/planning.md).

```bash
python3 scripts/coordinator_state.py start --state-root "$ROOT" --title ... --intent ... \
  --coordination-reason ... --delivery-authority "<the user's words>" \
  --authority "$(cat authority.json)" --profile profiles/default.toml \
  --session-id "$ME" --coordinator-runtime codex|claude
python3 scripts/coordinator_state.py add-workstream --state-root "$ROOT" --run-id ... \
  --session-id "$ME" --title ... --kind ship|scout --repository ... --scope ... \
  --brief ... --acceptance-criteria '[...]' --delivery-authority ... \
  --permitted-operations '["local-edit","push","pr-create"]' \
  --deliverable local-branch|published-branch|pr|landed \
  [--forge-repo owner/name --target-branch main] --user-words "<verbatim>" \
  [--dependencies '["ws-1"]' --stack-parent ws-1]
```

A permission never implies a deliverable: a run may allow pull requests while a workstream
is asked only for a local branch.

## Dispatch

A Codex coordinator dispatches Codex owners and a Claude coordinator dispatches Claude
owners unless the user names another kind. A runtime or transport the user names explicitly
is part of the request, and an installed transport never changes the requested runtime. The
declared bindings (`adapters/session_bindings.py`):

- `herdr-codex`: Codex owners in Herdr panes. Needs `HERDR_ENV=1` in your pane; if it is
  missing, report that Herdr control is unavailable here and stop this route.
- `codex-subagent`: native Codex collaboration tools, from a Codex coordinator only, when
  Herdr was not requested. A Claude coordinator's Codex owners go through `herdr-codex`.
- `peer-session`: Claude owners through Peer Sessions, wherever they are placed (Herdr or
  cmux); placement is a fact of the transport's launch receipt.

The ledger refuses an unknown binding, and a runtime other than yours without
`--runtime-instruction` quoting the user. A requested pairing no binding serves, and the
approval any other route needs, are in
[references/runtimes.md](references/runtimes.md#choosing-a-route), with exact commands,
first-run dialogs and unsupported operations per binding.

Inspect existing workers before creating any. When the user names a live worker, contact it
first and record its identity.

For each ship workstream:

1. Acquire a workspace with `adapters/workspace_treehouse.py acquire`, pinning the base to an
   exact commit (`--fetch-remote` refreshes a remote-tracking base first). Record the receipt
   with `record-workspace`. A blocked or uncertain receipt keeps the workspace leased for
   inspection; it is never dispatched.
2. `assign` the owner with `--owner-identity` (the pane and terminal ids, agent id or peer
   session the binding exposes). Replacing an owner is a handover with quiescence evidence
   and spends one dispatch attempt.
3. Move it to `working`. The ledger refuses unless every ordinary dependency meets the
   dependency predicate and any stack parent meets the separate stack-parent predicate, both
   in [references/planning.md](references/planning.md#dependencies-and-stacking); no decision
   gates dispatch; the workspace is ready; and concurrency and attempts allow it.
4. `issue-request` with a fresh request id (follow-ups carry `--body` or `--body-file`; the
   body is stored by digest), then send the brief from
   [references/worker-brief.md](references/worker-brief.md). Long briefs go as a one-line
   pointer to the stored body. What confirms the dispatch is in
   [Owner replies and evidence](#owner-replies-and-evidence).

A scout reads a plain checkout or the owner's worktree, needs no lease, and uses
[references/scout-brief.md](references/scout-brief.md).

## Owner replies and evidence

Owners reply `ack`, `progress`, `question`, `blocked` or `waiting` (`record-event`), and
`completed` or `failed` (`record-result`), echoing request id, generation and attempt.

Transport and lifecycle facts prove no processing and no result: a launch (which does not prove
delivery either), a delivered prompt, a returned `--wait`, and idle, done or delivered states.
A dispatch is unconfirmed until the owner's `ack` arrives, and a session that went quiet after
hitting a usage limit looks exactly like one that finished.

Every reply names its source. A `reply-correlated` reply, which the transport ties to the
request, or a `runtime-read` you took yourself from the owner's recorded runtime identity
carries effects. Correlation text found without that binding (a forwarded transcript, a pane
caption, pane text) is `text-correlated` and proves neither its sender nor its time, whatever
request id, generation and attempt it quotes. Always record it as soon as you find it, with
`"source": "text-correlated"` in its receipt; the ledger stores it as uncertain. Then take a
fresh read of the recorded identity: `reconcile-evidence` settles only an entry the ledger
already holds, so text you did not record can never be settled.

A question or blocker opens a decision scoped to the work it gates. An owner's question names
its default and when it proceeds on it, and the owner keeps doing the work the question does not
block; answer before then, or expect the owner to have proceeded on that default. A waiting event
becomes the workstream's wait with `update-workstream --status waiting --from-event`.

Only the latest substantive request governs. Its first accepted terminal result is canonical;
a different reply in the same recovery chain is a conflict until `reconcile-result` picks one;
a later request or failure supersedes an older completion.

## Review, completion and rebases

`review-ready` needs the governing request's completed result on the current base, and
`completed` comes only after it. What `completed` needs, including how fresh publication
evidence must be, is in [references/delivery.md](references/delivery.md#completion). When the
base moves or a stack parent is rewritten, follow
[the rebase sequence](references/delivery.md#integration).

A fixable defect sends the workstream back to `working` with the same owner. Read
[references/delivery.md](references/delivery.md) before you record completion, rebase, land or
return a workspace.

## Supervision

Do not end a turn while the run you hold has active workstreams unless a verified wake source
is armed or the run is parked:

- Claude Code: run `scripts/coordinator_watch.py` as a background task; its exit re-invokes
  the session. Arriving peer messages also wake you.
- Codex: a Codex turn end is never a wake source, because nothing re-invokes the session after
  it. Stay in the turn: run the watcher in the foreground with `--max-wait` just under the
  host's per-call limit, handle what it reports, and re-arm it at once; collaborator results
  arrive through `wait_agent` in the same loop. To end the turn anyway, `park` the run and tell
  the user in one line that nobody is watching it until they return.
- Otherwise report the limitation, `park` the run and tell the user the same.

The watcher exits on a `due` item, `owner-activity`, a heartbeat, a claim change or a signal.
`owner-activity` means a bound owner's surface changed: a Herdr pane's agent state or idle text,
or a new verified peer reply (what each binding exposes is in
[references/runtimes.md](references/runtimes.md)). It is a lifecycle fact, so it proves nothing
by itself: read the bound owner through its binding and record what that read shows. Handle
what `due` lists by [the supervision loop](references/recovery.md#supervision-loop), then
re-arm.

`turnend-check` is the last command of every turn that ends while you hold a run. It passes
only for a parked run, a run with no active workstream, or a running, live, recently cycling
watcher of the current holder, and never for a Codex holder or one whose runtime the ledger does
not know. When it fails, the turn does not end: re-arm, or park and tell the user. The recovery ladder and silence rules are in
[references/recovery.md](references/recovery.md).

## Landing and cleanup

Completion and landing are separate steps. Land only by
[references/delivery.md](references/delivery.md#landing), which owns the landing preconditions,
the pre-merge read, the merge command, and a queued or unknown outcome.

Record, resolve and retry a permission denial only by
[references/recovery.md](references/recovery.md#denied-actions).

Workspace return is the last step. Inventory owned processes and ignored files, and signal or
return anything, only by the cleanup rules in
[references/delivery.md](references/delivery.md#cleanup).

## Recovery

On wake or after compaction, follow [references/recovery.md](references/recovery.md) before
any other action, including the rule for a run another coordinator holds.

## Escalation

Resolve tactical choices yourself inside the run's authority and record the rationale. Read the
run's recorded authority before asking the user to approve an action: a grant recorded for this
run is not asked for again, and an approval the user already gave in this run is recorded with
`amend-authority` and used.
Open a decision only for scope expansion, product behavior, a durable architecture
commitment, a destructive or irreversible action, a security or privacy choice, an external
action under the user's identity, authority the run does not hold, or a genuinely subjective
priority tradeoff. A decision that belongs to the user is resolved only with the user's own
words. Batch what reaches the user into one message with the exact question, your
recommendation and what keeps moving meanwhile.

Testing strategy is not designed here; a workstream that turns out to be a
test-architecture question routes to the user's test-architecture process.
