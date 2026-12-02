# Delivery, review and integration

## Findings

A real defect found by review, CI or the automated reviewer, in or around the workstream,
is fixed in that workstream's pull request before it lands, including a pre-existing defect
or a flake the owner hit. Reviewers are briefed for material defects only: wrong behavior, a
test that cannot fail, a broken acceptance criterion. From the profile's
`regressions_only_from_round`, review looks only for regressions against earlier fixes.

The implementation owner never decides a finding that would expand scope. Restoring behavior
the user already accepted is the owner's job, however much work it takes. A finding that would
add behavior, change a public interface, alter security posture or data handling, or add cost
comes to the coordinator, and from there to the user when it is the user's call. A label such
as "security" or "architecture" on a finding is evidence, never authority. A legitimate
re-plan is explicit: the coordinator records it as a decision with its reason.

## Review

Independent review is the profile's `required` list. Reviewers may be a test-architecture
review, a reviewer session of the owner's agent kind, subagent review layers, or an automated
PR reviewer, as the repository and profile configure. Each owner may start at most
`max_reviewer_sessions_per_owner` reviewer sessions. Every reviewer signals only processes it
started. A reviewer that returned nothing is a missing pass, recorded as `not-run` or
`unavailable`.

## Completion

`completed` needs the governing result's artifacts, passing
verification, the profile's review, your own head-bound verification, and the evidence for the
workstream's deliverable:

| Deliverable | Completion evidence |
|---|---|
| `report` (scouts) | the report artifact and a full decision inventory |
| `local-branch` | the result head and coordinator verification on it |
| `published-branch` | `record-publication` with `{schema: 1, kind: branch, source: git, remote, remote_ref, oid, read_at}` naming the head |
| `pr` | `record-publication` with `adapters/forge_github.py pr-evidence` output |
| `landed` | as `pr`, then a proven [landing](#landing) before the run closes |

PR evidence passes only when every condition holds: the delivery contract's repository and
target branch, the bound PR, the workstream's branch and the result head; open, not a draft,
not conflicting; every required check passing from its required producer; nothing failing or
pending; no unresolved review thread. An empty check list passes only for a workstream
declared `--no-ci` with no required check. The ledger checks the evidence object; it cannot
prove the JSON came from GitHub, so the coordinator runs the reader itself.

Publication evidence also has to be fresh: younger than `evidence_max_age_minutes` at the
moment you use it. A read that passed when you recorded it and has since aged past that limit
no longer counts, even on an unchanged head: before recording completion, read `pr-evidence`
(or the remote ref for a published branch) again and record the new read with
`record-publication`. A read of another head never counts.

While the profile's `forbid_agent_coauthors` holds (the default), ship completion also needs
a coordinator verification entry from `adapters/workspace_treehouse.py check-coauthors
--repo-path <worktree> --base <base> --head <head>` with exit 0: no agent co-author trailer in
the range. Human co-authors pass.

Record completion with `update-workstream --status completed`, passing each check you ran
yourself as one `--verification` JSON object `{command, exit_code, head_sha}`; the
`check-coauthors` output is already such an entry.

## Pull requests

Owners run the repository's own focused gates, then push and open the pull request as ready
when the profile assigns those actions to owners and the run grants them. CI carries the full
chain. An owner owns its pull request until every check is green and every automated review
finding is fixed or answered with a stated reason and its thread resolved.

## Integration

Name the landing order when branches share files and land one at a time; branches behind
hold until their turn. Bind review and test evidence to the exact head and base. When the
base moves, follow the rebase sequence: `advance-base` with evidence, a `rebase` request, the
owner's result at the new base. A result reported at the new base before your `rebase` request
never governs. An owner rebases on its own when the host reports its change behind or
conflicting, reruns its gates and reports `progress` with the new base and head; record
`advance-base` and issue the `rebase` request at once, and the owner answers it with
`completed` straight away. A stacked child of a
rewritten parent is followed with `restack`; a completed child whose parent moved stops
satisfying its dependents and cannot land until a successor (`add-workstream --supersedes`)
carries it.

An infrastructure failure before any test runs is rerun once, and the robustness gap that
let it fail is fixed in the current pull request. A rerun on a head that has since been
replaced is cancelled.

## Landing

Merge only when all of these hold; the ledger checks them
when you record the landing, after the merge, so check them yourself first:

- the workstream is verified `completed`, needs no restack and is not superseded;
- the run's `merge` grant and the workstream's permission (`amend-permissions` after a later
  approval);
- the executor is the one the profile names;
- no open `merge` denial and no open decision gating landing.

For a GitHub delivery, each read below is bound to the workstream's PR and verified head:

1. **Pre-merge read.** Read `pr-evidence` as the last step before the merge command. It must
   pass the predicate in [Completion](#completion), and it becomes the landing's `pre_merge`
   evidence. An earlier read never serves, including the one recorded at completion, however
   recent. If anything comes between the read and the merge command (another check, a
   question, a wait), or the read would be older than `evidence_max_age_minutes` when the
   command runs, read again.
2. **Merge.** Run `gh pr merge <n> --match-head-commit <verified head>` with `--squash`,
   `--merge` or `--rebase` as the repository does, once per pre-merge read. Never `--admin`
   or `--delete-branch` unless the user names them. The command's own output proves nothing
   about the landing.
3. **Landing read.** Read `landing-evidence` after the command returns.
   - Merged at the verified head, with the target containing the merge commit: record the
     landing (step 4).
   - A host permission denial: follow [Denied actions](recovery.md#denied-actions).
   - Not merged, with the merge queued, pending or of unknown outcome (a queue or auto-merge,
     a lost response, a timeout, an unreadable read): `record-landing-pending` with the
     command and the outcome it reported, then read `landing-evidence` again at each
     `landing-pending` due item. A pending landing is recorded only when a later landing read
     shows the merge (step 4), and is never merged again blindly.
   - Not merged, and the reads in the `merge` row of
     [Denied actions](recovery.md#denied-actions) show the attempt did not run: nothing is
     pending. Fix the cause, then start again at step 1.
4. **Record the landing** with `record-landing`, passing the step 1 read as `pre_merge` and the
   landing read that showed the merge as `forge`. The ledger requires the merged head to be
   the verified head, the target to contain the merge commit, `pre_merge.read_at <= merged_at
   <= landing.read_at`, and both reads within `evidence_max_age_minutes` of `merged_at`, so
   record it as soon as a landing read shows the merge. When either read falls outside that
   window (a slow merge queue, or a landing read taken late), the ledger refuses the landing:
   keep it pending, open a decision, and never merge again.

## Dispositions

Every completed ship workstream gets `record-disposition` before the run closes:
`left-for-review` (the user asked for a PR without a merge), `landed` (once
[the landing is recorded](#landing)), `not-landing`, or `superseded` by a named successor, with
the artifact and who follows it up. An instruction the user already gave settles it; no new
question is needed.

## Cleanup

Owners are retained through integration and fixes. Reviewer sessions are closed after their
evidence is accepted only when the profile says so and the run grants cleanup. Before a
squash or rebase landing's workspace is returned, keep the tested commits with
`workspace_treehouse.py retain-head`, which fetches the PR's pull ref from the verified remote
and writes a create-only ref; it grants no cleanup authority.

Workspace return is destructive. Return a workspace only through
`workspace_treehouse.py release`, and only when every condition below holds. Anything else,
including a doubt the list does not name, retains the workspace: report it with its follow-up
owner. A run may finish with retained workspaces and explicit follow-up ownership.

1. The run grants `cleanup` and you hold the run.
2. Both inventories below are complete.
3. A preservation check you ran yourself on the worktree finds no uncommitted, untracked or
   valuable ignored file, and the head landed or kept on a retained ref.
4. Every inventoried process is proven gone: a probe of its pid finds no process, or a process
   whose start identity differs from the recorded one. A process that is live, or whose probe
   fails or times out, is not proven gone.
5. The ledger holds `eligible` evidence recorded after those checks:
   `update-workstream --cleanup-disposition eligible --cleanup-evidence` with
   `{clean_worktree: true, landed_or_retained: true, detail, checked_at, worktree, head_sha}`,
   where `detail` names the exact checks you ran on the worktree and both inventories. It
   counts for the profile's `cleanup_evidence_max_age_hours` and only while no later result or
   landing exists; `release` refuses it otherwise, and you check again and record new evidence.

`release` re-runs the preservation check and probes each identity passed as `--owned-process`;
pass every inventoried identity, to `check-release` as well. The adapter checks only the
identities it is given, and a TreeHouse return terminates whatever still runs in the worktree.

**Owned-process inventory.** It comes from launch accounting: every process started for the
workstream is recorded at launch with `workspace_treehouse.py process-identity --pid <pid>`,
whether you started it or the owner or a reviewer reported starting it, together with the
current descendants of each recorded process (walk the process table from those roots under
the same pinned time zone and locale). A probe of the worktree, such as `lsof +D <worktree>`,
is a cross-check only: a process can be invisible to it or have released its handles there. A
binding that exposes no process start identity, such as `herdr-codex`, does not by itself
leave a gap: identity is established when the launch record names the pid (for Herdr,
`herdr pane process-info` on the recorded pane) and `process-identity` captures its start time
from the host process table at launch. The inventory is incomplete when any launch path is
unaccounted for (an owner that cannot report what it started), any identity cannot be
established from the available evidence, a cross-check finds a process the inventory lacks, an
entry lacks the pinned identity format, or a probe used to build it fails.

**Ignored-file inventory.** Enumerate ignored files NUL-delimited, as the adapter does, so
quoted or unusual names are not missed: `git -C <worktree> ls-files -z --others --ignored
--exclude-standard`. Classify each one: rebuildable (dependency installs, build caches) or
valuable (output that cannot be regenerated, local data, logs a finding cites). A file you
cannot classify counts as valuable. Pass a `--valuable-ignored` glob for each valuable class.
Any match keeps the workspace: move each valuable file out of the worktree to a preserved
location, then run `check-release` again with the same globs. Never drop a glob to get a
release through.

Signal only processes in the owned-process inventory. Before any signal, capture the pid's
identity again: its `started` value and format must equal the recorded ones. A mismatch means
the pid now belongs to another process, which is left alone.

A return whose outcome is uncertain is settled by your own reads before any retry: TreeHouse's
lease table (`treehouse status`) and the workspace's identity (the path, its Git common dir,
branch and head). When those reads agree, record the verified outcome with
`workspace_treehouse.py reconcile-return --workstream <ws> --found returned|still-leased
--evidence <the reads>`, which applies only after an interrupted or failed return. When they
disagree or cannot be taken, the workspace stays held.
