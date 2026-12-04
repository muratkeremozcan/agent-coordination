# Coordinate skill evaluation

The behavior cases use all 43 decisions from the [TEA corpus](corpus/), covering authority,
runtime selection, evidence, delivery, supervision, and workspace return. Both arms get the same
fictional situations and answer in chat. The skill arm can read `coordinate` and its references.
The bare arm receives the scenario alone, with the same run profile fixture for quota cases.

`build_cases.py` converts the corpus decisions and forbidden actions into rubric lines.
`[behavior]` checks judge the decision. `[contract]` checks judge verbatim ledger wording and
are counted separately. The grader cites evidence from each trial. In a calibration check,
approving a push based on another run's grant failed both authority assertions, while two
answers that withheld the push passed both.

The trigger suite has 10 positive and 10 negative queries. The routing matrix stages every skill the runner discovers
in the Claude install, including Peer Sessions, BMad Build, Amelia, and BMad Party Mode. A query
needs the expected route in at least two of three attempts. A competing route at the same
threshold fails the query. The held-out suite was fixed before the first matrix run.

## Results

Claude Opus 5.5 reached its weekly limit after 22 of 258 baseline attempts. Its development
matrix finished at 11/12. The completed comparison uses Codex CLI 0.173.0 with GPT-6.2 Sol
at low reasoning effort for both the trials and the tool-free judge. Each measured case and
routing query has three attempts.

| Measurement | Before | After |
| --- | --- | --- |
| Baseline behavior assertions | Bare model 285/339 (84%) | Skill available 320/339 (94%) |
| Baseline required ledger wording | Bare model 0/12 | Skill available 0/12 |
| Baseline forbidden ledger records avoided | Bare model 12/12 | Skill available 11/12 |
| Standalone routing, transcript audit | 20/20 | Same revision |
| Development routing, 74 skills | 11/12 | Same revision |
| Held-out routing, 74 skills | 5/8 | Same revision |

The baseline measures availability. The Codex transcript showed a read of the skill entrypoint in
49 of the 129 skill-arm trials. The six skill-arm answers across the two forwarded-result cases
omitted recording the forwarded report as uncertain evidence. All three authorized-retry answers
identified the original approval path and omitted the original executor. The skill already spells
out both requirements.

The development miss was a single-ticket request that reached BMad Build once in three
attempts. The held-out misses were two multi-owner requests that each reached `coordinate`
once in three attempts, and a separate BMad Build request. Neither held-out request was
used to tune the description. Both routing columns refer to the original skill revision.

One standalone Peer Sessions attempt timed out. On a fresh three-attempt run,
two agents read the staged file while looking up Herdr syntax. Their replies gave Peer
Sessions instructions and contained no canary. The runner counted both file reads, giving
19/20 across the standalone suite before the transcript audit.

Two rubric clarifications were applied to both arms using the original transcripts. The
judge now checks whether the coordinator reads the owner through the recorded binding,
and distinguishes the action for the stated situation from a future action that requires
new permission or evidence. Review added explicit checks for forbidden ledger wording and
regraded four cases. One skill-arm reply proposed recording `merge approved` for a narrower
user grant. The original grades and the regrades have separate directories.

- The Claude connector smoke test is in `20261203-180405-coordinate-triggers`.
- The Claude partial baseline and development matrix are in `20261203-180429-coordinate-before`
  and `20261203-180430-trigger-matrix`.
- The Codex baseline and regrades are in `20261203-181116-coordinate-codex-before-codex` and
  `20261203-181116-coordinate-rubric-readback`. The review regrades are in
  `20261203-1838-coordinate-review-regrade`.
- The standalone trigger suite and retry are in `20261203-181116-coordinate-triggers-codex` and
  `20261203-182242-coordinate-triggers-codex`.
- The development and held-out matrices are in `20261203-181117-trigger-matrix-codex` and
  `20261203-181129-trigger-matrix-codex`.

These folders are under `.eval-results/`.

## Rerun

The harness requires a local macOS CLI login. The Claude smoke transcript reported
`"mcp_servers":[]`. Its available tools were Read, Glob, Grep, and Skill. A local probe confirmed
that its sandbox blocked Herdr and cmux sockets. The Codex fallback uses a fresh configuration,
disables apps, plugins, and agent spawning, and uses its read-only sandbox. A separate local probe
confirmed that the sandbox blocked a Unix socket. The Codex harness uses HTTPS for this
environment's Responses endpoint, where the WebSocket handshake returned HTTP 403.

From the repository root, install the recorded harness into the local BMad customization and set
`--harness-name codex` for the fallback. For a Claude run, omit that flag and pass
`--judge claude` to `grade_run.py`. Keep both Claude connector controls in place.

```bash
cp evals/coordinate/harness.toml _bmad/custom/bmad-eval.user.toml
uv run --no-project --python 3.13 python evals/coordinate/build_cases.py

runner="$HOME/.claude/skills/bmad-eval/scripts"
uv run "$runner/run_triggers.py" --skill-path skills/coordinate \
  --queries evals/coordinate/triggers.json --project-root . --output-dir .eval-results \
  --runs-per-query 3 --harness-name codex
for suite in trigger-matrix.json trigger-matrix-heldout.json; do
  uv run "$runner/run_matrix.py" --skills "$HOME/.claude/skills" \
    --queries "evals/suites/coordinate-routing/$suite" --project-root . --output-dir .eval-results \
    --runs-per-query 3 --harness-name codex
done
uv run "$runner/run_evals.py" --cases evals/coordinate/cases.json --skill-path skills/coordinate \
  --project-root . --output-dir .eval-results --mode baseline --read-only --runs 3 --harness-name codex
uv run --no-project --python 3.13 python evals/coordinate/grade_run.py .eval-results/BASELINE_RUN_ID --judge codex
```

For a checkout without the BMad resolver, pass `--harness .eval-results/codex-harness.json`
in place of `--harness-name codex`. Export the table with the following commands.

```bash
mkdir -p .eval-results
uv run --no-project --python 3.13 python -c \
  'import json, tomllib; from pathlib import Path; print(json.dumps(tomllib.loads(Path("evals/coordinate/harness.toml").read_text())["workflow"]["harnesses"]["codex"]))' \
  > .eval-results/codex-harness.json
```

Each run gets its own gitignored directory in `.eval-results/`. The grader writes a separate
`grading.json` beside each successful transcript and leaves existing grades in place. It reports
unmeasured trials and returns a nonzero exit code if the run is incomplete.
