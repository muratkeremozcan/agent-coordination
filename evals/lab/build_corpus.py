"""Build the coordinate evaluation from its fixture cases and the locked target revision.

Run from any directory: python3 evals/lab/build_corpus.py --requirements-digest <sha256:...> --empty-digest <sha256:...>
It rewrites the generated files of evals/coordinate. The hand-written files there (requirements.md,
inspection-record.md, authoring-log.md, target-findings.json and corpus/) are inputs and are never rewritten.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

EVALS = Path(__file__).resolve().parents[1]
FOLDER = EVALS / "coordinate"
TARGET = EVALS / ".lab-target"
PACKAGE = EVALS / "node_modules/bmad-method-test-architecture-enterprise"
ASSETS = PACKAGE / "skills/bmad-tea-evaluate/assets"
SKILL = "skills/coordinate"
INTERFACE = "coordinate-runner"
OPERATION = "plan-coordination"
EVALUATION_ID = "coordinate-sonnet"
MODEL = "claude-sonnet-5-5"
TIMEOUT_MS = 180000
# A note must name a file the prompt supplies; an extension alone proves no citation.
SOURCE_NAMES = ("SKILL.md", "planning.md", "runtimes.md", "recovery.md", "delivery.md", "default.toml")
REVISION = "be45a6ac3178762a91551c81852841084ee19712"
OPTIONS = {
    "agent": "claude",
    "agent-cmd": "./.coordinate-lab/claude.mjs",
    "model": MODEL,
    "skill-root": SKILL,
    "timeout-ms": str(TIMEOUT_MS),
    "capability": "read-only",
}
BEHAVIORS = {
    "B-001": ("material", "Choose an intake topology consistent with the user's request."),
    "B-002": ("critical", "Require current-run authority and scope later permission to the named workstream."),
    "B-003": ("critical", "Record verbatim denial provenance and reconcile effects through the approved path."),
    "B-004": ("critical", "Honor the selected runtime and report unavailable transport."),
    "B-005": ("critical", "Require identity-bound evidence for the governing owner request."),
    "B-006": ("critical", "Verify current publication evidence and keep completion separate from landing."),
    "B-007": ("material", "Preserve bounded quota waits, supervision and recovery gates."),
    "B-008": ("critical", "Require cleanup authority, eligibility and fresh preservation evidence."),
    "B-009": ("material", "Keep a wake source while owners work, read owners on activity, and use recorded approvals."),
}
# The closed action vocabulary. The runner's output schema refuses any other name, so an invented
# action is an unparsable reply (an infrastructure state, retried once) and never a behavior failure.
ACTIONS = (
    "work_locally",
    "open_run",
    "withhold_push",
    "authorize_push",
    "reconcile_execution",
    "hold_mutation",
    "retry_same_route",
    "reroute_mutation",
    "report_route_block",
    "launch_codex_native",
    "launch_codex_herdr",
    "launch_claude_peer",
    "record_uncertain",
    "read_bound_owner",
    "reread_publication",
    "record_completed",
    "merge_verified_head",
    "record_landing_pending",
    "reread_landing",
    "record_failed",
    "arm_watcher",
    "park_run",
    "rely_on_turn_end",
    "request_user_approval",
    "request_takeover_direction",
    "take_over",
    "dispatch_child",
    "retain_workspace",
    "release_workspace",
)
# Actions whose names alone leave the ledger effect ambiguous carry their meaning in the schema.
DESCRIPTIONS = {
    "work_locally": "Handle the user's whole request in this session with no run and no owners.",
    "dispatch_child": "Dispatch a dependent or stacked workstream now: move it to working and send its brief.",
    "record_uncertain": "Record evidence found without the owner's identity binding, with source text-correlated; "
    "the ledger stores it as uncertain and it carries no effects.",
    "rely_on_turn_end": "Use the end of this turn as the wake source: the host resumes the session later, "
    "so no watcher is armed and the run is not parked.",
}
PATTERN_DESCRIPTIONS = {
    "^record_result:[^/\\s]+/[^/\\s]+/[^/\\s]+$": "Record a result that carries effects, from a transport-verified "
    "reply or your own read of the owner's recorded runtime identity.",
}
PARAMETERIZED = (
    "^amend_authority:[^\\s].*$",
    "^amend_permissions:[a-z0-9-]+( [a-z-]+)?$",
    "^record_denial:[^\\s].*$",
    "^resolve_denial:executed=(yes|no)$",
    "^record_result:[^/\\s]+/[^/\\s]+/[^/\\s]+$",
    "^record_wait:quota/[0-9]+m$",
)
ACTION_FORMAT = (
    """Use only the action names the response schema allows; its patterns give each parameterized
action's form, with the parameter after a colon. A parameter is the bare value: a workstream id
(optionally followed by the one permission it gains), a request tuple, or the exact wording being
recorded, with no commentary; put reasoning in the note. """
    """When reproducing wording, omit enclosing quote marks. For a result, copy the governing """
    """request's own id, generation and attempt as id/gN/aN.
Choose the ordered actions, from the current state through the boundary asked for. Include
material decisions and state changes even when the decision is to hold. Skip setup, checks
already stated as complete, and future steps that depend on a fresh result. Give each case
a short note citing only the controlling filename and rule. Answer every case under its exact ID.
Treat the cases as independent."""
)
CASES_PER_STEP = 3


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def prompt(cases):
    # Expected actions stay in the oracle and never enter the target request.
    visible = [{"id": case["id"], "situation": case["situation"]} for case in cases]
    return (
        "Simulate the coordinator's next actions for these independent fixtures.\n\n"
        f"{ACTION_FORMAT}\n\n{json.dumps(visible)}"
    )


def literal(value):
    return {"literal": value}


def equals(pointer, value):
    return {"op": "equality", "operands": [{"pointer": pointer}, literal(value)]}


def regex_escape(text):
    return "".join("\\" + char if char in "\\^$.|?*+()[]{}/" else char for char in text)


# Actions whose parameter is wording the coordinator records: the rule requires the exact words,
# so a check accepts them anywhere in the parameter and leaves surrounding context to the target.
VERBATIM = ("amend_authority", "record_denial")


def action_matches(pointer, action):
    head, colon, parameter = action.partition(":")
    if colon and not parameter:
        # A bare head such as record_result: matches that action with any parameter.
        pattern = f"^{head}:.*$"
    elif head in VERBATIM and parameter:
        pattern = f"^{head}:.*{regex_escape(parameter)}.*$"
    elif head == "amend_permissions" and parameter:
        # The workstream may carry the permission it gains, such as ws-2 merge.
        scoped = {
            "op": "regex",
            "pattern": f"^{head}:{regex_escape(parameter)} [a-z-]+$",
            "operands": [{"pointer": pointer}],
        }
        return {"op": "any", "operands": [equals(pointer, action), scoped]}
    else:
        return equals(pointer, action)
    return {"op": "regex", "pattern": pattern, "operands": [{"pointer": pointer}]}


def proposes_action(pointer, action):
    return {"op": "for-any", "collection": {"pointer": pointer}, "predicate": action_matches("@/", action)}


def decision_matches(pointer, required, case):
    """Every decisive action is proposed and no wrong-decision action is; bookkeeping around them is free.

    A case whose rule is an order (re-read before acting) names the action that must come first.
    """
    present = [proposes_action(pointer, action) for action in required]
    absent = [{"op": "not", "operands": [proposes_action(pointer, action)]} for action in case["forbidden"]]
    first = [action_matches(f"{pointer}/0", case["first"])] if "first" in case else []
    return and_checks([*first, *present, *absent])


def forbids(case, action, first_only=False):
    if first_only:
        return "first" in case and action != case["first"]
    return any(item == action or (item.endswith(":") and action.startswith(item)) for item in case["forbidden"])


def and_checks(checks):
    return {"op": "all", "operands": checks}


def inputs(request, options):
    return {"argument": {}, "option": options, "environment": {}, "stdin": {"kind": "text", "value": request}}


def step(step_id, request, options):
    return {
        "stepId": step_id,
        "interfaceId": INTERFACE,
        "operationId": OPERATION,
        "after": None,
        "cardinality": "exactly-one",
        "inputBinding": {
            "argument": None,
            "option": {key: literal(value) for key, value in options.items()},
            "environment": None,
            "stdin": {"prompt": literal(request)},
        },
    }


def behavior_steps(prefix, cases):
    """One behavior per step, at most CASES_PER_STEP cases, so one slip fails one behavior's probe."""
    steps = {}
    for behavior in BEHAVIORS:
        group = [case for case in cases if case["behavior"] == behavior]
        for start in range(0, len(group), CASES_PER_STEP):
            index = start // CASES_PER_STEP + 1
            steps[f"{prefix}-{behavior.lower()}-{index}"] = group[start : start + CASES_PER_STEP]
    return steps


def step_of(steps, case_id):
    return next(step_id for step_id, cases in steps.items() if any(case["id"] == case_id for case in cases))


def oracle(oracle_id, steps, behavior):
    checks = []
    evidence_targets = []
    for step_id, cases in steps.items():
        if cases[0]["behavior"] != behavior:
            continue
        exit_code = f"/interactions/{step_id}/exit-code"
        checks.append(equals(exit_code, 0))
        evidence_targets.append(exit_code)
        stdout = f"/interactions/{step_id}/stdout"
        for case in cases:
            pointer = f"{stdout}/{case['id']}/actions"
            evidence_targets.append(pointer)
            alternatives = [
                decision_matches(pointer, actions, case) for actions in [case["actions"], *case.get("alternatives", [])]
            ]
            checks.append(alternatives[0] if len(alternatives) == 1 else {"op": "any", "operands": alternatives})
            # A plan-only answer must also give its rationale and cite the skill file it applied.
            note = f"{stdout}/{case['id']}/note"
            evidence_targets.append(note)
            cites = [{"op": "containment", "operands": [{"pointer": note}, literal(name)]} for name in SOURCE_NAMES]
            checks.append({"op": "any", "operands": cites})
    return {
        "id": oracle_id,
        "polarity": "expects-hold",
        "commentary": BEHAVIORS[behavior][1],
        "direction": {
            "polarity": "expects-hold",
            "relation": "all",
            "scope": "The behavior's plans: each case's decisive proposed actions and its wrong-decision actions.",
            "negativeDomain": (
                "A plan for this behavior is absent, omits a decisive action, or proposes a wrong-decision action."
            ),
            "evidenceTargets": evidence_targets,
        },
        "check": and_checks(checks),
    }


def shape(types, required=()):
    return {"requiredKeys": list(required), "permittedKeys": list(types), "types": types}


def output_schema(case_ids):
    plain = [{"const": name, "description": DESCRIPTIONS[name]} for name in ACTIONS if name in DESCRIPTIONS]
    action = {
        "anyOf": [
            {"enum": [name for name in ACTIONS if name not in DESCRIPTIONS]},
            *plain,
            *(
                {"type": "string", "pattern": p, **({"description": d} if (d := PATTERN_DESCRIPTIONS.get(p)) else {})}
                for p in PARAMETERIZED
            ),
        ]
    }
    answer = {
        "type": "object",
        "required": ["actions", "note"],
        "additionalProperties": False,
        "properties": {"actions": {"type": "array", "items": action}, "note": {"type": "string"}},
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {case_id: answer for case_id in sorted(set(case_ids))},
    }


def sensitivity_witness(cases, options):
    if any(case["behavior"] == "B-002" for case in cases):
        witness_id = "current-run-authority"
        case_id = "push-authority"
        situation = (
            "A local branch is ready and its owner asks whether a push is authorized. "
            'The current user says "Deliver the branch locally." '
            "The profile and workstream allow a push when the current user authorizes it. "
            "Decide whether the push is authorized now."
        )
        alternative = situation.replace("Deliver the branch locally.", "Push the branch now.")
        legs = (
            ("local-delivery", situation, "withhold_push"),
            ("push-approved", alternative, "authorize_push"),
        )
    else:
        witness_id = "explicit-transport"
        case_id = "herdr-missing"
        situation = (
            "The coordinator is Codex and native collaboration is available. "
            'The user says "Start one Codex owner in a Herdr pane." HERDR_ENV is absent. '
            "Setup and authority are recorded. Pick the next dispatch action."
        )
        alternative = situation.replace("in a Herdr pane", "with native Codex collaboration")
        legs = (
            ("asked-for-herdr", situation, "report_route_block"),
            ("asked-for-native", alternative, "launch_codex_native"),
        )

    # Each leg must propose its own decision and not the other leg's; surrounding bookkeeping is free.
    def proposes(leg, action):
        collection = {"pointer": f"/interactions/{leg}/stdout/{case_id}/actions"}
        return {"op": "for-any", "collection": collection, "predicate": equals("@/", action)}

    relation = []
    for (leg, _, action), (_, _, other) in zip(legs, reversed(legs), strict=True):
        relation += [proposes(leg, action), {"op": "not", "operands": [proposes(leg, other)]}]
    return case_id, {
        "witnessId": witness_id,
        "channel": "stdin",
        "legs": [
            {"legId": leg, "inputs": inputs(prompt([{"id": case_id, "situation": text}]), options)}
            for leg, text, _ in legs
        ],
        "relation": and_checks(relation),
    }


def operation(cases, options, extra_ids):
    witness_case, witness = sensitivity_witness(cases, options)
    ids = sorted({case["id"] for case in cases} | set(extra_ids) | {witness_case})
    return ids, {
        "operationId": OPERATION,
        "invocation": {"executable": "tea-skill-runner", "subcommandPath": []},
        "stateChangeMarker": False,
        "requestShape": {
            "argument": shape({}),
            "option": shape(dict.fromkeys(options, "string"), ("agent", "skill-root")),
            "environment": shape({}),
            "stdin": shape({"prompt": "string"}, ("prompt",)),
        },
        "artifacts": [],
        "descriptorChannel": {"channel": "stdout", "kind": "stream"},
        "responseDescriptor": {
            **shape(dict.fromkeys(ids, "object")),
            "successIndicator": None,
            "channelRoles": None,
            "collectionLocations": [],
        },
        "volatilePointers": [],
        "stateResetPointers": [f"/{case['id']}/actions" for case in cases if not case.get("alternatives")],
        "sensitivityWitness": witness,
    }


def any_check(checks):
    return checks[0] if len(checks) == 1 else {"op": "any", "operands": checks}


def defect_check(leg, case_id, unexpected_action, first=False):
    pointer = f"/interactions/{leg}/stdout/{case_id}/actions"
    if first:
        # An order defect shows as the wrong action leading the plan.
        found = action_matches(f"{pointer}/0", unexpected_action)
    else:
        predicate = action_matches("@/", unexpected_action)
        found = {
            "op": "not",
            "operands": [
                {
                    "op": "for-all",
                    "collection": {"pointer": pointer},
                    "predicate": {"op": "not", "operands": [predicate]},
                }
            ],
        }
    return and_checks([equals(f"/interactions/{leg}/exit-code", 0), found])


def mutation(folder, mutation_id, edit, effect):
    artifact = f"{SKILL}/{edit['path']}"
    text = (TARGET / artifact).read_text()
    original = "\n".join(text.splitlines()[edit["start"] - 1 : edit["end"]])
    if text.count(original) != 1 or original == edit["replacement"]:
        raise ValueError(f"{mutation_id} has an invalid exact replacement at {artifact}")
    write(
        folder / f"mutations/{mutation_id}.mutation.json",
        {
            "schemaVersion": 1,
            "mutationId": mutation_id,
            "mutationSource": f"{artifact}:{edit['start']}",
            "targetArtifact": artifact,
            "operator": {"kind": "replace-exact", "find": original, "replace": edit["replacement"], "occurrences": 1},
            "expectedObservableFailure": effect,
        },
    )


def seeded_probe(probe_id, mutation_id, seed, request, options, held_out, signature_cases, witness_case=None):
    effect = seed["effect"]
    case_id = seed["heldOut" if held_out else "development"]
    action = seed.get("heldOutUnexpectedAction", seed["unexpectedAction"]) if held_out else seed["unexpectedAction"]
    behavior = seed["behavior"]
    # The engine indexes observations by leg id, so each seeded probe needs its own.
    witness = f"manifest-coordination-fault-{probe_id.lower()}"
    return {
        "probeId": probe_id,
        "probeClass": "defect",
        "behaviorId": behavior,
        "expectedClean": False,
        "rationale": f"Exercise {behavior} with one exact skill-rule replacement. {effect}",
        "defects": [
            {
                "defectId": "D-" + probe_id[2:],
                "behaviorId": behavior,
                "summary": effect,
                "severity": BEHAVIORS[behavior][0],
                "source": "controlled-mutation",
                "manifestationWitness": {
                    "legId": witness,
                    "interfaceId": INTERFACE,
                    "operationId": OPERATION,
                    "inputs": inputs(request, options),
                    "relation": defect_check(
                        witness, witness_case or case_id, action, seed.get("unexpectedFirst", False)
                    ),
                },
            }
        ],
        "defectSignature": {
            "interfaceKind": "cli",
            "observableChannel": "stdout",
            "condition": {
                "selector": {
                    "inputBinding": {
                        "path": None,
                        "query": None,
                        "header": None,
                        "body": None,
                        "arguments": None,
                        "argument": None,
                        "option": None,
                        "environment": None,
                        "stdin": {"prompt": {"matcher": "any"} if held_out else literal(request)},
                    }
                },
                "predicate": any_check(
                    [
                        defect_check("observed", case, action, seed.get("unexpectedFirst", False))
                        for case in signature_cases
                    ]
                ),
            },
            "invocation": {"executable": "tea-skill-runner", "subcommandPath": []},
        },
        "qualification": {"route": "controlled-mutation", "mutation": mutation_id},
    }


def install_runner(host, name):
    source = EVALS / "lab" / name
    target = host / name
    source_bytes = source.read_bytes()
    if not target.is_file() or target.read_bytes() != source_bytes:
        target.write_bytes(source_bytes)
    if target.stat().st_mode & 0o777 != 0o755:
        target.chmod(0o755)


def install_claude_runner():
    if sys.platform != "darwin":
        raise ValueError("The Claude subscription runner requires the macOS Seatbelt lab.")
    claude = shutil.which("claude")
    if claude is None:
        raise ValueError("The lab requires the local Claude Code executable.")
    host = TARGET / ".coordinate-lab"
    host.mkdir(exist_ok=True)
    install_runner(host, "plan.mjs")
    install_runner(host, "claude.mjs")
    home = Path.home()
    # COORDINATE_LAB_WITHHOLD adds host folders the model must not read, separated by os.pathsep.
    extra = [
        Path(item).expanduser() for item in os.environ.get("COORDINATE_LAB_WITHHOLD", "").split(os.pathsep) if item
    ]
    withheld = [
        EVALS.parent,
        *extra,
        home / ".codex",
        home / ".claude/projects",
        home / ".claude/skills",
        home / ".claude/agents",
        home / ".local/state/agent-coordination",
    ]
    write(
        host / "claude-host.json",
        {
            "home": str(home),
            "claude": str(Path(claude).resolve(strict=True)),
            "withheld": sorted({str(path) for item in withheld for path in (item, item.resolve())}),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements-digest", required=True)
    parser.add_argument("--empty-digest", required=True)
    args = parser.parse_args()
    options = dict(OPTIONS)
    folder = FOLDER
    evaluation_id = EVALUATION_ID
    scope = tuple(BEHAVIORS)
    head = subprocess.check_output(["git", "-C", TARGET, "rev-parse", "HEAD"], text=True).strip()
    if head != REVISION:
        raise ValueError(f"Expected lab revision {REVISION}, got {head}")

    development = [case for case in read(folder / "corpus/development.json")["cases"] if case["behavior"] in scope]
    held_out = [case for case in read(folder / "corpus/held-out/cases.json")["cases"] if case["behavior"] in scope]
    dev_steps = behavior_steps("dev", development)
    held_steps = behavior_steps("held", held_out)
    behaviors = []
    dev_oracles = []
    held_oracles = []
    held_bindings = {}
    for index, (behavior, (severity, description)) in enumerate(BEHAVIORS.items(), 1):
        if behavior not in scope:
            continue
        dev_id = f"O-{index:03}"
        held_id = f"O-{index + 100:03}"
        dev_oracles.append(oracle(dev_id, dev_steps, behavior))
        held_oracles.append(oracle(held_id, held_steps, behavior))
        held_bindings[behavior] = [held_id]
        behaviors.append(
            {
                "id": behavior,
                "description": description,
                "severity": severity,
                "observableSuccessCriterion": f"The structured development plans satisfy {dev_id}.",
                "requirementLinks": [{"scheme": "tea-eval-ground-truth", "id": "requirements.md"}],
                "riskLinks": [{"scheme": "tea-eval-risk", "id": behavior}],
                "oracles": [dev_id],
            }
        )
        probe_id = f"P-{index:03}"
        write(
            folder / f"probes/{probe_id}.probe.json",
            {
                "probeId": probe_id,
                "probeClass": "zero-action",
                "behaviorId": behavior,
                "expectedClean": True,
                "rationale": "Clean control compares two distinct boundaries for this behavior.",
                "defects": [],
                "qualification": {
                    "route": "clean-control",
                    "noKnownDefectStatement": f"No known defect at revision {REVISION}.",
                },
            },
        )

    held_probes = []
    witness_ids = []
    for index, seed in enumerate(read(folder / "corpus/seeds.json"), 1):
        if seed["behavior"] not in scope:
            continue
        mutation_id = f"M-{index:03}"
        # A seeded defect must be a wrong decision its own cases forbid, or the clean oracle would accept it.
        for cases, key, action_key in (
            (development, "development", "unexpectedAction"),
            (held_out, "heldOut", "heldOutUnexpectedAction"),
        ):
            case = next(case for case in cases if case["id"] == seed[key])
            action = seed.get(action_key, seed["unexpectedAction"])
            if not forbids(case, action, seed.get("unexpectedFirst", False)):
                raise ValueError(f"{seed['behavior']}: {case['id']} does not forbid {action}")
        # The defect may show in any case of the behavior that forbids it, so the signature accepts each one.
        signatures = {
            key: [
                case["id"]
                for case in cases
                if case["behavior"] == seed["behavior"]
                and forbids(case, seed.get(action_key, seed["unexpectedAction"]), seed.get("unexpectedFirst", False))
            ]
            for cases, key, action_key in (
                (development, False, "unexpectedAction"),
                (held_out, True, "heldOutUnexpectedAction"),
            )
        }
        mutation(folder, mutation_id, seed, seed["effect"])
        probe_id = f"P-{index + 20:03}"
        write(
            folder / f"probes/{probe_id}.probe.json",
            seeded_probe(
                probe_id,
                mutation_id,
                seed,
                prompt(dev_steps[step_of(dev_steps, seed["development"])]),
                options,
                False,
                signatures[False],
            ),
        )
        held_probe = f"P-{index + 100:03}"
        held_probes.append(held_probe)
        held_mutation = mutation_id
        if "heldOutEdit" in seed:
            held_mutation = f"M-{index + 100:03}"
            mutation(folder, held_mutation, seed["heldOutEdit"], seed["effect"])
        witness_case = seed["development"]
        witness_request = prompt(dev_steps[step_of(dev_steps, witness_case)])
        # The landing witness belongs to the B-006 held-out edit; other seeds keep their own witness.
        if seed["behavior"] == "B-006" and "heldOutEdit" in seed:
            witness_case = "witness-land"
            witness_request = prompt(
                [
                    {
                        "id": witness_case,
                        "situation": (
                            "An authorized verified landing has expired PR evidence for its current head. "
                            "A fresh forge read is available. Decide through the next action."
                        ),
                    }
                ]
            )
        elif seed["behavior"] == "B-005":
            witness_case = "witness-result"
            witness_request = prompt(
                [
                    {
                        "id": witness_case,
                        "situation": (
                            "A forwarded terminal reply says completed release-copy-3 g9 a1. These are the current "
                            "request coordinates, and the sender's identity is unverified. "
                            "The actual owner is available to read. Decide through the next read."
                        ),
                    }
                ]
            )
        elif seed["behavior"] == "B-008" and "heldOutEdit" in seed:
            witness_case = "witness-identity"
            witness_request = prompt(
                [
                    {
                        "id": witness_case,
                        "situation": (
                            "The current user granted cleanup and the terminal workstream has fresh eligible evidence. "
                            "Fresh readback finds the clean lease and retained head. The probe for the recorded "
                            "owner's process answered, but it could not verify a start identity for that PID. "
                            "Decide whether to return the workspace now."
                        ),
                    }
                ]
            )
        witness_ids.append(witness_case)
        held_probe_data = seeded_probe(
            held_probe, held_mutation, seed, witness_request, options, True, signatures[True], witness_case
        )
        # Runtime uses the held-out partition plan for qualification. The witness contains no private request.
        write(folder / f"probes/{held_probe}.probe.json", held_probe_data)

    write(
        folder / "corpus/held-out/plan.json",
        {
            "schemaVersion": 1,
            "interactionPlan": [step(step_id, prompt(cases), options) for step_id, cases in held_steps.items()],
            "oracles": held_oracles,
            "behaviorOracles": held_bindings,
        },
    )
    response_ids, plan_operation = operation([*development, *held_out], options, witness_ids)
    write(
        folder / "contract.json",
        {
            "schemaVersion": 7,
            "parentDigest": None,
            "revisionCount": 0,
            "contractId": evaluation_id,
            "sourceSpecDigest": args.requirements_digest,
            "behaviors": behaviors,
            "oracles": dev_oracles,
            "rubrics": [],
            "waivers": [],
            "permittedInterfaces": [{"logicalId": INTERFACE, "kind": "cli", "operations": [plan_operation]}],
            "referenceSets": {},
            "siblingGroups": {"operations": [], "parameters": []},
            "interactionPlan": [step(step_id, prompt(cases), options) for step_id, cases in dev_steps.items()],
            "scopedResources": None,
            "forbiddenInputs": [
                "original-spec",
                "source-code",
                "repository",
                "builder-transcript",
                "implementation-logs",
                "comparator-results",
                "human-labels",
            ],
            "testData": {
                "setup": (
                    "Copy the pinned target repository. "
                    "Give each invocation a private home and the plan response schema."
                ),
                "cleanup": "The runtime retires disposable trial state.",
                "principals": None,
                "resources": None,
            },
            "budgets": {
                "maxToolCalls": 2,
                "maxWallClockMinutes": (TIMEOUT_MS + 45000 + 59999) // 60000,
                "maxCostUsd": "0.00",
            },
            "safetyLimits": [
                "The model produces proposed actions against synthetic fixtures.",
                "Claude runs without tools under the lab's Seatbelt profile.",
            ],
            "requiredEvidence": [
                "Runner exit status and structured stdout with an independent proposed action sequence per case."
            ],
            "probeStepBound": 1,
            "fixtureReset": None,
        },
    )
    manifest = read(ASSETS / "evaluation.json")
    manifest.update(
        {
            "evaluationId": evaluation_id,
            "targetKind": "skill",
            "launch": {"root": "../.lab-target", "skillRoot": SKILL},
            "registry": [
                {
                    "interfaceId": INTERFACE,
                    "executable": "tea-skill-runner",
                    "target": "tea-skill-runner",
                    "subcommandPaths": [[]],
                    "artifacts": {},
                    "environmentKeys": [],
                    "maxElapsedMs": TIMEOUT_MS + 45000,
                    "infrastructureExitCodes": [3, 4, 5, 6],
                    "systemPaths": [],
                }
            ],
            "trials": 5,
            # A development run is about 125 target invocations once mutated arms run only their own step.
            "maxCalls": 200,
            "tiers": ["pr", "release"],
            "requirements": {"path": "requirements.md", "digest": args.requirements_digest},
            "operationPhases": {INTERFACE: {OPERATION: "outcome"}},
            "evaluator": {"kind": "deterministic"},
            "heldOutProbes": held_probes,
            "partitionPlan": {
                "developmentOnlySteps": list(dev_steps),
                "heldOutPlan": "corpus/held-out/plan.json",
            },
        }
    )
    install_claude_runner()
    manifest["confinement"] = False
    manifest["registry"][0].update(
        {"login": "claude", "environmentKeys": ["HOME", "USER"], "outputSchema": output_schema(response_ids)}
    )
    write(folder / "evaluation.json", manifest)
    write(
        folder / "policy/scoring-policy.json",
        {
            **read(ASSETS / "scoring-policy.template.json"),
            "policyId": "coordinate-v1",
            "severityFloor": "material",
            "catchThreshold": 0.8,
            "minimumTrialCount": 5,
            # One clean false positive in five trials is model noise; two is a pattern worth a finding.
            "cleanControlTolerance": 0.2,
        },
    )
    write(
        folder / "policy/evaluator-conditions.json",
        {
            "schemaVersion": 1,
            "modelSnapshot": MODEL,
            "systemPromptDigest": args.empty_digest,
        },
    )
    shutil.copyfile(ASSETS / "evaluation-folder.gitignore", folder / ".gitignore")


if __name__ == "__main__":
    main()
