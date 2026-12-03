"""Owner surfaces the watcher polls between ledger checks: read-only, per binding, and only ever a
prompt to read the bound owner, never evidence of a result."""

import json
import unittest

import _guard  # noqa: F401  (must load first: it installs the real-state guard)
import owner_surface

PANE = {"pane_id": "wT:p2", "terminal_id": "term_first", "workspace_id": "wT"}
INBOX = {"script": "/fixture/peer-sessions/scripts/peer-inbox.py", "session": "coordinator-session"}


class FakeSurfaces:
    """Answers the read-only commands the probes run, and records every call."""

    def __init__(self):
        self.panes: dict[str, dict] = {}
        self.texts: dict[str, str] = {}
        self.replies: list[dict] = []
        self.calls: list[list[str]] = []

    def __call__(self, argv: list[str], timeout: float) -> tuple[int, str]:
        self.calls.append(list(argv))
        if argv[1:3] == ["pane", "get"]:
            pane = self.panes.get(argv[3])
            if pane is None:
                return 1, "error: pane not found"
            return 0, json.dumps({"id": "cli:pane:get", "result": {"pane": pane}})
        if argv[1:3] == ["pane", "read"]:
            return 0, self.texts.get(argv[3], "")
        if argv[1] == INBOX["script"]:
            payload = {"sessionId": INBOX["session"], "messages": self.replies, "correlation": {"matched": 0}}
            return (0 if self.replies else 1), json.dumps(payload)
        raise AssertionError(f"unexpected command {argv}")

    def pane(self, status: str, terminal: str = "term_first") -> None:
        self.panes[PANE["pane_id"]] = {"pane_id": PANE["pane_id"], "terminal_id": terminal, "agent_status": status}


def ws(binding: str = "herdr-codex", identity: dict | None = None, status: str = "working", **extra) -> dict:
    return {
        "id": "ws-1",
        "status": status,
        "binding": binding,
        "owner_id": "worker-1",
        "owner_identity": PANE if identity is None else identity,
        "assignment_generation": 1,
        "requests": [
            {"request_id": "req-0", "generation": 0, "issued_at": "2026-01-01T09:00:00+00:00"},
            {"request_id": "req-1", "generation": 1, "issued_at": "2026-01-01T10:00:00+00:00"},
            {"request_id": "req-2", "generation": 1, "issued_at": "2026-01-01T11:00:00+00:00"},
        ],
        **extra,
    }


def read(fake: FakeSurfaces, *workstreams: dict, inbox: dict | None = None) -> dict:
    return owner_surface.read_owner_surfaces({"workstreams": list(workstreams)}, runner=fake, inbox=inbox)


def fingerprint(fake: FakeSurfaces, *workstreams: dict, inbox: dict | None = None) -> str:
    (reading,) = read(fake, *workstreams, inbox=inbox).values()
    return reading["fingerprint"]


class HerdrPaneTests(unittest.TestCase):
    def test_a_working_owner_reads_its_state_only_and_ignores_scrolling_text(self):
        fake = FakeSurfaces()
        fake.pane("working")
        fake.texts[PANE["pane_id"]] = "Working (1m 02s)"
        first = fingerprint(fake, ws())
        fake.texts[PANE["pane_id"]] = "Working (1m 32s)"
        self.assertEqual(fingerprint(fake, ws()), first)
        self.assertEqual([c[1:3] for c in fake.calls], [["pane", "get"], ["pane", "get"]])

    def test_an_owner_going_idle_changes_its_surface(self):
        fake = FakeSurfaces()
        fake.pane("working")
        working = fingerprint(fake, ws())
        fake.pane("idle")
        self.assertNotEqual(fingerprint(fake, ws()), working)

    def test_new_text_in_an_idle_pane_changes_its_surface(self):
        fake = FakeSurfaces()
        fake.pane("idle")
        fake.texts[PANE["pane_id"]] = "worker-1 blocked req-1 g1 a1: need the token\n> "
        before = fingerprint(fake, ws())
        fake.texts[PANE["pane_id"]] = "worker-1 blocked req-1 g1 a1: need the token\n> run it\n"
        self.assertNotEqual(fingerprint(fake, ws()), before)
        self.assertIn(["pane", "read"], [c[1:3] for c in fake.calls])

    def test_a_reoccupied_or_unreadable_pane_is_reported_and_never_trusted(self):
        fake = FakeSurfaces()
        fake.pane("idle", terminal="term_other")
        reading = next(iter(read(fake, ws()).values()))
        self.assertIn("reoccupied", reading["fingerprint"])
        fake.panes.clear()
        reading = next(iter(read(fake, ws()).values()))
        self.assertIn("unreadable", reading["fingerprint"])
        self.assertIn("exit 1", reading["detail"])

    def test_a_malformed_identity_or_pane_record_is_unreadable_and_never_crashes(self):
        fake = FakeSurfaces()
        self.assertIn("unreadable", fingerprint(fake, ws(identity={"pane_id": 5})))
        self.assertIn("unreadable", fingerprint(fake, ws(identity={"pane_id": "--help"})))
        self.assertEqual(fake.calls, [])
        fake.panes[PANE["pane_id"]] = "not a pane"  # type: ignore[assignment]
        self.assertIn("unreadable", fingerprint(fake, ws()))
        code, out = owner_surface.run_command(["echo", 5], 5)  # type: ignore[list-item]
        self.assertEqual(code, 127, out)

    def test_an_owner_without_a_recorded_pane_is_unobservable_and_runs_nothing(self):
        fake = FakeSurfaces()
        self.assertIn("unobservable", fingerprint(fake, ws(identity={})))
        self.assertEqual(fake.calls, [])


PEER = {"session_id": "s-1", "address": "worker-1"}


def reply(msg_id: str, sender: str = "worker-1", at: str = "2026-01-01T10:30:00Z") -> dict:
    return {"msgId": msg_id, "from": sender, "timestamp": at, "body": f"{sender} ack req-2 g1 a1"}


class PeerSessionTests(unittest.TestCase):
    def test_a_new_verified_reply_from_the_owner_changes_the_surface(self):
        fake = FakeSurfaces()
        owner = ws("peer-session", identity=PEER)
        before = fingerprint(fake, owner, inbox=INBOX)
        fake.replies += [reply("m-0", at="2026-01-01T09:30:00Z"), reply("m-x", sender="someone-else")]
        self.assertEqual(fingerprint(fake, owner, inbox=INBOX), before)
        fake.replies.append(reply("m-1"))
        self.assertNotEqual(fingerprint(fake, owner, inbox=INBOX), before)
        argv = fake.calls[-1]
        self.assertEqual(argv[argv.index("--session-id") + 1], INBOX["session"])
        self.assertEqual(argv[argv.index("--since") + 1], "2026-01-01T10:00:00+00:00")

    def test_one_inbox_read_serves_every_peer_owner_in_a_cycle(self):
        fake = FakeSurfaces()
        other = {**ws("peer-session", identity={"session_id": "s-2", "address": "worker-2"}), "id": "ws-2"}
        read(fake, ws("peer-session", identity=PEER), other, inbox=INBOX)
        self.assertEqual(len(fake.calls), 1)

    def test_without_an_inbox_or_an_address_the_surface_is_unpolled_and_says_why(self):
        fake = FakeSurfaces()
        reading = next(iter(read(fake, ws("peer-session", identity=PEER)).values()))
        self.assertIn("unpolled", reading["fingerprint"])
        self.assertIn("--peer-inbox", reading["detail"])
        reading = next(iter(read(fake, ws("peer-session", identity={"session_id": "s-1"}), inbox=INBOX).values()))
        self.assertIn("unpolled", reading["fingerprint"])
        self.assertIn("address", reading["detail"])
        self.assertEqual(fake.calls, [])

    def test_a_malformed_inbox_answer_is_unreadable(self):
        fake = FakeSurfaces()
        fake.replies = "not a list"  # type: ignore[assignment]
        self.assertIn("unreadable", fingerprint(fake, ws("peer-session", identity=PEER), inbox=INBOX))

    def test_a_peer_owner_placed_in_herdr_also_reads_its_pane(self):
        fake = FakeSurfaces()
        fake.pane("working")
        owner = ws("peer-session", identity={**PEER, **PANE})
        before = fingerprint(fake, owner, inbox=INBOX)
        fake.pane("idle")
        self.assertNotEqual(fingerprint(fake, owner, inbox=INBOX), before)


class CoverageTests(unittest.TestCase):
    def test_a_native_collaborator_is_read_by_the_host_and_runs_nothing(self):
        fake = FakeSurfaces()
        reading = next(iter(read(fake, ws("codex-subagent", identity={"agent_id": "a-1"})).values()))
        self.assertIn("wait_agent", reading["detail"])
        self.assertEqual(fake.calls, [])

    def test_only_active_workstreams_with_an_owner_are_read(self):
        fake = FakeSurfaces()
        fake.pane("idle")
        surfaces = read(fake, ws(status="queued"), ws(status="completed"), ws(owner_id=None))
        self.assertEqual(surfaces, {})

    def test_activity_names_only_a_known_surface_whose_fingerprint_moved(self):
        fake = FakeSurfaces()
        fake.pane("working")
        baseline: dict = {}
        self.assertEqual(owner_surface.advance(baseline, read(fake, ws())), [])
        self.assertEqual(owner_surface.advance(baseline, read(fake, ws())), [])
        fake.pane("idle")
        (change,) = owner_surface.advance(baseline, read(fake, ws()))
        self.assertEqual((change["workstream"], change["binding"]), ("ws-1", "herdr-codex"))
        self.assertNotEqual(change["before"], change["after"])

    def test_a_probe_failure_is_no_activity_in_either_direction(self):
        fake = FakeSurfaces()
        fake.pane("working")
        baseline: dict = {}
        owner_surface.advance(baseline, read(fake, ws()))
        fake.panes.clear()
        self.assertEqual(owner_surface.advance(baseline, read(fake, ws())), [])
        fake.pane("working")
        self.assertEqual(owner_surface.advance(baseline, read(fake, ws())), [])
        fresh: dict = {}
        fake.panes.clear()
        owner_surface.advance(fresh, read(fake, ws()))
        fake.pane("idle")
        self.assertEqual(owner_surface.advance(fresh, read(fake, ws())), [])
        self.assertEqual(owner_surface.advance(fresh, read(fake, ws())), [])

    def test_a_new_request_starts_a_fresh_baseline(self):
        fake = FakeSurfaces()
        fake.pane("idle")
        baseline: dict = {}
        owner_surface.advance(baseline, read(fake, ws()))
        fake.pane("working")
        owner = ws()
        owner["requests"].append({"request_id": "req-3", "generation": 1, "issued_at": "2026-01-01T12:00:00+00:00"})
        self.assertEqual(owner_surface.advance(baseline, read(fake, owner)), [])


if __name__ == "__main__":
    unittest.main()
