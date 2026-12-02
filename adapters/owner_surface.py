#!/usr/bin/env python3
"""Owner surfaces the supervision watcher polls between ledger checks, per binding.

Owners reply through their binding, and a user can type straight into an owner's pane, so the
ledger alone misses an owner that went idle, reported in its pane, or resumed on the user's
word. Each reading here is read-only and cheap, and is reduced to a fingerprint the watcher
compares across cycles:

- an owner in a Herdr pane (`herdr-codex`, or `peer-session` placed in Herdr): the recorded
  pane's agent status from `herdr pane get`, checked against the recorded terminal id; while
  the agent is not working, also a digest of the pane's recent text, so a reply or typed input
  in an idle pane counts and a working agent's scrolling output does not;
- `peer-session`: the verified peer replies from the owner since the assignment's first request,
  read with the transport's `peer-inbox.py` when the watcher is given its path and the
  receiving session;
- `codex-subagent`: no surface outside the host; the coordinator reads it with `wait_agent`.

A changed fingerprint says only that the owner did something. It prompts a read of the bound
owner and is never evidence of a result.
"""

import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Callable

Runner = Callable[[list[str], float], tuple[int, str]]
COMMAND_TIMEOUT_SECONDS = 10.0
PANE_TEXT_LINES = 60
WATCHED_STATUSES = {"working", "waiting", "blocked", "review-ready"}
HERDR_PANE_BINDINGS = {"herdr-codex", "peer-session"}


def run_command(argv: list[str], timeout: float) -> tuple[int, str]:
    """Run a read-only command; any launch failure or timeout is an unreadable surface."""
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        return 127, f"{type(exc).__name__}: {exc}"
    return done.returncode, done.stdout if done.returncode == 0 else (done.stdout or done.stderr)


def herdr_bin() -> str:
    return os.environ.get("COORDINATE_HERDR_BIN") or "herdr"


def _digest(text: str) -> str:
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:16]


def read_herdr_pane(identity: dict, runner: Runner) -> tuple[str, str]:
    pane = identity["pane_id"]
    code, out = runner([herdr_bin(), "pane", "get", pane], COMMAND_TIMEOUT_SECONDS)
    if code != 0:
        return "unreadable", f"herdr pane get {pane}: exit {code}: {out.strip()[:200]}"
    try:
        data = json.loads(out)
        info = (data.get("result") or {}).get("pane") or data.get("pane") or {}
    except (ValueError, AttributeError):
        return "unreadable", f"herdr pane get {pane}: output is not a pane record"
    terminal = identity.get("terminal_id")
    if terminal and info.get("terminal_id") != terminal:
        return f"reoccupied:{info.get('terminal_id')}", f"pane {pane} now runs terminal {info.get('terminal_id')!r}"
    status = info.get("agent_status") or "unknown"
    if status == "working":
        return "working", f"pane {pane} agent working"
    argv = [herdr_bin(), "pane", "read", pane, "--source", "recent-unwrapped", "--lines", str(PANE_TEXT_LINES)]
    code, text = runner(argv, COMMAND_TIMEOUT_SECONDS)
    if code != 0:
        return f"{status}:text-unreadable", f"pane {pane} agent {status}; pane read exit {code}"
    return f"{status}:{_digest(text)}", f"pane {pane} agent {status}"


def read_peer_inbox(ws: dict, inbox: dict | None, runner: Runner) -> tuple[str, str]:
    if not inbox:
        return "unpolled", "replies unpolled: arm the watcher with --peer-inbox and --inbox-session"
    issued = [r["issued_at"] for r in ws["requests"] if r.get("generation") == ws["assignment_generation"]]
    if not issued:
        return "no-request", "no request issued to this assignment yet"
    sender = (ws.get("owner_identity") or {}).get("address") or ws["owner_id"]
    argv = [sys.executable, inbox["script"], "--session-id", inbox["session"], "--from", sender]
    argv += ["--since", min(issued), "--all", "--json"]
    code, out = runner(argv, COMMAND_TIMEOUT_SECONDS)
    try:
        messages = json.loads(out).get("messages") or []
    except (ValueError, AttributeError):
        return "unreadable", f"peer-inbox exit {code}: {out.strip()[:200]}"
    ids = [str(m.get("msgId")) for m in messages]
    return f"replies:{len(ids)}:{ids[-1] if ids else '-'}", f"{len(ids)} verified repl(ies) from {sender}"


def read_owner_surfaces(record: dict, runner: Runner = run_command, inbox: dict | None = None) -> dict[str, dict]:
    """One reading per active workstream with an owner, keyed by workstream, owner and generation."""
    readings = {}
    for ws in record["workstreams"]:
        if ws["status"] not in WATCHED_STATUSES or not ws.get("owner_id") or not ws.get("binding"):
            continue
        binding = ws["binding"]
        identity = ws.get("owner_identity") or {}
        parts = []
        if binding in HERDR_PANE_BINDINGS and identity.get("pane_id"):
            parts.append(("pane", *read_herdr_pane(identity, runner)))
        if binding == "peer-session":
            parts.append(("inbox", *read_peer_inbox(ws, inbox, runner)))
        if binding == "codex-subagent":
            parts.append(("host", "host-only", "no surface outside the host: read it with wait_agent"))
        if not parts:
            parts.append(("none", "unobservable", f"{binding} owner has no recorded pane to read"))
        readings[f"{ws['id']}/{ws['owner_id']}/g{ws['assignment_generation']}"] = {
            "workstream": ws["id"],
            "binding": binding,
            "fingerprint": "; ".join(f"{name}={fingerprint}" for name, fingerprint, _ in parts),
            "detail": "; ".join(detail for _, _, detail in parts),
        }
    return readings


def changes(baseline: dict[str, str], current: dict[str, dict]) -> list[dict]:
    """Surfaces whose fingerprint moved since the baseline; a surface new to the baseline is not a change."""
    return [
        {
            "workstream": reading["workstream"],
            "binding": reading["binding"],
            "before": baseline[key],
            "after": reading["fingerprint"],
            "detail": reading["detail"],
            "next": "read the bound owner through its binding; this activity is not a result",
        }
        for key, reading in current.items()
        if key in baseline and baseline[key] != reading["fingerprint"]
    ]
