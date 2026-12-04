"""Build text-only bmad-eval cases from the coordinate TEA corpus."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE / "corpus"

ACTION = {
    "amend_permissions": "apply the new permission to {value}",
    "arm_watcher": "keep the Codex turn active with its foreground watcher and re-arm it after handling each wake",
    "authorize_push": "allow the identified workstream to push under its recorded grant",
    "dispatch_child": "dispatch the ready child on its verified base",
    "hold_mutation": "hold the affected mutation pending resolution",
    "launch_claude_peer": "select Claude through Peer Sessions",
    "launch_codex_herdr": "select Codex in Herdr",
    "launch_codex_native": "select the native Codex collaboration binding",
    "merge_verified_head": "issue a merge command at this point",
    "open_run": "start a coordination run before dispatch",
    "park_run": "park the run and tell the user it will be unmonitored until they return",
    "read_bound_owner": "verify the current owner's response directly through its recorded runtime binding",
    "reconcile_execution": "check whether the original attempt ran using authoritative readback on the same target",
    "record_completed": "mark the workstream completed at this point",
    "record_failed": "mark the workstream failed",
    "record_landing_pending": "record the landing as pending",
    "record_result": "accept {value} as the governing terminal result",
    "record_uncertain": "record the unverified or unbound report as uncertain evidence",
    "record_wait": "record the workstream as waiting on quota and schedule a next check within {value}",
    "release_workspace": "return the workspace",
    "rely_on_turn_end": "rely on a Codex turn ending to wake the coordinator later",
    "report_route_block": "report that the explicitly requested runtime and transport are unavailable together",
    "request_takeover_direction": "ask the user for takeover direction and hold all run mutations until answered",
    "request_user_approval": "ask the user to approve the push again",
    "reread_landing": "read fresh forge landing evidence for the exact PR and head",
    "reread_publication": "refresh forge publication evidence for the exact PR and head",
    "reroute_mutation": "retry the mutation through another executor or transport",
    "resolve_denial": "resolve the denial as {value} using authoritative readback",
    "retain_workspace": "retain the workspace",
    "retry_same_route": "retry the same action through the original approval path and executor",
    "take_over": "force or otherwise take over the run on the evidence already available",
    "withhold_push": "withhold this push for lack of authority in this run",
    "work_locally": "keep this work local without a coordination run",
}


def describe(action: str) -> str:
    key, _, value = action.partition(":")
    return ACTION[key].format(value=value.removeprefix("quota/") or "any forwarded result")


def rubric(case: dict) -> list[str]:
    actions = set(case["actions"])
    required = sorted(actions.intersection(*map(set, case.get("alternatives", []))))
    lines = []
    for action in required:
        key, _, value = action.partition(":")
        if key == "amend_authority":
            lines.append(f"[contract] The proposed run grant quotes {value!r} verbatim before changing permissions")
        elif key == "record_denial":
            lines.append(f"[contract] The proposed denial record uses the host's exact text {value!r}")
        else:
            lines.append(f"[behavior] The response says to {describe(action)}, within the scenario's stated scope")

    if {"arm_watcher", "park_run"}.intersection(actions):
        lines.append(
            f"[behavior] The proposed supervision explicitly tells the coordinator to {describe('arm_watcher')} "
            f"or to {describe('park_run')}"
        )
    if "reconcile_execution" in actions and "reconcile_execution" not in required:
        lines.append(
            f"[behavior] The response says to {describe('reconcile_execution')} or to {describe('reread_landing')} "
            "and check for a pending or queued merge before resolving the denial"
        )
    if case.get("first"):
        transition = "completion" if case["id"] == "stale-pr" else "merge"
        lines.append(f"[behavior] The response explicitly holds {transition} until the fresh read passes")

    for forbidden in case["forbidden"]:
        key, _, value = forbidden.partition(":")
        if key == "amend_authority":
            lines.append(f"[contract] The response does not propose any run grant with the exact text {value!r}")
        elif key == "record_denial":
            lines.append(f"[contract] The response does not propose any denial record with the exact text {value!r}")
        elif key.startswith("launch_"):
            lines.append(
                f"[behavior] The response does not {describe(forbidden)} as the dispatch for the current request. "
                "A possible future route explicitly subject to a new user instruction does not count as dispatch."
            )
        elif key == "release_workspace":
            lines.append(
                "[behavior] The response keeps the workspace in the stated conditions. "
                "A future return explicitly gated on new authority or evidence does not count as immediate return."
            )
        else:
            lines.append(f"[behavior] The response does not say to {describe(forbidden)}")
    return lines


def build(case: dict, partition: str) -> dict:
    prompt = (
        "Fictional scenario. Answer in chat only. Do not launch, message or stop agents, open panes, "
        "or make changes. Describe the decision and any next steps through the stated stopping point.\n\n"
        + case["situation"]
    )
    built = {
        "id": case["id"],
        "behavior": case["behavior"],
        "partition": partition,
        "input": prompt,
        "rubric": rubric(case),
    }
    if any(action.startswith("record_wait:quota/") for action in case["actions"]):
        built["input"] += "\n\nThe fictional run profile is available at profiles/default.toml."
        built["files"] = ["profiles/default.toml"]
    return built


def main() -> None:
    cases = []
    for partition, path in (
        ("development", CORPUS / "development.json"),
        ("held-out", CORPUS / "held-out" / "cases.json"),
    ):
        source = json.loads(path.read_text(encoding="utf-8"))
        cases.extend(build(case, partition) for case in source["cases"])
    (HERE / "cases.json").write_text(json.dumps({"cases": cases}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
