#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Bounded supervision checkpoint for the coordinator that holds a run.

Read-only on the ledger. Each cycle it reads the run's `due` items and the recorded surface of
every active owner (`adapters/owner_surface.py`), and it exits as soon as a due item exists or
an owner surface changed (`owner-activity`), when `--max-wait` passes (a heartbeat), when the
run's claim moves to another holder or claim generation, or on SIGINT or SIGTERM. A due item
and owner activity found in the same cycle are reported together. It never sends, launches,
collects replies or writes the run record; the coordinator handles what it reports and re-arms
it. Owner activity only prompts a read of the bound owner; it is never evidence of a result.

While it runs it keeps a beacon at `runs/<run_id>.watch` naming its holder, claim generation,
pinned process identity, interval and last cycle, and every exit path rewrites the beacon as
`retired`. `coordinator_state.py turnend-check` trusts only a running beacon whose process is
still alive and cycling, so an exited or killed helper never counts as an armed wake source.
The beacon also keeps the owner surfaces last seen; the next watcher of the same holder and
claim generation starts from them, so a change made while nobody watched is reported at once.

Exit codes: 0 due items, owner activity or heartbeat (printed as JSON), 3 claim changed,
130 interrupted, 1 or 2 for ledger or state-root errors.

Usage:
    coordinator_watch.py --state-root <root> --run-id <id> --session-id <holder> \\
        --max-wait 1200 --interval 30 \\
        [--peer-inbox <peer-sessions>/scripts/peer-inbox.py --inbox-session <receiving session id>]
"""

import argparse
import json
import os
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coordinator_state as cs  # noqa: E402
import owner_surface  # noqa: E402  (adapters/, on the path through coordinator_state)
from process_identity import process_identity  # noqa: E402
from state_root import StateRootError, resolve_state_root  # noqa: E402


class _Interrupted(Exception):
    pass


def _on_signal(signum, frame):  # noqa: ARG001
    raise _Interrupted()


def _write_beacon(path: Path, beacon: dict) -> None:
    cs._atomic_write_text(path, json.dumps(beacon, indent=2, sort_keys=True) + "\n")


def _surfaces_last_seen(path: Path, session_id: str, generation: int) -> dict[str, str]:
    """The owner surfaces the previous watcher of this holder and claim generation last saw."""
    try:
        previous = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(previous, dict) or (previous.get("session_id"), previous.get("claim_generation")) != (
        session_id,
        generation,
    ):
        return {}
    seen = previous.get("owner_surfaces")
    return {k: v for k, v in seen.items() if isinstance(v, str)} if isinstance(seen, dict) else {}


def watch(
    root: Path,
    run_id: str,
    session_id: str,
    max_wait: float,
    interval: float,
    *,
    runner: owner_surface.Runner = owner_surface.run_command,
    inbox: dict | None = None,
) -> tuple[int, dict]:
    record = cs._load_snapshot(root, run_id)
    holder = record.get("claimed_by") or {}
    if holder.get("session_id") != session_id:
        return 3, {"outcome": "claim-changed", "detail": f"session {session_id!r} does not hold run {run_id}"}
    generation = holder["generation"]
    path = cs.watch_beacon_path(root, run_id)
    last_seen = _surfaces_last_seen(path, session_id, generation)
    baseline: dict[str, str] = {}
    surfaces: dict[str, dict] = {}
    beacon = {
        "session_id": session_id,
        "claim_generation": generation,
        "pid": os.getpid(),
        "process_identity": process_identity(os.getpid()),
        "interval": max(1, int(interval)),
        "state": "running",
        "started_at": cs._now_iso(),
        "last_cycle_at": cs._now_iso(),
        "owner_surfaces": last_seen,
    }
    _write_beacon(path, beacon)
    outcome: tuple[int, dict] = (130, {"outcome": "interrupted"})
    deadline = time.monotonic() + max_wait
    try:
        while True:
            record = cs._load_snapshot(root, run_id)
            current = record.get("claimed_by") or {}
            if (current.get("session_id"), current.get("generation")) != (session_id, generation):
                outcome = (3, {"outcome": "claim-changed", "claimed_by": current})
                break
            items = cs.due_items(root, record)
            # Stamp the cycle before the owner probes too, so slow probes never make a live watcher look stale.
            beacon["last_cycle_at"] = cs._now_iso()
            _write_beacon(path, beacon)
            surfaces = owner_surface.read_owner_surfaces(record, runner=runner, inbox=inbox)
            for key in surfaces.keys() & last_seen.keys():
                baseline.setdefault(key, last_seen[key])
            activity = owner_surface.advance(baseline, surfaces)
            beacon["last_cycle_at"] = cs._now_iso()
            beacon["owner_surfaces"] = {
                key: reading["fingerprint"] if owner_surface.readable(reading["fingerprint"]) else baseline[key]
                for key, reading in surfaces.items()
            }
            _write_beacon(path, beacon)
            if items or activity:
                kind = "due" if items else "owner-activity"
                outcome = (0, {"outcome": kind, "items": items, "owner_activity": activity})
                break
            if time.monotonic() >= deadline:
                outcome = (0, {"outcome": "heartbeat", "items": [], "owner_activity": []})
                break
            time.sleep(min(interval, max(0.0, deadline - time.monotonic())))
    except _Interrupted:
        outcome = (130, {"outcome": "interrupted"})
    finally:
        beacon.update(state="retired", retired_at=cs._now_iso(), exit_reason=outcome[1]["outcome"])
        _write_beacon(path, beacon)
    outcome[1]["owner_surfaces"] = {reading["workstream"]: reading["detail"] for reading in surfaces.values()}
    return outcome


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--state-root", default=None)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--session-id", required=True)
    parser.add_argument("--max-wait", type=float, required=True, help="seconds before a heartbeat exit")
    parser.add_argument("--interval", type=float, default=30.0, help="seconds between checks")
    parser.add_argument("--peer-inbox", default=None, help="the Peer Sessions peer-inbox.py, to poll peer owners")
    parser.add_argument("--inbox-session", default=None, help="with --peer-inbox: the session that receives replies")
    args = parser.parse_args(argv)
    if bool(args.peer_inbox) != bool(args.inbox_session):
        parser.error("--peer-inbox and --inbox-session go together")
    inbox = {"script": args.peer_inbox, "session": args.inbox_session} if args.peer_inbox else None
    previous = {sig: signal.signal(sig, _on_signal) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        root = resolve_state_root(args.state_root)
        code, report = watch(root, args.run_id, args.session_id, args.max_wait, args.interval, inbox=inbox)
    except StateRootError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except cs.CoordinatorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    print(json.dumps({"run_id": args.run_id, **report}, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
