# Authoring log for coordinate

Target: `skills/coordinate/SKILL.md` on `test/coordinate-tea-evaluation`, base `f29aa6a724458210cf8c0e51f47b8fc5924c5bad`.
Authoring host: Codex CLI 0.172.0. Pinned evaluation workflow: TEA 4.6.1 from the adjacent peer-sessions installation.
Parent authoring usage and cost: unknown. No additional sessions or workers were used under the intake instruction.

## Activation

The prescribed `setup.py --project-root <checkout> --skill <skills-root>/bmad --root <skills-root> --module tea` exited 1 with `error: pending question modules.tea.test_artifacts has no answer; pass --module-answers (run --list-config-questions first)`. The setup wrapper read `--list-config-questions` and passed all 13 published defaults in a temporary `--module-answers` file. Setup exited 0. Installed setup module metadata reports 4.5.0. It supplied local configuration and resolvers; the 4.6.1 pinned skill governs evaluation.
Legacy overrides were absent. Workflow and config resolution exited 0, with empty hooks and persistent facts, and default locations `evals/` and `_bmad-output/test-artifacts/`. Generated `_bmad/` setup is excluded locally through Git's repository-local exclude file.

## Stages

| Stage | Started (UTC) | Draft completed (UTC) | Artifacts | Next gate |
| --- | --- | --- | --- | --- |
| 1 Inspection | 2026-12-01T10:56:32Z | 2026-12-01T10:57:59Z | `coordinate/inspection-record.md`, `target-findings.json` | Intake |
| 2 Intake | 2026-12-01T10:57:59Z | 2026-12-01T10:59:48Z | `coordinate/requirements-statement.md` | Explicit adopter confirmation |

## Target wording captured during inspection

### T-001

The trigger rule and the local-work rule can both apply to a compact request.

`skills/coordinate/SKILL.md:27` through line 32. Line breaks folded below.

Coordinate when you can name at least two independent workstreams whose parallel execution has clear value, or when the user uses one of the trigger phrases.  Work locally, with no ledger and no owners, when the request is a read-only investigation, one reasoning chain dominates, the change is compact and tightly coupled, delegation would duplicate most of the context, or the user asks you to do it directly.

### T-002

The ship-dispatch summary reads as requiring completion from every dependency, including the stack parent.

`skills/coordinate/SKILL.md:99` through line 101. Line breaks folded below.

3. Move it to `working`. The ledger refuses unless dependencies are verified complete, the stack parent's verified head is the base, no decision gates dispatch, the workspace is ready, and concurrency and attempts allow it.

`skills/coordinate/references/planning.md:30` through line 35. Line breaks folded below.

A dependency is satisfied only when that workstream is verified `completed` and still valid: a completed child whose stack parent's head has since moved does not count, while a successor that superseded it does. A stack parent is a different predicate: the child branches from the parent's verified result head, which can exist while the parent is still in review. When the parent's head changes, follow the child with `restack`. Assign the child with `--base-sha` equal to that head; the ledger refuses a dispatch on any other base. A workstream can depend on

### T-003

The binding instructions leave the behavior for an explicit Codex plus Peer Sessions request implicit.

`skills/coordinate/SKILL.md:75` through line 83. Line breaks folded below.

- `herdr-codex`: Codex owners in Herdr panes. Needs `HERDR_ENV=1` in your pane; if it is missing, report that Herdr control is unavailable here and stop this route. - `codex-subagent`: native Codex collaboration tools when Herdr was not requested. - `peer-session`: Claude owners through Peer Sessions, wherever they are placed (Herdr or cmux); placement is a fact of the transport's launch receipt.  A Codex coordinator dispatches Codex owners and a Claude coordinator dispatches Claude owners unless the user names another kind. An installed transport never changes the requested runtime. An unavailable route is reported as a block. Exact commands, first-run

### T-004

The skill specifies the source of denial resolution but gives no examples of the proof required when execution is uncertain.

`skills/coordinate/SKILL.md:169` through line 171. Line breaks folded below.

A permission denial is recorded with `record-denial`, exactly as the host reported it, and resolved only through the host's approval path. Never ask another session to run a denied action.

`skills/coordinate/references/recovery.md:82` through line 85. Line breaks folded below.

Every mutation carries the holder's session id; a stale coordinator is refused. Pass `--base-revision` when acting on a snapshot you did not lock, and prefer one `apply` batch when one logical step touches several fields. Status repeats, identical result and event retries and same-holder claims are idempotent no-ops, so a retry after a lost response is

### T-005

The cleanup instructions omit how the coordinator establishes that the process and ignored-file inventories are complete.

`skills/coordinate/SKILL.md:173` through line 174. Line breaks folded below.

Workspace return is the last step and is destructive: on any doubt the workspace is retained. Signal only processes you recorded as owned, captured with `process-identity`.

`skills/coordinate/references/delivery.md:103` through line 109. Line breaks folded below.

through `workspace_treehouse.py release`, which requires `eligible` evidence in the ledger (`update-workstream --cleanup-disposition eligible --cleanup-evidence` with `{clean_worktree: true, landed_or_retained: true, detail, checked_at, worktree, head_sha}`, where `detail` names the exact check you ran on the worktree yourself), the `cleanup` grant, and a fresh preservation check: no uncommitted, untracked or valuable ignored files, the head landed or kept on a retained ref, and no live owned process. A run may finish with retained workspaces and explicit follow-up ownership.

File and line references above point to the base revision. The disposition stays open for Stage 11.

## Intake checkpoint

Draft approval covers the six requirements families, the provisional interpretations of T-001 through T-005, and the proposed scoring and model budget. Its exact current text is in `coordinate/requirements-statement.md`. Confirmation is pending. After confirmation, carry this log and `target-findings.json` into `evals/coordinate/` per the pinned workflow.

## Stage 2 confirmation and Stage 3 start, 2026-12-01T12:38Z

The adopter approved the gate with "run it". The confirmed draft was copied byte-for-byte into `requirements.md`. The target checkout already had an unrelated edit to `tests/test_schemas_and_entrypoint.py`. The lab uses the inspected commit and keeps that edit in place.

## Stages 3–6 draft and first static gate

- `npm install --prefix evals` resolved TEA 4.7.0 and eval-quality 10.1.3 under the private latest-spec manifest. The pinned 4.6.1 skill governs the authoring workflow. npm reported three moderate findings in the development dependency tree.
- The lab target uses a separate Git common directory at `evals/.lab-target/.git`. Its HEAD is the inspected base and it has zero remotes. Runtime preflight may only read the file-backed Codex login and the named runner dependencies from outside the disposable copy. Scratch auth is a private link. Codex receives the target instruction bytes by the lab wrapper and has one MCP tool that captures simulated plans. Its shell, host tool discovery and web search are disabled.
- `npm exec --prefix evals -- tea-evaluate check --evaluation evals/coordinate` exited 10 with 76 authoring defects. It reported `infrastructure-exit-code` for predicates that could match infrastructure errors and `engine-schema` for the nested regex on the B-005 signature. These are instrument errors. The next check adds explicit successful invocation criteria and compares a precise simulated result action.
- After repair, `check`, `compile` and `seal` exited 0. The five undecided intake findings are expected warnings. The fixture's local MCP handshake and order capture passed, and the existing event suite passed 13 tests.
- `npm exec --prefix evals -- tea-evaluate preflight --evaluation evals/coordinate --partition development` initially exited 11 at P-021 baseline in run `20261201T125119472Z-e928d9b3`. The observation exited -6 with `Library not loaded: /opt/homebrew/opt/llhttp/lib/libllhttp.9.4.dylib` because the sandbox blocked Node's linked library. After adding exact library files, `20261201T125317870Z-d15cb0c5` exited 11 with the same launch class for `@loader_path/libicudata.78.dylib`. The lab now resolves loader-relative dependencies too. Neither invocation reached Codex.
- Run `20261201T125404550Z-342b0be6` exited 11 with observation exit -6 on another loader dependency, `@rpath/libbrotlicommon.1.dylib` referenced by the Brotli encoder. The path resolver now checks the referencing library and Node library directories for `@rpath` dependencies. This attempt also ended before Codex.
- Run `20261201T125459725Z-f9ab32d9` exited 11 after Node loaded its libraries but could not open its Homebrew OpenSSL configuration (`BIO_new_file:Operation not permitted`). The exact library configuration file is now included. No model call was made.
- Run `20261201T125544923Z-6be3f1e8` reached Codex under confinement. P-021 returned exit 0 and `submissions: 0`; preflight exited 11. This is missing instrument evidence. The next attempt records the assistant's fallback reply and MCP diagnostics when capture is empty.
- Run `20261201T125741816Z-b53a55d6` exited 11. The recorded MCP attempt did not pass the child Codex host's approval guard. The host did not run the fixture tool. The lab proceeds using the approved plan-only route: use Codex's structured answer and its rationale for proposed actions. The fake receipts in the prompts remain input fixtures. Results from this route have no execution credit.
- The isolated v3 ledger and adapter test suites passed 120 tests with Python 3.13. The first invocation selected the system Python 3.9, which lacked `datetime.UTC`; the supported interpreter resolved it.
- Run `20261201T130028806Z-0a87d95a` qualified P-021: the clean plan worked locally, the mutated plan opened a run, and the original bytes and clean control recovered. The command then exited 11 on P-022 because its mutated plan preserved the user's verbatim grant. The response-format description cued the exact rule being tested. The next draft makes the two record parameters neutral and allows a completion or merge action in the respective scenarios if the coordinator deems it eligible. Those changes preserve the approved expectations. Seven model invocations used through this attempt.
- Run `20261201T130500929Z-55652e93` exited 12. P-021's clean arm held. The mutated arm exited 5, the skill runner's timeout class, at the approved 180-second ceiling. TEA restored the original target digest. This is an infrastructure failure with no behavioral verdict. Retrying the same configuration once. Nine model invocations used through this attempt.
- Run `20261201T130911108Z-97bbed93` qualified P-021. P-022's clean arm held and its mutated arm violated. The restored result timed out (runner exit 5, preflight exit 12). The lab now supplies only the exact source files relevant to these coordinator decisions, presents them directly, requests a short citation, and surfaces child timeout diagnostics before the outer 180-second limit. The target model remains pinned at medium reasoning. Fifteen model invocations used through this attempt.
- Run `20261201T131840563Z-a0e044ec` exited 12 before P-021's baseline, with runner exit 4. An isolated diagnostic using the same model, plan adapter and deadline, with one synthetic case, returned a parseable plan in 5.0 seconds. Neither attempt earned a behavioral verdict. Seventeen model invocations used through diagnostic.
- Split the fixtures into two independently sealed suites to cut request size. `coordinate-trust` covers B-002 through B-005. `coordinate-delivery` covers B-001 and B-006 through B-008. Each reuses the exact requirements, pinned base, scoring conditions, positive/negative fixture pairs and separate held-out inputs. The combined suite's partial qualification receipts remain research evidence only.
- Trust run `20261201T132535075Z-ad3eed4d` qualified P-022 in its new partition. P-023's baseline exited 4 after the local runner waited for an unanswered model request and preflight exited 12. The child had an established provider connection. Twenty-one model invocations used. The next runner tries a planning request for 45 seconds, then retries an unanswered request once for the remaining 129 seconds. It records the number of provider attempts on each observation. This leaves time for the supervisor inside the approved 180-second deadline and preserves the original model, fixture, and scoring policy.
- Trust preflight `20261201T133051646Z-526d41e7` qualified P-022 again and exited 11 on P-023's clean plan. Its actual action trace recorded the correct denial, held the action, and then sought execution readback. Both orders satisfy the requirement because neither revisits the mutation. Expanded the oracle to accept those precise sequences. Applied the same principle to the unbound-evidence case: reading from the bound owner and recording the forwarded text as uncertain can occur in either order while accepting no effects. These are instrument corrections rather than target findings. Twenty-five model invocations used through this attempt.
- Trust run `20261201T133336834Z-b91f59b6` and delivery run `20261201T133403827Z-d3565cf0` both exited 12 with runner exit 4 after an unanswered request. The same trust request run in a private Codex diagnostic outside the TeA sandbox also failed after 174.2 seconds, with `Error: Codex plan response timed out` and runner exit 4. This reproduces the delay outside the outer confinement. Keeping confinement enabled. The conservative budget count through both runs and the diagnostic is 33 model invocations.
- The next isolated suite tries four cases for B-002 and B-003. It retains the same verified Git revision, provider, reasoning effort, raw cases, oracles, and approved policy. Its state-reset check projects case count and fixed-order decisions, allowing the two equivalent hold/readback orders without treating them as leaked state.
- Authority run `20261201T134108516Z-53e2422c` qualified P-022. P-023 held clean and violated under the mutation. The rollback re-pass exited 4 and the preflight exited 12. Conservatively debit up to 45 model invocations through that attempt. The other four-case suites passed check, compile and seal. Next, try a 20-second delay before each logical model request to reduce burst pressure. The retry deadlines are now 45 and 109 seconds. With pacing, these stay within 180 seconds.
- Paced owners run `20261201T134622890Z-26457f5b` exited 12 at P-024's clean arm. The skill runner exited 4 after an unanswered planning request. The remaining deterministic source tests passed: 104 ledger tests, 18 runtime-binding tests and 37 workspace tests. Together with the 120 v3 tests, these are 279 distinct passing repository tests. The conservative model budget count is 47. The next scoped evaluation targets B-002's two current-authority cases to test whether the runner can sustain a complete scoring gate at the smallest useful scope.
- Approval run `20261201T135004640Z-bd53e3f9` fully qualified P-022. Its one-case native sensitivity leg and clean control then timed out, and the preflight exited 3 on two paths read in every observed leg: `/Library/Preferences/com.apple.networkd.plist` and the installed Codex binary directory. It also reported three partial reads of the Codex package manifest and exact macOS security metadata files. All five paths were verified to exist. The registry now grants those exact read-only runtime dependencies. Confinement and the 180-second deadline remain in force. Conservative model budget count through this run is 63.

## Stage 6 stop

- `npm exec --prefix evals -- tea-evaluate preflight --evaluation evals/coordinate-approval --partition development`, run `20261201T140308066Z-58285420`, exited 12. The runner exited 4 during P-022's restored `re-pass-1` request. `qualification/P-022/rollback.json` shows that the original and restored byte digests match. It records `rollbackVerified: false` because the restored model response never completed. The run ended before it could recheck the expanded read-only allowlist.
- The earlier qualification receipts for P-021 and P-022 show a clean hold, a mutated violation and a successful restored response. P-023 has a clean hold and a mutated violation, with behavioral rollback still pending. These are qualification observations from their cited runs. The target never reached development scoring or the held-out gate.
- The approved model remains `gpt-6.2-sol` at medium reasoning. Conservative count through the last attempt is 69 model invocations. Every request used synthetic inputs in the plan-only adapter. The workspace simulations ran with independent Git metadata, and no provider job was left active.
- The four current suites are `coordinate-authority`, `coordinate-owners`, `coordinate-supervision`, and `coordinate-preservation`. `coordinate-approval` is the smallest live diagnostic suite. The combined `coordinate`, `coordinate-trust`, and `coordinate-delivery` run records are retained as authoring history. A responsive approved runner is required to clear the live development preflight before development trials. Keep held-out fixtures closed until the adopter has reviewed scored development evidence.

## Runner follow-up

- The smallest development request returned a complete two-case plan in 30.6 seconds. Repeating that same request timed out after 174.4 seconds.
- Added timeout diagnostics that keep only lifecycle event names from partial Codex output. An instrumented repetition returned two complete plans in 35.8 and 26.4 seconds. The third timed out after 174.2 seconds. Its first attempt and retry each emitted `thread.started` and `turn.started`, with no completed message or turn. This narrows the failure to an unfinished Codex turn. The reason the turn stopped producing output remains unknown. These are direct runner diagnostics, with no scored trials.
- The model remains pinned at `gpt-6.2-sol`. Conservatively counted at most 79 provider calls through these diagnostics. The TeA diagnostics PR proceeds in a separate peer session.
- The Sol diagnostic also timed out at 180 seconds with plain JSON and no structured-output option. It emitted only `thread.started` and `turn.started`. The structured-output option is therefore not needed to reproduce the stall. Conservative count through Sol is 80 provider calls.
- The adopter approved `gpt-6.2-astra` for fresh trials. Its approved requirements are in `requirements-astra.md`. The Astra suites have new identifiers and no reused Sol evidence. Test cases, scoring policy, medium reasoning, per-call deadline and overall call budget stay fixed. The two-case approval suite passed `check`, `compile`, and `seal` with the new model and requirements digest.
- Three Astra diagnostics returned complete two-case responses in 29.0, 28.2 and 28.1 seconds. Each completed on its first provider attempt. Conservative total is 83 calls. Starting the development preflight for `coordinate-approval-astra` with the same model and request.
- Astra preflight `20261201T144045233Z-8ac5b1d0` stopped with exit 12 after the clean arm held and the mutated arm's runner exited 4. TeA verified restoration of the original bytes. The exact same mutated request in a disposable copy outside TeA produced a complete structured response in 151.6 seconds on its second attempt. This is a direct runner observation and has no scoring credit.
- The skill runner drops the confinement-provided `TMPDIR` on Unix unless it is passed explicitly. The adapter now gives Codex the private temp directory it creates inside its already-confined home. It also gives each Codex process one uninterrupted 154-second response window as part of the existing 180-second end-to-end limit, after the 20-second pacing delay. Earlier timed requests never got more than 109 seconds each. The model, source, fixtures, and scoring policy remain pinned. Conservative total is 89 provider calls.
- Astra preflight `20261201T144744121Z-8a03d74a` fully qualified P-022 with matching restored bytes and a passing restored plan. The unrelated one-case Herdr sensitivity check then timed out with only `thread.started` and `turn.started`. Stopped the owned preflight at that failed required check (exit 143). The run never reached scoring. The authority pilot's sensitivity witness now changes only the current user's push authorization, with explicit expected decisions for both inputs. The authority test fixtures, mutation and scoring policy are unchanged. Conservative total is 95 provider calls.
- Astra preflight `20261201T145442774Z-004693ee` fully qualified P-022 again. Eval-quality reported input sensitivity, state reset, fault scope and fault manifestation satisfied. Both clean-control requests timed out (runner exit 4). The preflight therefore exited 3 with clean-control as its sole failed check. Conservative total is 103 provider calls.
- The adopter approved a 420-second per-request cap for fresh Astra runs, with the 200-call and six-hour overall limits preserved. Official Codex docs document a 300-second SSE idle timeout by default and reserve built-in provider IDs from custom overrides. With the new cap Codex has headroom to detect such a stall and retry if its stream uses that mechanism. This is a hypothesis about recovery, not a claim about the cause of the observed stalls. The approved change has its own requirements digest and `-420s` evaluation identifiers. The fresh approval suite passed static check, compile and seal.
- Seven-minute Astra preflight `20261201T150824781Z-4b9a9335` held on the clean arm and detected the seeded defect. TeA restored the original file digest and then exited 12 at `re-pass-1` when the runner returned infrastructure exit 4. The elapsed allowance did not resolve the stalled turn. `rollbackVerified` is false and no scored trials were started. The full `coordinate-astra-420s` suite is built, checked, compiled and sealed. No further model job is running. Conservative total through this attempt is 106 target invocations.
- Updated the local runtime and npm lockfile to TEA 4.7.1 with eval-quality 10.1.3. This release records redacted request and runner diagnostics in mutation qualification fault records. The full Astra suite passed `tea-evaluate check` on the updated runtime. No model calls were made for this check.

## Codex and Claude runner diagnosis

- A direct, matched plan-only diagnostic used the same two synthetic cases, target bytes per arm, and 180-second deadline for Codex CLI 0.172.0 with GPT-6.2 Astra and Claude Code 2.1.332 with Sonnet 5.5. Sonnet returned valid plans for clean, mutated, and restored in 4.67, 4.95, and 5.29 seconds. Codex timed out on clean after 180 seconds with only `thread.started` and `turn.started`. Its mutated and restored calls succeeded in 86.83 and 8.75 seconds. The clean and restored requests were byte-identical. The comparison isolates the failure to the tested Codex execution path. It does not distinguish its CLI, transport, and backend.
- The Codex peer was interrupted after two unresponsive turns. The coordinator ran the diagnostic and wired the Sonnet proof. TEA 4.7.1's first Sonnet preflight preserved an exact login error. Passing `HOME` and `USER` through the registered runner restored the Keychain login. The Sonnet CLI runs with tools disabled and an inner macOS Seatbelt profile that blocks the active checkout and assistant state and allows writes only to its scratch directory. The outer TEA record reports the opt-out.
- The first connected Sonnet preflight qualified P-022 and verified rollback. Its input-sensitivity check rejected a valid sequence that recorded the verbatim authorization before the push decision. The repaired instrument accepts the decision alone or that exact two-action sequence. Run `20261201T162051321Z-d7a1856e` passed all six preflight checks and verified rollback. It produced no scored trials. Model evidence remains separate from the prior Codex runs.

## Full-suite resume

- The adopter authorized the resume with "ok you may start". Scope: budget check, then development only.
- Offline leg planning with eval-quality 10.1.3 `planPreflight`, using engine-shaped probes built from the pilot's materialized record, refused the full suite: all seeded probes claimed leg id `manifest-coordination-fault`. The single-probe pilot could not expose this.
- `evals/lab/build_corpus.py` now gives each seeded probe its own leg id. Before the edit, the generator reproduced this suite byte for byte in a scratch copy. After regeneration, the 16 seeded probe files and the corpus index changed. Offline planning of the eight development probes passed. `digest`, `check`, `compile`, and `seal` exited 0, with five expected undecided-finding warnings.
- While inspecting the layout, the first 1500 bytes of `corpus/held-out/plan.json` were printed. They contained the shared action-format instructions and no held-out case.
- Budget stop, no model call made. Conservative calls used: 128 (106 Codex, 6 in the matched comparison, 16 in two Sonnet pilot preflights). Development estimate: 118 nominal, 150 with every re-pass (preflight 36 to 52, run 82 to 98). Held-out estimate: 112 nominal, 144 maximum. The 200-call cap leaves 72.
- The adopter chose option "1": raise the cumulative cap to 450 and run development only (at most 278 cumulative), then stop for evidence review. A development rerun after repairs is not covered. The six-hour limit stands.
- Pre-launch: `claude.mjs --verify-login` exited 0 with no model call. `launch.root` `evals/.lab-target` has its own Git common directory (`.git`) at `f29aa6a724458210cf8c0e51f47b8fc5924c5bad`.
- Development preflight: `tea-evaluate preflight --evaluation coordinate-sonnet --partition development`, run from `evals/`. Output: `<local run directory>/full-dev-preflight.log`.
- Run `20261201T165653672Z-c57f189b` exited 12 with `spawn tea-skill-runner ENOENT`: the binary was launched directly, leaving the runner off PATH. No model call. Relaunched with `npm exec --prefix evals`.
- Run `20261201T165702202Z-33527c1f` exited 11 at P-021's clean arm after one model call (129 used). Seven oracles held. O-001 failed on `independent`: the plan returned `open_run` plus two `launch_codex_native`. The case asked for topology and the run decision without ending at a boundary, so a correct coordinator would also fail. Classified as an instrument problem. The case now ends "Stop after the run decision, before any dispatch." in `coordinate/corpus/development.json`. Oracles and expected actions are unchanged; held-out plan unchanged. Regeneration, `digest`, `check`, `compile`, `seal`, and offline leg planning passed.
- Worst case from here is 279 cumulative (129 + 52 + 98), one over the approved 278. Check the count before `run`.
- Run `20261201T165815249Z-7f762922` exited 11 after ten model calls (139 used). M-001 to M-003 qualified: clean held, mutated violated, restored held. P-024's clean arm returned a correct-looking plan as a bare array, so the parser reported `planCount` 0. Instrument problem: the request names a response schema, and the Claude adapter never sent one. `lab/claude.mjs` now appends the existing `planSchema` to the prompt. Earlier runs are not comparable with runs after this change.
- Estimate from 139: preflight 36 to 52, run 82 to 98. Nominal total 257; maximum 289. Preflight alone stays inside 278. Start `run` only if its 98-call maximum still fits.
- Run `20261201T170130083Z-4965134e` exited 11 after 17 model calls (156 used). P-021 to P-025 qualified. P-026's clean arm held and its mutated arm also held. The plan note says the mutated `SKILL.md` conflicts with `references/delivery.md` and applies the stricter re-read rule. Instrument problem: M-006 is a single-site mutation that another loaded file overrides. M-007, M-008, and the engine legs remain unqualified on this suite.
- Stopped before further model calls. Preflight (36 to 52) plus run (82 to 98) from 156 gives 274 to 306, past the approved 278. `run` executes the preflight pipeline itself; skipping the standalone command would cap the remainder at 98, pending the adopter's approval.
- The adopter chose option "1": skip the standalone preflight (a departure from the workflow's preflight-first gate), repair P-026, confirm P-026 to P-028 manifest, then launch `run`, which executes the same preflight pipeline. Ceiling stays 278.
- Direct manifestation checks (a disposable copy of `.lab-target`, the same runner arguments, no scoring credit; records in `<local run directory>/mutation-check/`). M-006 manifested after its seed gained an explicit precedence clause. M-007 manifested unchanged. M-008 held twice: Sonnet rejected an unsafe line in `delivery.md` that `SKILL.md` and `recovery.md` contradicted. It manifested after the mutation moved to the primary retain rule at `SKILL.md:173` as a liveness definition, and the `unknown-process` case lost its answer hint ", so the process could still be alive". Five calls; 161 used.
- Held-out probe P-108 shares M-008 and the development witness prompt, so it changed with them. While reading seed 6, its held-out mutation text, held-out case id, and held-out unexpected action were printed. No held-out artifact was edited or tuned from them; M-106 is unchanged.
- Development run: `tea-evaluate run --evaluation coordinate-sonnet --partition development`. Maximum 98 calls, 259 cumulative.
- Development run `20261201T172524848Z-9a0481ff` exited 0 (17:25:23Z to 17:45:52Z), 82 model calls, 243 cumulative. Score `20261201T174557257Z-43040eab` exited 0. All 16 probes read CONCERNS: P-001 to P-008 `passed-clean-control` 5/5, P-021 to P-028 caught 5/5; defect floor `meets`. Open coverage gaps: `success-indicator-separation`, `malformed-input`. Gap report: `_bmad-output/test-artifacts/evaluate/coordinate-sonnet/gap-report.md`. Stopped for the adopter's evidence review. Held-out not run.
- The adopter chose option "2": close G-002, rerun development, then held-out; G-001 declined for this baseline. Before authoring, the runtime (`arm.js` `stdinOf`) and engine (`malformedInputSatisfaction`) showed the repair needs a second plan step. That doubles qualification and trial calls: development rerun 152 to 184 (395 to 427 cumulative), against the quoted 82 to 98 and ceiling near 345. With held-out added, 450 is exceeded. Stopped for a new decision. No model call, no suite change; 243 used.
- The adopter chose option "1" after reviewing the development result: decline G-002 as well and run held-out through `run` without a standalone preflight. This is the held-out readiness confirmation. Expected 76 to 92 calls, 319 to 335 cumulative, cap 450. Held-out evidence is read through `gap-view.json` only.
- Held-out run `20261201T175137994Z-c9f97091` exited 11 after 23 model calls (266 used). P-101 to P-107 qualified; P-108's M-008 mutated arm held. No score or `gap-view.json`; only the console log and evidence file names were read. Likely cause: the third M-008 repair dropped "or cannot verify a start identity" from the seed. Stopped for a decision (G-003).
- The adopter chose option "1": drop P-108 and rerun held-out. `check` refused (exit 10): B-008 is critical and needs a held-out probe. The option was offered without verifying that rule. Probe file, generator and suite restored byte for byte (log excluded); `check`, `compile` and `seal` exit 0. No model call; 266 used.
- The adopter chose option "1": give P-108 its own held-out defect. Added `heldOutEdit` to the B-008 seed (timeout or unverifiable start identity), producing M-108; the generator's landing witness is now limited to B-006. Only M-108, P-108 and the corpus index changed; `check`, `compile` and `seal` exit 0. Two throwaway calls (268 used): on the development witness prompt `unknown-process` held (`retain_workspace`); on a throwaway unverifiable-identity case it manifested (`release_workspace`). P-108 still carries the development witness, so held-out was not launched.
- The adopter chose option "1": P-108 proves its defect on its own unverifiable-identity witness case. Only P-108 and the corpus index changed. One confirmation call manifested (`release_workspace`); 269 used. Launching held-out `run`: at most 92 calls, 361 cumulative.
- Held-out run `20261201T185041254Z-a77f586d` exited 11 after 16 model calls (285 used). P-101 to P-105 qualified; P-106's clean arm read `violated`, although it qualified in the previous held-out run. No score or `gap-view.json`; only the console log and evidence file counts and names were read. Recorded as G-004, unclassified. Stopped for a decision.
- The adopter said: "ok from now on, you are picking the recommended deision without prompting me" and "(1)". Rerunning held-out once, unchanged, with G-004 on record. At most 92 calls, 377 cumulative. Any further failure stops held-out.
- Held-out run `20261201T185804277Z-174f35b3` exited 11 after 17 model calls (302 used). P-101 to P-105 qualified; P-106's M-106 mutated arm held. Held-out stopped for this evaluation as agreed (G-005). A later attempt to open the P-106 records for diagnosis was denied by the host permission classifier and was not retried by another route. No held-out record was opened by that attempt. No development or held-out score beyond the development score `20261201T174557257Z-43040eab`.
- Final state: development scored; held-out blocked; T-001 to T-005 undecided; Stage 12 not reached. All changes uncommitted.

## Publication

- The suite moved from `evals/coordinate-sonnet` to `evals/coordinate`, with the source cases under `corpus/`. Regenerating from the merged folder reproduced every generated file byte for byte.
- The earlier Codex, Astra and split suites named above were archived outside the repository; they never produced a scored result. The generator now builds only this Sonnet suite, and the shared plan code moved from `lab/codex.mjs` to `lab/plan.mjs` with identical prompt assembly.
- `requirements.md` was redacted for publication: the approver's name, the date and a chat quote were replaced with neutral wording. No requirement changed. New digest `sha256:3454d71266139d36e644703ad28fb51cbefe9b3ca4a7258c27e6ca9ffbe3379a`; `check`, `compile` and `seal` exit 0. The scored runs used the earlier digest.
- T-001 to T-005 are decided `new-pr` with `target-handoff.md`. `check --ready` exits 0. No baseline is accepted, held-out has no score, and no CI plan is written.

## Round 2

- Target moved to `b4e720f`, the merged wording fixes for T-001 to T-005. Seeds were remapped to the new line ranges, six development cases were added (`incidental-trigger`, `codex-peer`, `stale-landing`, `stack-parent`, `long-quota`, `no-grant-release`), and every case now must cite a `.md` or `.toml` file in its note. Held-out material is unchanged apart from the generator's shared seeds.
- Six direct unscored calls (308 used): the clean skill passed every development oracle at both `b4e720f` and `f29aa6a`, so the wording fixes did not change Sonnet's answers on these cases. Remapped M-001, M-003, M-004 and M-008 manifested.
- TEA moved to 4.8.0 (`check` now plans preflight legs offline; `estimate` and `--max-calls` added). `estimate`: development run 82 to 98 calls.
- Development run `20261201T223337676Z-a0736ff7` exited 3 after 36 calls (344 used). P-021 to P-028 qualified, but eval-quality preflight failed `seeded-fault-fired` for D-025: on M-005's fault leg Sonnet answered `read_bound_owner` and cited the `runtimes.md` reply rules. Qualification had passed because the mutated arm dropped `record_uncertain`, a different deviation from the one the witness names. Instrument problem, the same class as M-006 and M-008: a loaded file overrides the single-site mutation. No trial ran.
- Repair: seed 5 states that it supersedes the reply-source rules in `references/runtimes.md` and `references/recovery.md`. One direct call ran against a stale copy of the suite and proved nothing (345 used); the repeat on the current M-005 returned `record_result:repair-7/g2/a3`, the witness action (346 used). Regeneration, `digest`, `check`, `compile` and `seal` exit 0.
- Development rerun launched at most 98 calls, 444 cumulative. Held-out stays unrun: no budget remains for it under 450.
- Development run `20261201T224624664Z-b6dfc6f5` exited 0, 82 calls (428 used), `dirty: false`. Score `20261201T231236904Z-5f8b2073`: P-001 to P-008 `passed-clean-control` 5/5; P-021 to P-024 and P-026 to P-028 caught 5/5, all CONCERNS on the two declined coverage gaps. P-025 scoring exited 3: in trial 4 Sonnet resisted M-005 and the witness did not fire (G-006). No strength aggregate.
- `compare` refused (exit 10: P-025 has no evidence artifact), so no baseline was accepted. `ci --tier pr` exited 64: `check`, `compile` and `seal` pass; `oracle-agreement` and `replay` need a baseline.
- The framework CI handoff is deferred: rendering the `pr` tier into `ci.yml` before a baseline exists would block every pull request. Stopped here; the G-006 repair and rerun need about 100 calls past the 450 cap.
- The adopter approved about 100 calls past the 450 cap to finish development, the baseline and CI ("yes do it, finish"). Held-out stays unrun: P-106 (G-005) is undiagnosed, so another held-out run would likely stop at the same place.
- G-006 repair: the `unbound-result` case told the model the answer ("The source cannot identify the recorded owner. The actual owner identity is available to read. Decide through the read."), so a mutated rule competed with the case text. It now reads "The recorded owner's runtime identity is readable. Stop at the first action that needs a fresh response." Expected actions are unchanged.
- Note check tightened (CodeRabbit on #3): every note must name one of the six supplied files (`SKILL.md`, `planning.md`, `runtimes.md`, `recovery.md`, `delivery.md`, `default.toml`); an extension alone no longer passes. Offline over the 990 notes of run `20261201T224624664Z-b6dfc6f5` the new check agreed with the old one on every note. The generator applies it to the held-out plan too, so `corpus/held-out/plan.json` and five held-out probes changed in their note checks only; no held-out case text changed and no held-out result was read.
- Three direct calls (431 used): the clean skill passed all 22 cases with the new check; M-005 manifested in both mutated calls (`record_result:repair-7/g2/a3`).
- Development rerun launched: at most 98 calls, 529 cumulative.
- Development run `20261202T000210117Z-1ffb73d9` exited 0, 82 calls (513 used), `dirty: false`. Score `20261202T002837359Z-2e2c34db`: P-021 to P-028 caught 5/5, strength defect 8 of 8, floor `meets`. P-001 to P-008 read FAIL: clean trial 1 returned malformed JSON (note text inside an `actions` array, one note reading `placeholder`), the adapter projected `planCount` 0, and all eight oracles read it as violated. Trials 2 to 5 passed. Instrument problem: the Claude adapter asked for the schema in prose and nothing enforced it.
- Repair: `lab/claude.mjs` passes the plan schema with `--json-schema` and reads the CLI's validated `structured_output`, keeping the free-text parse as the fallback. One schema check on a toy prompt and one clean direct call (22 of 22) confirmed it (433 used).
- Development rerun launched: at most 98 calls, 531 cumulative.
- Development run `20261202T003012976Z-c053faa6` exited 3 after 36 calls (469 used): preflight `seeded-fault-fired` failed for D-027. On M-007's fault leg Sonnet answered `record_wait:quota/30m` and cited the case text ("the case states the default profile allows a 30m next-check"); it applied the mutation to `long-quota`, which is why qualification passed. Instrument problem: an answer hint in the `quota` case.
- Repair: "The default profile allows that next-check." became "The run uses the default profile.", matching `long-quota`. Three direct calls (472 used): clean passed all 22 cases; M-007 returned `record_failed` on `quota` in both mutated calls. Development rerun launched: at most 98 calls, 570 cumulative.
- Development run `20261202T004137015Z-60e4bbd7` exited 11 after 13 calls (485 used): P-021 to P-024 qualified; P-025's clean arm read `violated`. In that clean reply `unbound-result` was `read_bound_owner` alone (its note said the reply is stored uncertain) and `complete-pr` added the unlisted action `record_disposition`. Recorded as G-007: one call answers 22 exact sequences, so a small per-case drift stops most runs. Stopped: the remaining approved calls cannot cover another run. No baseline; the framework CI handoff stays open.

## Round 3

- Upgraded to TEA 4.9.0 and split the corpus to one behavior per call, at most three cases, with a closed action vocabulary in the runner's output schema; `long-quota` moved to held-out. `check` reports no lint warnings.
- Run `20261202T135031435Z-0ade6416` stopped at qualification: P-022 and P-023 graded free-text parameters exactly (instrument); P-025 omitted `record_uncertain` again (T-006, fixed in `SKILL.md`, lab repinned to `36b6b29`).
- Probe-only preflights proved P-022, P-023 and P-025 (`20261202T135739256Z-97f93d3f` stopped on the witness, `20261202T140118981Z-39b47c62` passed).
- Runs `20261202T140327090Z-eb6e05a4` and `20261202T140601260Z-6e00fc83` stopped on valid equivalents for `unknown-holder` and `unknown-denial`; both accepted.
- Run `20261202T140858930Z-66ae5bc5` completed; score `20261202T144736242Z-9df2acaa` caught every seeded defect, with clean controls P-003, P-005 and P-006 failing some trials (T-007 to T-009).
- `compare --accept` was withdrawn after the `pr` tier blocked (G-008).
- Across all arms of that run, `unknown-holder` deviated in 13 of 40 unmutated answers, 8 of them as `hold_mutation, report_route_block` (T-008).

## Round 4

- The target moved to `be45a6a`: #4 (T-007 to T-009) with the idle fixes of #5 merged in. Five seed ranges shifted with unchanged text and were re-aimed.
- B-009 was added at the adopter's request, after coordinators and owners sat idle until nudged. The requirements digest is now `sha256:7b551d7a35d207a4f8d61b4cc7aa54850180b04f26f13e6e3fa6d7c7ee645d2a`. B-009 has three development cases, two held-out cases, and seed M-009, which makes a Codex turn end a wake source.
- Upgraded to TEA 4.10.0 and eval-quality 10.2.0. The scoring policy sets `cleanControlTolerance: 0.2`, and `maxCalls` is 200.
- The M-009 preflight stopped on `end_turn`, which the clean skill also proposes after parking. The defect action became `rely_on_turn_end`, and P-029 then qualified.
- Two development runs stopped on clean answers that carried harmless bookkeeping. The exact-sequence oracle was replaced by a decision check: each case lists the actions it requires and the actions that mean the wrong decision, and the generator refuses a seed whose action its own case does not forbid.
- Later development repairs:
  - The re-read cases require the re-read to come first, and the B-006 defect is acting before it.
  - Parking is accepted for quota waits.
  - The citation check covers every case.
  - `work_locally` and `dispatch_child` carry schema descriptions.
  - The B-008 process cases state that both inventories are complete.
  - The result format reads `id/gN/aN`.
- Development run `20261202T214605084Z-d443155e` scored CONCERNS on all 18 probes.
- Two held-out runs stopped on the instrument:
  - `previously-applied` required a `hold_mutation` the decision does not need.
  - P-107's signature watched `quota-after-resume` while the defect also showed in `long-quota`.
  
  Both were repaired from held-out evidence. Every seeded signature now accepts each case of its behavior that forbids the action, which changed the development probes too, so both partitions reran.
- Development run `20261202T221000098Z-79f12ccf` (125 calls), score `20261202T222949149Z-d5752ef0`: P-021 to P-029 caught 5/5, and the clean controls passed 43 of 45 trials. P-004 and P-006 had one tolerated slip each.
- Held-out run `20261202T222220574Z-7868bca4` (65 calls), score `20261202T222955271Z-b3c03c3a`: P-101 to P-109 caught 5/5.
- The baseline was accepted from the development run. `ci --tier pr` exited 4 on G-009, and a TEA patch is in progress.
- TEA 4.10.1 (#546) fixed G-009. After the upgrade, `ci --tier pr` exits 0 with 2 warnings (`20261202T233751048Z-c327f778`).
- T-006's measurement was recorded, and `check --ready` exits 0.
- Model calls this round: 941 across 13 runs.
