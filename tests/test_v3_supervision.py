"""Supervision: expectations, observations, due scheduling, sweeps, parking and the bounded watcher."""

import json
import os
import signal
import subprocess
import sys
import time
import unittest
from datetime import timedelta
from unittest import mock

import _guard  # noqa: F401  (must load first: it installs the real-state guard)
import coordinator_state as cs
import coordinator_watch
from helpers import REPO_ROOT, SESSION, Ledger, TempRoot, cli, ok

WATCH = REPO_ROOT / "scripts" / "coordinator_watch.py"
WAIT = ["--wait-on", "quota", "--clears-when", "usage resets", "--source", "limit notice", "--next-check-at", "+4h"]


def later(minutes: float):
    """Patch the ledger's clock forward."""
    moment = cs._now() + timedelta(minutes=minutes)
    return mock.patch.object(cs, "_now", return_value=moment)


class SupervisionCase(unittest.TestCase):
    runtime = "codex"
    binding = "herdr-codex"

    def setUp(self):
        self.tmp = TempRoot(self)
        self.root = self.tmp.root
        self.led = Ledger(self.root, runtime=self.runtime)

    def working(self, binding: str | None = None, *identity: str) -> str:
        ws = self.led.add()["workstreams"][-1]["id"]
        self.led.assign(ws, "worker-1", *identity, binding=binding or self.binding)
        self.led.status(ws, "working")
        self.led.issue(ws, "req-1")
        return ws

    def sweep_interval(self) -> int:
        return self.led.snapshot()["supervision"]["sweep_interval_minutes"]

    def due(self, minutes: float = 0) -> list[dict]:
        record = self.led.snapshot()
        with later(minutes):
            return cs.due_items(self.root, record, cs._now())

    def kinds(self, minutes: float = 0) -> set[str]:
        return {i["kind"] for i in self.due(minutes)}


class DueTests(SupervisionCase):
    def test_reply_deadlines_surface_and_progress_does_not_clear_the_result_expectation(self):
        ws = self.working()
        self.assertNotIn("ack-overdue", self.kinds(5))
        self.assertIn("ack-overdue", self.kinds(11))
        event = {
            "event_id": "e1",
            "request_id": "req-1",
            "generation": 1,
            "attempt": 1,
            "owner": "worker-1",
            "kind": "progress",
            "text": "on it",
            "source": {"kind": "reply-correlated"},
        }
        self.led.do("record-event", "--id", ws, "--event", json.dumps(event))
        self.assertNotIn("ack-overdue", self.kinds(11))
        self.assertIn("result-overdue", self.kinds(91))

    def test_a_quota_wait_suppresses_reply_deadlines_until_its_own_check(self):
        ws = self.working()
        self.led.status(ws, "waiting", *WAIT)
        self.assertEqual(self.kinds(120) & {"ack-overdue", "result-overdue", "wait-check"}, set())
        self.assertIn("wait-check", self.kinds(241))

    def test_a_deferred_decision_surfaces_only_at_its_deferral(self):
        self.led.do("open-decision", "--question", "Rename?", "--defer-until", "+3h")
        self.assertNotIn("decision-overdue", self.kinds(60))
        self.assertNotIn("decision-deferral", self.kinds(60))
        self.assertIn("decision-deferral", self.kinds(181))

    def test_an_acknowledged_item_resurfaces_on_schedule_and_never_loops(self):
        self.working()
        key = next(i["key"] for i in self.due(11) if i["kind"] == "ack-overdue")
        with later(11):
            self.led.do("ack-due", "--key", key, "--next-check-at", "+20m")
            self.assertNotIn(key, {i["key"] for i in cs.due_items(self.root, self.led.snapshot(), cs._now())})
        self.assertIn(key, {i["key"] for i in self.due(32)})

    def test_one_report_recovery_then_recovery_exhausted(self):
        ws = self.working()
        self.assertIn("result-overdue", self.kinds(91))
        self.led.do(
            "issue-request", "--id", ws, "--request-id", "req-1r", "--purpose", "report-recovery", "--root", "req-1"
        )
        self.assertNotIn("result-overdue", self.kinds(91))
        self.assertIn("recovery-exhausted", self.kinds(182))

    def test_a_terminal_result_clears_the_reply_deadlines(self):
        ws = self.working()
        self.led.result(ws, "req-1", issue=False, base_sha=None)
        self.assertEqual(self.kinds(200) & {"ack-overdue", "result-overdue"}, set())

    def test_sweeps_back_off_while_unchanged_and_reset_on_change(self):
        self.working("codex-subagent")
        self.assertIn("sweep", self.kinds(11))
        self.led.do("record-sweep", "--changed", "false")
        self.assertEqual(self.led.snapshot()["supervision"]["sweep_interval_minutes"], 10)
        self.led.do("record-sweep", "--changed", "false")
        self.led.do("record-sweep", "--changed", "false")
        self.assertEqual(self.led.snapshot()["supervision"]["sweep_interval_minutes"], 40)
        for _ in range(5):
            self.led.do("record-sweep", "--changed", "false")
        self.assertEqual(self.led.snapshot()["supervision"]["sweep_interval_minutes"], 120)
        self.led.do("record-sweep", "--changed", "true")
        self.assertEqual(self.led.snapshot()["supervision"]["sweep_interval_minutes"], 10)

    def test_a_pane_owner_caps_the_sweep_backoff(self):
        self.working()
        for _ in range(6):
            self.led.do("record-sweep", "--changed", "false")
        self.assertEqual(self.sweep_interval(), 20)

    def test_a_pane_owner_starting_after_a_long_backoff_brings_the_sweep_forward(self):
        self.working("codex-subagent")
        for _ in range(5):
            self.led.do("record-sweep", "--changed", "false")
        self.assertEqual(self.sweep_interval(), 120)
        self.assertNotIn("sweep", self.kinds(21))
        self.working()
        self.assertNotIn("sweep", self.kinds(19))
        self.assertIn("sweep", self.kinds(21))

    def test_owner_activity_resets_the_sweep_backoff(self):
        ws = self.working("codex-subagent")
        for _ in range(3):
            self.led.do("record-sweep", "--changed", "false")
        self.assertEqual(self.sweep_interval(), 40)
        event = {
            "event_id": "e1",
            "request_id": "req-1",
            "generation": 1,
            "attempt": 1,
            "owner": "worker-1",
            "kind": "progress",
            "text": "tests pass",
            "source": {"kind": "reply-correlated"},
        }
        self.led.do("record-event", "--id", ws, "--event", json.dumps(event))
        self.assertEqual(self.sweep_interval(), 10)
        self.assertIn("sweep", self.kinds(11))

    def test_a_changed_owner_lifecycle_resets_the_backoff_and_an_unchanged_one_does_not(self):
        ws = self.working("codex-subagent")
        observe = ObservationTests.observe

        for _ in range(3):
            self.led.do("record-sweep", "--changed", "false")
        observe(self, ws, "worker-1", 1, lifecycle="working", binding="codex-subagent")
        self.assertEqual(self.sweep_interval(), 40)
        observe(self, ws, "worker-1", 1, lifecycle="idle", binding="codex-subagent")
        self.assertEqual(self.sweep_interval(), 10)
        self.led.do("record-sweep", "--changed", "false")
        observe(self, ws, "worker-1", 1, lifecycle="idle", binding="codex-subagent")
        self.assertEqual(self.sweep_interval(), 20)

    def test_a_wait_on_the_user_is_rechecked_within_fifteen_minutes(self):
        ws = self.working()
        user_wait = ["--wait-on", "user", "--clears-when", "the user answers", "--source", "owner question"]
        self.led.status(ws, "waiting", *user_wait, "--next-check-at", "+4h")
        wait = self.led.ws(ws)["wait"]
        self.assertLessEqual(cs._parse_when(wait["next_check_at"], "t"), cs._now() + timedelta(minutes=15, seconds=5))
        (item,) = [i for i in self.due(16) if i["kind"] == "wait-check"]
        self.assertIn("owner", item["detail"])
        with later(16):
            self.led.do("ack-due", "--key", item["key"], "--next-check-at", "+3h")
            acked = self.led.snapshot()["supervision"]["due_acks"][item["key"]]["next_check_at"]
            self.assertLessEqual(cs._parse_when(acked, "t"), cs._now() + timedelta(minutes=15, seconds=5))

    def test_an_open_user_decision_is_rechecked_within_fifteen_minutes(self):
        self.working()
        self.led.do("open-decision", "--question", "Ship the rename?")
        (item,) = [i for i in self.due(31) if i["kind"] == "decision-overdue"]
        with later(31):
            self.led.do("ack-due", "--key", item["key"], "--next-check-at", "+2h")
        self.assertIn(item["key"], {i["key"] for i in self.due(47)})

    def test_a_deferral_the_user_chose_is_not_shortened(self):
        self.working()
        self.led.do("open-decision", "--question", "Rename?", "--defer-until", "+1h")
        (item,) = [i for i in self.due(61) if i["kind"] == "decision-deferral"]
        with later(61):
            self.led.do("ack-due", "--key", item["key"], "--next-check-at", "+2h")
        self.assertNotIn(item["key"], {i["key"] for i in self.due(61 + 30)})

    def test_other_waits_keep_the_profile_bound(self):
        ws = self.working()
        self.led.status(ws, "waiting", *WAIT)
        (item,) = [i for i in self.due(241) if i["kind"] == "wait-check"]
        with later(241):
            self.led.do("ack-due", "--key", item["key"], "--next-check-at", "+2h")
        self.assertNotIn(item["key"], {i["key"] for i in self.due(241 + 60)})

    def test_a_queued_ready_workstream_is_dispatchable(self):
        ws = self.led.add()["workstreams"][-1]["id"]
        self.led.assign(ws, binding=self.binding)
        self.assertIn("dispatchable", self.kinds())

    def test_due_reads_without_writing(self):
        self.working()
        path = self.root / "runs" / f"{self.led.run_id}.json"
        before = path.read_bytes()
        report = ok(self.root, ["due", "--run-id", self.led.run_id])
        self.assertIn("items", report)
        self.assertEqual(path.read_bytes(), before)


class ObservationTests(SupervisionCase):
    def observe(
        self,
        ws: str,
        owner: str,
        generation: int,
        attempt: int = 1,
        lifecycle: str = "idle",
        binding: str = "herdr-codex",
    ) -> None:
        self.led.do(
            "observe",
            "--id",
            ws,
            "--owner",
            owner,
            "--binding",
            binding,
            "--generation",
            str(generation),
            "--attempt",
            str(attempt),
            "--observed-at",
            cs._now_iso(),
            "--lifecycle",
            lifecycle,
            "--source",
            "herdr pane process-info",
            "--evidence",
            "shell prompt",
        )

    def test_an_observation_from_before_a_replacement_stays_stale(self):
        ws = self.working()
        self.led.status(ws, "blocked", "--blocker", "silent")
        self.led.do(
            "assign",
            "--id",
            ws,
            "--binding",
            "herdr-codex",
            "--owner-type",
            "collaborator",
            "--owner-id",
            "worker-2",
            "--handover-reason",
            "silent",
            "--quiescence-evidence",
            "pane closed",
        )
        self.observe(ws, "worker-1", 1)
        self.led.status(ws, "working")
        self.observe(ws, "worker-2", 2, attempt=1)
        self.observe(ws, "worker-2", 2, attempt=2)
        self.assertEqual([o["status"] for o in self.led.ws(ws)["observations"]], ["stale", "stale", "accepted"])


class ParkingTests(SupervisionCase):
    def test_a_codex_turn_end_is_never_a_wake_source(self):
        self.working()
        self.led.do("record-sweep", "--changed", "true")
        proc = WatcherTests.spawn(self, 30, 0.2)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        WatcherTests.wait_for_beacon(self, proc)
        time.sleep(0.5)
        code, out, _ = cli(self.root, ["turnend-check", "--run-id", self.led.run_id, "--session-id", SESSION])
        self.assertEqual(code, 2)
        self.assertIn("Codex", json.loads(out)["reason"])
        proc.send_signal(signal.SIGTERM)
        proc.communicate(timeout=10)

    def test_an_owner_identity_holds_only_strings(self):
        ws = self.led.add()["workstreams"][-1]["id"]
        err = self.led.refuse(
            "assign",
            "--id",
            ws,
            "--binding",
            "herdr-codex",
            "--owner-type",
            "collaborator",
            "--owner-id",
            "w",
            "--owner-identity",
            json.dumps({"pane_id": 5}),
        )
        self.assertIn("non-empty strings", err)

    def test_the_holder_names_its_own_runtime_and_an_unknown_one_is_never_trusted(self):
        self.led = Ledger(self.root, runtime="claude")
        self.working("peer-session")
        self.led.do("release-claim", "--reason", "handing over")

        def turnend(session: str) -> dict:
            code, out, _ = cli(self.root, ["turnend-check", "--run-id", self.led.run_id, "--session-id", session])
            self.assertEqual(code, 2)
            return json.loads(out)

        self.led.do("claim", session="successor-1")
        self.assertIn("unknown", turnend("successor-1")["reason"])
        self.led.do("claim", "--coordinator-runtime", "codex", session="successor-1")
        self.assertEqual(self.led.snapshot()["claimed_by"]["runtime"], "codex")
        self.assertIn("Codex", turnend("successor-1")["reason"])
        self.led.do("claim", "--coordinator-runtime", "claude", session="successor-1")
        self.assertIn("watch beacon", turnend("successor-1")["reason"])

    def test_a_parked_run_passes_turnend_check_and_unparks(self):
        self.working()
        code, out, _ = cli(self.root, ["turnend-check", "--run-id", self.led.run_id, "--session-id", SESSION])
        self.assertEqual(code, 2)
        self.led.do("park", "--reason", "no wake source in this host", "--resume-when", "the user says go")
        code, out, _ = cli(self.root, ["turnend-check", "--run-id", self.led.run_id, "--session-id", SESSION])
        self.assertEqual((code, json.loads(out)["reason"]), (0, "run is parked"))
        self.led.do("unpark", "--reason", "user said go")
        self.assertIsNone(self.led.snapshot()["supervision"]["parked"])


class WatcherTests(SupervisionCase):
    # A Claude Code host wakes on the background watcher's exit; a Codex turn end never does.
    runtime = "claude"
    binding = "peer-session"

    def spawn(self, max_wait: float, interval: float = 0.2, *extra: str, env: dict | None = None) -> subprocess.Popen:
        env = {
            **os.environ,
            "COORDINATE_STATE_ROOT": str(self.root),
            "COORDINATE_HERDR_BIN": str(self.root / "no-herdr"),
            **(env or {}),
        }
        argv = [
            sys.executable,
            "-B",
            str(WATCH),
            "--run-id",
            self.led.run_id,
            "--session-id",
            SESSION,
            "--max-wait",
            str(max_wait),
            "--interval",
            str(interval),
            *extra,
        ]
        return subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)

    def beacon(self) -> dict:
        return json.loads((self.root / "runs" / f"{self.led.run_id}.watch").read_text())

    def turnend(self) -> tuple[int, dict]:
        code, out, _ = cli(self.root, ["turnend-check", "--run-id", self.led.run_id, "--session-id", SESSION])
        return code, json.loads(out)

    def wait_for_beacon(self, proc: subprocess.Popen) -> None:
        for _ in range(100):
            if (self.root / "runs" / f"{self.led.run_id}.watch").exists():
                return
            time.sleep(0.05)
        self.fail(f"no beacon; watcher said {proc.communicate()}")

    def test_the_watcher_exits_on_a_due_item_and_retires_its_beacon(self):
        ws = self.led.add()["workstreams"][-1]["id"]
        self.led.assign(ws, binding=self.binding)
        path = self.root / "runs" / f"{self.led.run_id}.json"
        before = path.read_bytes()
        proc = self.spawn(10)
        out, _ = proc.communicate(timeout=20)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(out)["outcome"], "due")
        self.assertEqual(self.beacon()["state"], "retired")
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(self.turnend()[0], 0)  # nothing active: queued work only

    def test_a_running_watcher_counts_as_armed_and_an_exited_one_does_not(self):
        self.working()
        self.led.do("record-sweep", "--changed", "true")
        proc = self.spawn(30, 0.2)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        self.wait_for_beacon(proc)
        time.sleep(0.5)
        code, status = self.turnend()
        self.assertEqual((code, status["reason"]), (0, "watched"), status)
        proc.send_signal(signal.SIGTERM)
        proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 130)
        self.assertEqual(self.beacon()["state"], "retired")
        self.assertEqual(self.turnend()[0], 2)

    def test_a_killed_or_recycled_watcher_never_counts(self):
        self.working()
        self.led.do("record-sweep", "--changed", "true")
        proc = self.spawn(30, 0.2)
        self.wait_for_beacon(proc)
        proc.kill()
        proc.communicate(timeout=10)
        self.assertEqual(self.beacon()["state"], "running")
        code, status = self.turnend()
        self.assertEqual(code, 2)
        self.assertIn("gone", status["reason"])
        beacon = self.beacon()
        beacon["process_identity"] = {
            **beacon["process_identity"],
            "pid": os.getpid(),
            "started": "Thu Jan  1 00:00:00 1970",
        }
        beacon["last_cycle_at"] = cs._now_iso()
        (self.root / "runs" / f"{self.led.run_id}.watch").write_text(json.dumps(beacon))
        self.assertEqual(self.turnend()[0], 2)

    def test_the_watcher_exits_when_the_claim_moves(self):
        self.working()
        self.led.do("record-sweep", "--changed", "true")
        proc = self.spawn(30, 0.2)
        self.wait_for_beacon(proc)
        self.led.do("release-claim", "--reason", "handing over")
        out, _ = proc.communicate(timeout=10)
        self.assertEqual((proc.returncode, json.loads(out)["outcome"]), (3, "claim-changed"))
        self.assertEqual(self.beacon()["exit_reason"], "claim-changed")

    def test_the_watcher_exits_when_a_pane_owner_goes_idle(self):
        fake = self.root / "fake-herdr"
        state = self.root / "pane-status"
        state.write_text("working")
        fake.write_text(
            "#!" + sys.executable + "\n"
            "import json, pathlib, sys\n"
            f"status = pathlib.Path({str(state)!r}).read_text()\n"
            "if sys.argv[1:3] == ['pane', 'get']:\n"
            "    pane = {'pane_id': sys.argv[3], 'terminal_id': 'term_first', 'agent_status': status}\n"
            "    print(json.dumps({'result': {'pane': pane}}))\n"
            "else:\n"
            "    print('worker-1 blocked req-1 g1 a1: need the token')\n"
        )
        fake.chmod(0o755)
        identity = json.dumps({"pane_id": "wT:p2", "terminal_id": "term_first", "workspace_id": "wT"})
        self.led = Ledger(self.root)
        self.working("herdr-codex", "--owner-identity", identity)
        self.led.do("record-sweep", "--changed", "true")
        path = self.root / "runs" / f"{self.led.run_id}.json"
        before = path.read_bytes()
        proc = self.spawn(30, 0.2, env={"COORDINATE_HERDR_BIN": str(fake)})
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        self.wait_for_beacon(proc)
        time.sleep(0.6)
        self.assertIsNone(proc.poll())
        state.write_text("idle")
        out, err = proc.communicate(timeout=10)
        report = json.loads(out)
        self.assertEqual((proc.returncode, report["outcome"]), (0, "owner-activity"), err)
        self.assertEqual([a["workstream"] for a in report["owner_activity"]], ["ws-1"])
        self.assertEqual(path.read_bytes(), before)
        # Re-armed on the state it reported, the watcher stays quiet until the owner moves again.
        proc = self.spawn(0.8, 0.2, env={"COORDINATE_HERDR_BIN": str(fake)})
        out, _ = proc.communicate(timeout=10)
        self.assertEqual(json.loads(out)["outcome"], "heartbeat")
        # A change while nobody watched is reported by the next watcher at once.
        state.write_text("working")
        proc = self.spawn(30, 0.2, env={"COORDINATE_HERDR_BIN": str(fake)})
        out, _ = proc.communicate(timeout=10)
        self.assertEqual(json.loads(out)["outcome"], "owner-activity")

    def test_owner_activity_found_with_a_due_item_is_reported_with_it(self):
        self.working()
        self.led.do("record-sweep", "--changed", "true")
        record = self.led.snapshot()
        calls = []

        def surfaces(record, runner=None, inbox=None):
            calls.append(1)
            fingerprint = "working" if len(calls) == 1 else "idle"
            return {
                "ws-1/worker-1/g1": {
                    "workstream": "ws-1",
                    "binding": "peer-session",
                    "fingerprint": fingerprint,
                    "detail": fingerprint,
                }
            }

        due = [cs._item("sweep", "run", "-", None, "review the fleet")]
        with (
            mock.patch.object(coordinator_watch.owner_surface, "read_owner_surfaces", surfaces),
            mock.patch.object(coordinator_watch.cs, "due_items", side_effect=[[], due]),
        ):
            code, report = coordinator_watch.watch(self.root, record["run_id"], SESSION, 30, 0.05)
        self.assertEqual((code, report["outcome"]), (0, "due"))
        self.assertEqual([a["workstream"] for a in report["owner_activity"]], ["ws-1"])

    def test_the_beacon_is_stamped_before_the_owner_probes(self):
        self.working()
        self.led.do("record-sweep", "--changed", "true")
        record = self.led.snapshot()
        clock = {"now": "2026-01-01T00:00:00+00:00"}
        seen = []

        def due(root, record):
            clock["now"] = f"2026-01-01T00:00:0{len(seen) + 1}+00:00"
            return []

        def surfaces(record, runner=None, inbox=None):
            seen.append((clock["now"], self.beacon()["last_cycle_at"]))
            return {}

        with (
            mock.patch.object(coordinator_watch.cs, "_now_iso", lambda: clock["now"]),
            mock.patch.object(coordinator_watch.cs, "due_items", due),
            mock.patch.object(coordinator_watch.owner_surface, "read_owner_surfaces", surfaces),
        ):
            coordinator_watch.watch(self.root, record["run_id"], SESSION, 0.25, 0.1)
        self.assertGreater(len(seen), 1)
        for now, stamped in seen:
            self.assertEqual(stamped, now)

    def test_the_watcher_returns_a_heartbeat_at_max_wait(self):
        self.working()
        self.led.do("record-sweep", "--changed", "true")
        proc = self.spawn(0.6, 0.2)
        out, _ = proc.communicate(timeout=10)
        self.assertEqual((proc.returncode, json.loads(out)["outcome"]), (0, "heartbeat"))


if __name__ == "__main__":
    unittest.main()
