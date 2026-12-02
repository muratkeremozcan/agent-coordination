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
- `peer-session`: the verified peer replies from the owner's recorded `address` since the
  assignment's first request, read with one `peer-inbox.py` call per cycle when the watcher is
  given its path and the receiving session;
- `codex-subagent`: no surface outside the host; the coordinator reads it with `wait_agent`.

Readings are keyed by workstream, owner, generation and latest request, so a new request (and
the coordinator's own send that follows it) starts a fresh baseline. A reading that could not
be taken is unreadable: it never counts as a change in either direction, and the last readable
fingerprint stays the baseline, so a flaky probe does not wake the coordinator twice.

A changed fingerprint says only that the owner did something. It prompts a read of the bound
owner and is never evidence of a result.
"""

import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Callable
from datetime import UTC, datetime

Runner = Callable[[list[str], float], tuple[int, str]]
COMMAND_TIMEOUT_SECONDS = 10.0
PANE_TEXT_LINES = 60
WATCHED_STATUSES = {"working", "waiting", "blocked", "review-ready"}
HERDR_PANE_BINDINGS = {"herdr-codex", "peer-session"}
UNREADABLE = "unreadable"


def run_command(argv: list[str], timeout: float) -> tuple[int, str]:
    """Run a read-only command; any launch failure or timeout is an unreadable surface."""
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        return 127, f"{type(exc).__name__}: {exc}"
    return done.returncode, done.stdout if done.returncode == 0 else (done.stdout or done.stderr)


def herdr_bin() -> str:
    return os.environ.get("COORDINATE_HERDR_BIN") or "herdr"


def readable(fingerprint: str) -> bool:
    return UNREADABLE not in fingerprint


def _digest(text: str) -> str:
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:16]


def _text(value: object) -> str | None:
    return value if isinstance(value, str) and value and not value.startswith("-") else None


def read_herdr_pane(identity: dict, runner: Runner) -> tuple[str, str]:
    pane = _text(identity.get("pane_id"))
    if pane is None:
        return UNREADABLE, "recorded pane id is not a usable string"
    code, out = runner([herdr_bin(), "pane", "get", pane], COMMAND_TIMEOUT_SECONDS)
    if code != 0:
        return UNREADABLE, f"herdr pane get {pane}: exit {code}: {out.strip()[:200]}"
    try:
        data = json.loads(out)
        info = (data.get("result") or {}).get("pane") or data.get("pane")
    except (ValueError, AttributeError):
        info = None
    if not isinstance(info, dict):
        return UNREADABLE, f"herdr pane get {pane}: output is not a pane record"
    terminal = identity.get("terminal_id")
    if terminal and info.get("terminal_id") != terminal:
        return f"reoccupied:{info.get('terminal_id')}", f"pane {pane} now runs terminal {info.get('terminal_id')!r}"
    status = info.get("agent_status") if isinstance(info.get("agent_status"), str) else "unknown"
    if status == "working":
        return "working", f"pane {pane} agent working"
    argv = [herdr_bin(), "pane", "read", pane, "--source", "recent-unwrapped", "--lines", str(PANE_TEXT_LINES)]
    code, text = runner(argv, COMMAND_TIMEOUT_SECONDS)
    if code != 0:
        return f"{status}:{UNREADABLE}", f"pane {pane} agent {status}; pane read exit {code}"
    return f"{status}:{_digest(text)}", f"pane {pane} agent {status}"


def _since(ws: dict) -> str | None:
    issued = [r["issued_at"] for r in ws["requests"] if r.get("generation") == ws["assignment_generation"]]
    return min(issued) if issued else None


def _instant(stamp: object) -> datetime | None:
    if not isinstance(stamp, str):
        return None
    try:
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def read_peer_inbox(peers: list[dict], inbox: dict | None, runner: Runner) -> dict[str, tuple[str, str]]:
    """One inbox read for every peer owner this cycle, split by each owner's recorded address."""
    readings: dict[str, tuple[str, str]] = {}
    polled = []
    for ws in peers:
        address = _text((ws.get("owner_identity") or {}).get("address"))
        if not inbox:
            readings[ws["id"]] = ("unpolled", "replies unpolled: arm the watcher with --peer-inbox and --inbox-session")
        elif address is None:
            readings[ws["id"]] = ("unpolled", "replies unpolled: record the peer's address in --owner-identity")
        elif _since(ws) is None:
            readings[ws["id"]] = ("no-request", "no request issued to this assignment yet")
        else:
            polled.append((ws, address))
    if not polled:
        return readings
    since = min(_since(ws) for ws, _ in polled)
    argv = [sys.executable, inbox["script"], "--session-id", inbox["session"], "--since", since, "--all", "--json"]
    code, out = runner(argv, COMMAND_TIMEOUT_SECONDS)
    try:
        messages = json.loads(out).get("messages")
    except (ValueError, AttributeError):
        messages = None
    if not isinstance(messages, list):
        for ws, _ in polled:
            readings[ws["id"]] = (UNREADABLE, f"peer-inbox exit {code}: {out.strip()[:200]}")
        return readings
    for ws, address in polled:
        start = _instant(_since(ws))
        ids = [
            str(m.get("msgId"))
            for m in messages
            if isinstance(m, dict)
            and address in (m.get("name"), m.get("from"))
            and (stamp := _instant(m.get("timestamp"))) is not None
            and start is not None
            and stamp >= start
        ]
        readings[ws["id"]] = (f"replies:{len(ids)}:{ids[-1] if ids else '-'}", f"{len(ids)} verified repl(ies)")
    return readings


def _latest_request(ws: dict) -> str:
    current = [r for r in ws["requests"] if r.get("generation") == ws["assignment_generation"]]
    return current[-1]["request_id"] if current else "-"


def read_owner_surfaces(record: dict, runner: Runner = run_command, inbox: dict | None = None) -> dict[str, dict]:
    """One reading per active workstream with an owner, keyed by workstream, owner, generation and request."""
    watched = [
        ws
        for ws in record["workstreams"]
        if ws["status"] in WATCHED_STATUSES and ws.get("owner_id") and ws.get("binding")
    ]
    inbox_readings = read_peer_inbox([ws for ws in watched if ws["binding"] == "peer-session"], inbox, runner)
    readings = {}
    for ws in watched:
        binding = ws["binding"]
        identity = ws.get("owner_identity") or {}
        parts = []
        if binding in HERDR_PANE_BINDINGS and identity.get("pane_id"):
            parts.append(("pane", *read_herdr_pane(identity, runner)))
        if binding == "peer-session":
            parts.append(("inbox", *inbox_readings[ws["id"]]))
        if binding == "codex-subagent":
            parts.append(("host", "host-only", "no surface outside the host: read it with wait_agent"))
        if not parts:
            parts.append(("none", "unobservable", f"{binding} owner has no recorded pane to read"))
        key = f"{ws['id']}/{ws['owner_id']}/g{ws['assignment_generation']}/{_latest_request(ws)}"
        readings[key] = {
            "workstream": ws["id"],
            "binding": binding,
            "fingerprint": "; ".join(f"{name}={fingerprint}" for name, fingerprint, _ in parts),
            "detail": "; ".join(detail for _, _, detail in parts),
        }
    return readings


def advance(baseline: dict[str, str], current: dict[str, dict]) -> list[dict]:
    """Owner activity since the baseline, updating the baseline in place.

    A surface new to the baseline starts it. An unreadable reading is no change in either
    direction: it never replaces a readable baseline, and the first readable reading after it
    becomes the baseline quietly.
    """
    moved = []
    for key, reading in current.items():
        now = reading["fingerprint"]
        before = baseline.setdefault(key, now)
        if before == now or not readable(now):
            continue
        if not readable(before):
            baseline[key] = now
            continue
        moved.append(
            {
                "workstream": reading["workstream"],
                "binding": reading["binding"],
                "before": before,
                "after": now,
                "detail": reading["detail"],
                "next": "read the bound owner through its binding; this activity is not a result",
            }
        )
    return moved
