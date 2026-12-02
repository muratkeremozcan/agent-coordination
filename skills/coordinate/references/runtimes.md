# Runtimes

Exact operations per binding, from the installed command help and the pinned transport. Use
the live CLI's help when a flag here and the installed version disagree, and record the
version you used. Each binding below names the evidence source its sends and reads produce;
what each source proves is in [SKILL.md](../SKILL.md#owner-replies-and-evidence).

## Choosing a route

The default runtime, the weight of an explicit request, the declared bindings and their
prerequisites are in [SKILL.md](../SKILL.md#dispatch). A requested runtime and transport
pairing that none of those bindings serves is unsupported in the pinned binding set. Codex
owners through Peer Sessions is one: `peer-session` carries Claude owners only. The transport
is the control channel; placement is separate, so Claude owners placed in Herdr panes still go
through `peer-session`. Report the
pairing as unsupported, name the bindings that do exist, and dispatch nothing for the
affected workstreams. A route that is unavailable here is reported the same way.

Any other route, whether another transport for the same runtime or another runtime, needs
the user's approval of that specific route. Open a decision with `open-decision --gates`
set to dispatch for those workstreams, resolve it only with the user's words, and quote them
in `assign --runtime-instruction` when the runtime changes.

## Herdr Codex (`herdr-codex`, Herdr 0.8.2)

- Place the owner: `herdr pane split --current --direction right --cwd <worktree> --no-focus`
  or `herdr workspace create --cwd <worktree> --label <owner> --no-focus`. Use the exact pane
  id the command returns in its JSON result; never guess one from a naming pattern.
- Start: `herdr agent start <owner> --kind codex --pane <pane id>`.
- Identity to record with `assign --owner-identity`: `pane_id`, `terminal_id`,
  `workspace_id` from `herdr pane list` or `herdr agent get`. A display name follows whoever
  occupies the pane and identifies nothing.
- Send: `herdr agent prompt <owner> "<one-line pointer>" --wait --timeout <ms>`. `--wait`
  reports `agent_blocked` when the agent already sits at an approval UI and
  `agent_prompt_stalled` when no state change follows; it does not track turns, so an earlier
  turn's completion can satisfy it.
- Read: `herdr agent read <owner> --source recent-unwrapped --lines 200`. It is a
  `runtime-read` only when taken from the recorded pane and terminal, with that identity
  recorded alongside it.
- Liveness: `herdr pane process-info --pane <pane id>` on the recorded pane and terminal. A Herdr
  registration survives the agent exiting to a shell, so `agent get` alone is not liveness.
- Watch: the watcher reads `herdr pane get <pane id>` for the agent status and terminal id, and
  the pane's recent text while the agent is not working. It needs the owner identity recorded
  with `assign` and a `herdr` on its path (`COORDINATE_HERDR_BIN` names another one).
- Interrupt: read the pane first; if a dialog is showing, do not send keys. Otherwise one
  `herdr agent send-keys <owner> esc`. The interrupt stays unconfirmed until a later read shows
  an idle composer. Ctrl+C on an idle composer can exit the session, so it is never used.
- Close: only pane ids this run created and recorded.

## Codex native (`codex-subagent`)

`spawn_agent`, `send_message`, `wait_agent` (bounded timeout), `interrupt_agent`. Record the
returned agent id as identity. Nothing outside the host shows a collaborator's state, so the
watcher reads nothing for it; call `wait_agent` in the same loop as the watcher. A subagent
assigned to a workstream may edit its workspace; planning or review helpers the coordinator
starts for itself stay read-only.

## Claude through Peer Sessions (`peer-session`)

Transport: `muratkeremozcan/peer-sessions` at the pinned commit in `adapters/session_bindings.py`,
contract v1 (pending).

`spawn-fleet.py` and `peer-inbox.py` live in the scripts folder of that Peer Sessions checkout.

- Launch: `spawn-fleet.py` with `--correlate run_id=<run> --correlate workstream_id=<ws>
  --correlate generation=<n> --receipt <path>`. Normalize the launch receipt with
  `adapters/peer_sessions_receipt.py --receipt <path> --session <name> --request-id <id>` and
  record it with `record-delivery`.
- Identity: `session_id`, and `pane_id`/`terminal_id` when placed in Herdr, from the receipt,
  plus the owner's peer name or `uds:` address as `address`, which the watcher matches replies
  against.
- Send: `SendMessage` to the address resolved at send time, with the `peer-request:` footer.
- Replies: `peer-inbox.py --request-id <id> --target <name>` gives `reply-correlated`
  replies. Lines found in pane text and passed with `--stdin` are `text-correlated`; record
  and settle them by [SKILL.md](../SKILL.md#owner-replies-and-evidence).
- Watch: give the watcher `--peer-inbox <checkout>/scripts/peer-inbox.py` and `--inbox-session`
  set to the session that receives the owners' replies; it then polls the verified replies from
  each owner. An owner placed in Herdr is also read through its pane, as for `herdr-codex`.
- Interrupt: unsupported in the pinned transport.

## First-run dialogs

A fresh session can stop at a dialog before it reads the brief, and a key typed into the pane
can answer it. Read the pane before sending anything.

- Claude Code: workspace trust and external-import prompts start on the decline option; a
  blind Enter exits. Answer only with the user's existing consent for that directory, otherwise
  record a `blocked` event naming the dialog.
- Codex: the "hooks need review" prompt cannot be answered by key; start Codex owners without
  unreviewed hooks or report the block.
- Any permission prompt for an action is a denial path. Never answer it for the user; handle it
  as [recovery.md](recovery.md#denied-actions) describes.

## Unsupported operations

| Binding | Unsupported |
|---|---|
| `herdr-codex` | provider session id, process start identity, request correlation by agent name |
| `codex-subagent` | visible pane, correlation beyond the host agent id |
| `peer-session` | targeted interrupt, sender or time provenance for text-correlated replies |
