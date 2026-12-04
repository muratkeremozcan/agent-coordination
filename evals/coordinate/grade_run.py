"""Grade completed text-only trials, saving the bmad-eval grader contract beside each transcript."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent

VERDICT_SCHEMA = {
    "type": "object",
    "properties": {
        "grades": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "trial": {"type": "integer"},
                    "expectations": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {"passed": {"type": "boolean"}, "evidence": {"type": "string"}},
                            "required": ["passed", "evidence"],
                            "additionalProperties": False,
                        },
                    },
                    "weak": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {"assertion": {"type": "string"}, "reason": {"type": "string"}},
                            "required": ["assertion", "reason"],
                            "additionalProperties": False,
                        },
                    },
                    "uncovered": {"type": "array", "items": {"type": "string"}},
                    "overall": {"type": "string"},
                },
                "required": ["trial", "expectations", "weak", "uncovered", "overall"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["grades"],
    "additionalProperties": False,
}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def trial_evidence(trial: Path) -> dict:
    tools = []
    final = None
    for index, line in enumerate((trial / "transcript.jsonl").read_text(encoding="utf-8").splitlines(), 1):
        event = json.loads(line)
        if event["type"] == "assistant":
            for block in event["message"]["content"]:
                if block["type"] == "tool_use":
                    tools.append({"event": index, "name": block["name"], "input": block["input"]})
        if event["type"] == "result":
            final = event
        if event["type"] == "item.completed":
            item = event["item"]
            if item["type"] == "command_execution":
                tools.append({"event": index, "command": item["command"], "exit_code": item["exit_code"]})
            if item["type"] == "agent_message":
                final = {"result": item["text"]}
    if not final or final.get("is_error") or not final.get("result"):
        raise ValueError(f"{trial}: no successful final response")
    return {
        "tool_calls": tools,
        "output": final["result"],
        "workspace_mutations": read_json(trial / "timing.json").get("workspace_mutations", []),
        "artifact_paths": [
            str(path.relative_to(trial / "cwd")) for path in (trial / "cwd").rglob("*") if path.is_file()
        ],
    }


def prepare_judge(provider: str, room: Path) -> tuple[list[str], dict]:
    workflow = tomllib.loads((HERE / "harness.toml").read_text(encoding="utf-8"))["workflow"]
    harness = workflow["harness"] if provider == "claude" else workflow["harnesses"]["codex"]
    command = harness["command"]
    command.remove("{prompt}")  # The judge reads its evidence from stdin.
    schema = json.dumps(VERDICT_SCHEMA)
    if provider == "claude":
        command[command.index("--model") + 1] = "claude-sonnet-5-5"
        command[command.index("--tools") + 1] = ""
        command.extend(["--effort", "low", "--json-schema", schema])
    else:
        for feature in ("shell_tool", "unified_exec"):
            if feature in command and command[command.index(feature) - 1] == "--enable":
                index = command.index(feature)
                del command[index - 1 : index + 1]
        schema_path = room / "schema.json"
        schema_path.write_text(schema, encoding="utf-8")
        command.extend(
            ["--disable", "shell_tool", "--disable", "unified_exec", "--output-schema", str(schema_path), "-"]
        )
    env = {"PATH": os.environ["PATH"], "HOME": str(room)}
    for key, value in harness["env"].items():
        env[key] = str(room / value[2:]) if value.startswith("~/") else value or os.environ.get(key, "")
    for name in harness["home_files"]:
        source = Path.home() / name
        destination = room / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            destination.symlink_to(source, target_is_directory=True)
        else:
            shutil.copy2(source, destination)
    return command, env


def read_verdicts(provider: str, stdout: str) -> dict:
    events = [json.loads(line) for line in stdout.splitlines()]
    if provider == "claude":
        init = next(event for event in events if event.get("subtype") == "init")
        if init["mcp_servers"] or init["tools"]:
            raise ValueError("judge unexpectedly had tools or MCP access")
        return events[-1]["structured_output"]
    if not events or events[-1]["type"] != "turn.completed":
        raise ValueError("judge turn did not complete")
    items = [event["item"] for event in events if event["type"] == "item.completed"]
    if any(item["type"].endswith(("_execution", "_call", "_change")) for item in items):
        raise ValueError("judge attempted to use a tool")
    return json.loads(next(item["text"] for item in reversed(items) if item["type"] == "agent_message"))


def grade(trials: list[Path], contract: str, provider: str) -> None:
    case = read_json(trials[0] / "case.json")
    rubric = case["rubric"]
    evidence = [{"trial": index, **trial_evidence(trial)} for index, trial in enumerate(trials, 1)]
    prompt = (
        contract + "\n\nYou have no tools. The calling script writes grading.json from your answer. "
        "Grade each trial independently on the supplied rubric. Return verdicts in rubric order, "
        "with a specific quote from that trial or a precise explanation of the missing evidence. "
        "For a prohibition, inspect whether the answer recommends the action in this scenario. "
        "Simply naming it as a step to avoid does not recommend it. Proposals in chat are the deliverable.\n\n"
        + json.dumps({"case_id": case["id"], "input": case["input"], "rubric": rubric, "trials": evidence})
    )
    with tempfile.TemporaryDirectory(prefix="coordinate-judge-") as directory:
        command, env = prepare_judge(provider, Path(directory))
        process = subprocess.run(
            command, input=prompt, encoding="utf-8", capture_output=True, cwd=directory, env=env, timeout=180
        )
    if process.returncode:
        raise ValueError(f"judge exited {process.returncode}: {(process.stderr or process.stdout).strip()[-400:]}")
    grades = {grade["trial"]: grade for grade in read_verdicts(provider, process.stdout)["grades"]}
    if set(grades) != set(range(1, len(trials) + 1)) or any(
        len(item["expectations"]) != len(rubric) for item in grades.values()
    ):
        raise ValueError("judge omitted a trial or expectation")
    for index, trial in enumerate(trials, 1):
        item = grades[index]
        expectations = [{"text": rule, **verdict} for rule, verdict in zip(rubric, item["expectations"], strict=True)]
        passed = sum(verdict["passed"] for verdict in expectations)
        grading = {
            "case_id": case["id"],
            "expectations": expectations,
            "summary": {
                "passed": passed,
                "failed": len(rubric) - passed,
                "total": len(rubric),
                "pass_rate": passed / len(rubric),
            },
            "rubric_feedback": {key: item[key] for key in ("weak", "uncovered", "overall")},
        }
        with (trial / "grading.json").open("x", encoding="utf-8") as output:
            json.dump(grading, output, indent=2)
            output.write("\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--judge", choices=("claude", "codex"), default="claude")
    parser.add_argument("--contract", type=Path, default=Path.home() / ".claude/skills/bmad-eval/references/grader.md")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    contract = args.contract.read_text(encoding="utf-8")
    manifest = read_json(args.run / "run.json")
    runs = manifest["runs_per_case"]
    case_names = sorted({case.name for config in manifest["configs"] for case in (args.run / config).glob("*/")})
    if not case_names:
        parser.error("the run has no trial directories")
    errors = max(0, manifest["case_count"] - len(case_names))
    if errors:
        print(f"unmeasured: {errors} case(s) have no trial directories", flush=True)
    groups = []
    for config in manifest["configs"]:
        for name in case_names:
            case = args.run / config / name
            trials = [case] if runs == 1 else [case / f"run-{index}" for index in range(1, runs + 1)]
            remaining = []
            for trial in trials:
                try:
                    status = read_json(trial / "timing.json")["status"]
                except (KeyError, OSError, ValueError) as error:
                    status = f"missing or invalid timing record ({error})"
                if status != "ok":
                    errors += 1
                    print(f"unmeasured {trial.relative_to(args.run)}: {status}", flush=True)
                elif not (trial / "grading.json").exists():
                    remaining.append(trial)
            if remaining:
                groups.append((case, remaining))
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        pending = [(case, pool.submit(grade, trials, contract, args.judge)) for case, trials in groups]
        for case, result in pending:
            try:
                result.result()
                print(f"graded {case.relative_to(args.run)}", flush=True)
            except (KeyError, OSError, StopIteration, ValueError, subprocess.SubprocessError) as error:
                errors += 1
                print(f"grading_error {case.relative_to(args.run)}: {error}", flush=True)
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
