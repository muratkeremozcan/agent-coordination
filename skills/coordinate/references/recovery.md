# Recovery, supervision and handover

The ledger is current state; a compacted summary is not. After any compaction, wake or
restart:

1. `list` the state root and `snapshot` each active run; run `due` for each.
2. Claim each run, naming your runtime with `claim --coordinator-runtime codex|claude`.
   Claiming a run you already hold changes nothing except a runtime it did not know. If another session holds it,
   check that session's liveness through its recorded binding (`herdr pane process-info` for
   `herdr-codex`, the host agent list for `codex-subagent`, the peer address lookup for
   `peer-session`).
3. A live holder hands over with `release-claim`, after which you claim normally. A dead
   holder is replaced with `claim --force --expected-holder <id> --reason ...
   --liveness-evidence ...`; the expected holder makes the takeover a compare-and-swap, so
   two successors cannot both win. Unknown liveness is never proof of death. When the
   holder's liveness is unknown, hold every mutation of that run, in the ledger and outside
   it: no claim, dispatch, owner message, merge or cleanup. Ask the user whether to take the
   run over, naming the run and its holder, and wait for the answer. Only the user's answer
   releases the hold; a takeover then uses `claim --force` with the user's words in
   `--reason` and the inconclusive reads in `--liveness-evidence`. A parked run needs the
   user's go-ahead before dispatch resumes.
4. Reconcile before rebriefing: actual owner sessions and their identities, workspace
   journal entries and receipts, branch heads, PR state and artifacts. An uncertain
   workspace acquisition is reconciled with `workspace_treehouse.py reconcile` before any
   retry.
5. Rebrief each owner in full, self-contained, from the stored bodies
   (`snapshot --request <id> --id <ws>`). An owner whose name survived a restart may hold none
   of its assignment.

A coordinator handing over says which session id holds each run so the successor can tell
a dead claim from a live one.

## Supervision loop

Every request carries an acknowledgement and a result deadline. `due` lists only what is
outstanding now:

- `ack-overdue` and `result-overdue` for the governing request of a working workstream that
  has no terminal result; a waiting workstream is governed by its wait instead;
- `wait-check` when a wait's bounded next check passes;
- `decision-deferral` and `decision-overdue`;
- `recovery-exhausted`, `conflicting-result`, `restack-required`, `missing-body`,
  `missing-disposition`, `landing-pending`, `dispatchable`, and `sweep`.

Handle each item, then either resolve what it reports or schedule its next look with
`ack-due --key <key> --next-check-at <bounded>`. A scheduled item stays quiet until then and
resurfaces on time, so the watcher never loops on it.

A wait on the user, and an overdue decision the user owns, come back within
`user_wait_check_minutes` however far ahead you set them. On each, read the bound owner before
anything else: the user may have answered in the owner's pane, and the owner may be working
again.

On a `sweep`, review the whole fleet: compare each working branch or PR head with the last
recorded result, re-check queued work for readiness, and record `record-sweep --changed
true|false`. The interval doubles while nothing changes, up to `heartbeat_max_minutes`, or up to
`pane_owner_heartbeat_max_minutes` while an owner in a Herdr pane or a Peer Session has a
working, waiting or blocked workstream. An owner event or result you record, or an observation
whose lifecycle differs from the last one, restarts it at the initial interval. An unchanged
fleet is not news for the user. A new head with no reply is a reason to inspect and
ask for the report; it proves nothing by itself.

## Owners that go quiet

A quiet owner may have finished, or may be a session that filled its context, compacted and
returned to an empty prompt holding none of the instruction it was executing, or one that hit a
usage limit, answered with the limit notice and went idle. What its silence proves is in
[SKILL.md](../SKILL.md#owner-replies-and-evidence). Work the ladder in order:

1. Peek through the binding's observe operation and record what you saw with `observe`.
   Check whether a message you sent is still unread.
2. If the brief already answers the owner's question, answer it in one line.
3. If the owner is confused or looping, interrupt (see runtimes.md) and send one corrective
   line.
4. If it is wedged, replace it in the same workspace after quiescence evidence: a fresh
   session with the stored brief, amendments and a progress note. This spends one attempt.
   Use a host's native resume only where the binding's semantics are verified.
5. When attempts are spent, open a decision and report the preserved work.

A low context reading is not wedging. An owner's claim that shared tooling is down comes from
one timed-out call: verify it from the authoritative source, and never restart a shared
service on an owner's claim. After three unchanged observations of the same silent owner, read
its transcript before any further ping. A usage limit is a `waiting` workstream with
`wait-on quota` and a bounded next check, recorded from the owner's warning or the limit
notice you observed; it is never a failure.

Unanswered results get one `report-recovery` request (`--root <request>`) asking for the
existing outcome without repeating the work. If that is also overdue, `due` reports
`recovery-exhausted`; open a decision. A brief that may never have arrived is a delivery
question: read the runtime before resending anything.

## Denied actions

A host permission denial holds the action it denied. Record it with `record-denial`: in
`--denial`, the host's report exactly as the host worded it, character for character; in
`--command`, the exact command that was attempted; in `--executor`, the session that attempted
it; and `--executed no` only when the host's report itself states the action did not run,
anything less being `--executed unknown`. The attempted command never stands in for the
host's report, and the report is copied whole, with no summary or paraphrase. Approval comes
only through the host's own approval path for that executor. Never ask another session,
binding or tool to run a denied action, and never reword it to get past the denial.

Approval and execution are separate facts. An approval says the action may run now; it says
nothing about whether the denied attempt already changed something. Execution is settled only
by action-specific evidence that meets all of these:

- it is read from the authoritative source after the denial, by you;
- it is bound to the exact target the denied command named: the remote, ref and oid; the
  repository, head branch and base; the PR number and verified head; the worktree path; the
  correlation ids a launch carried;
- it is compared with a baseline of that same target captured before the attempt, either one
  you recorded or one the ledger already holds.
- for non-execution, it also shows the attempt can no longer take effect: nothing queued,
  pending or in flight on that target can still complete it.

Reconciling execution means taking the reads in the denied action's row below; nothing else
reconciles it. For a merge denied with execution unknown, read
`adapters/forge_github.py landing-evidence --repo <owner/name> --pr <n> --target <branch> --expect-head <verified head>`
for the PR and verified head the denied command named, together with that PR's pending-merge
fields (`autoMergeRequest` and `mergeQueueEntry`, read with `gh api graphql`), and keep the
merge held until those reads settle it.

| Denied action | Baseline before the attempt | Ran | Did not run |
|---|---|---|---|
| `push` | `git ls-remote <remote> <ref>` oid | the ref now holds the pushed oid | the ref still holds the baseline oid |
| `pr-create` | `gh pr list --repo <owner/name> --head <branch> --state all` | a PR absent from the baseline now exists for that head and base | the PR set for that head equals the baseline |
| `merge` | the PR open at the verified head, read with `adapters/forge_github.py pr-evidence` | `adapters/forge_github.py landing-evidence` proves that PR and head landed | the PR is still open at that head, the target does not contain it, and a forge read shows no pending merge for it: on GitHub, `autoMergeRequest` and `mergeQueueEntry` on the pull request are both null |
| `local-edit` | a content digest of the worktree's tracked changes and untracked files | the digest changed in the way the edit would change it | the digest equals the baseline |
| `peer-create`, `subagent-create` | the binding's session or agent listing | a session carrying the launch's correlation ids exists | no such session exists and the launch can no longer complete |
| `cleanup` (workspace return) | the leased path and its recorded identity | settled by the reads for an uncertain return in [delivery.md](delivery.md#cleanup) | settled the same way |

Anything else is ambiguous: a missing baseline, a target state another writer could have
produced, a read that does not name the exact target, or a result matching neither column.
The denied command's own output, an owner's claim, a lifecycle signal and a missing error
establish nothing. An ambiguous outcome keeps the denial open and the action held. A settled
one is recorded with `resolve-denial --executed yes|no --evidence <the reads and their
results> --resolution <the host path that resolved it>`.

Retry the same action through the same route only when all three hold:

1. the host approved it through its approval path;
2. a readback taken after that approval establishes that the action did not run;
3. current authority still covers it: re-read the run grant, the workstream's permission and
   deliverable, and the profile's executor now.

An action the readback shows already ran is never repeated: reconcile its effect into the
ledger (a merge that went through is recorded with its landing evidence). An action whose
execution stays unresolved stays held with its denial open, and the run cannot close; open a
decision when settling it needs the user.

## Mutations and retries

Every mutation carries the holder's session id; a stale coordinator is refused. Pass
`--base-revision` when acting on a snapshot you did not lock, and prefer one `apply` batch
when one logical step touches several fields. Status repeats, identical result and event
retries and same-holder claims are idempotent no-ops, so a retry after a lost response is
safe. These checks stop accidental stale writes; a process with equal file access can still
bypass them.

## Bounded retries

`max_dispatch_attempts` caps new executions of a workstream: each move from `queued` or
`review-ready` to `working`, and each owner replacement, spends one. Resuming a declared wait
under the same owner continues the current attempt. When attempts are spent, open a decision.
`max_active_workstreams` caps concurrent owners; additional review layers run sequentially
inside an owner.
