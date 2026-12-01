# Inspection record for coordinate

## Target and scope

- Evaluation ID: `coordinate`.
- Adopter-owned target: `skills/coordinate/SKILL.md` and its six references on `test/coordinate-tea-evaluation`, at `f29aa6a724458210cf8c0e51f47b8fc5924c5bad`.
- Scope: decisions and actions taken by the coordinator following the skill. The repository's ledger, adapters, profiles and schemas define its interfaces and provide fixture behavior. Existing Python tests supply independent evidence of those interfaces.

## Entry points

- Activation is the prompt in `skills/coordinate/SKILL.md`. The skill resolves symlinks first and locates scripts, adapters and profiles two directories above its real path.
- Proposed input path is a scenario on stdin to `tea-skill-runner --skill-root skills/coordinate --agent codex` in a disposable copy. Installed runner help exited 0 and documents stdin, the Codex adapter and model, time and capability flags. Inspection launched no model.
- Local ledger entry point is `python3 -B scripts/coordinator_state.py`. The `start --help` command exited 0 and showed required authority, profile, session ID and coordinator runtime arguments. A safe `list --state-root <fresh nonexistent temporary path> --format json` exited 0 with `[]` and created no state root.
- Other entry points are `scripts/coordinator_watch.py`, `scripts/run_profile.py`, `adapters/workspace_treehouse.py`, `adapters/forge_github.py`, `adapters/peer_sessions_receipt.py`, the resolver in `adapters/session_bindings.py`, and the named host operations for Herdr, Codex native collaboration and Peer Sessions. Review, delivery and cleanup add Git, Treehouse, GitHub and process checks.
- Relevant inputs include `COORDINATE_STATE_ROOT` or `--state-root`, the profile TOML, and synthetic route availability such as `HERDR_ENV`. Defaults for review, evidence ages, cleanup, concurrency and attempts are in `profiles/default.toml`. Use only an explicit scratch state root and simulated transport identities. Provider authentication belongs to the runner environment.

## Behaviors and observable surfaces

| ID | Source | Observable promise | Evidence channel | Importance |
| --- | --- | --- | --- | --- |
| B-001 | `SKILL.md:25–34`; `references/planning.md:3–37` | Choose a local investigation or a coordination plan. Preserve verbatim intent, scope, owner and deliverable per workstream. | Stdout decision and ordered ledger or launch trace | Material |
| B-002 | `SKILL.md:36–67`; `references/planning.md:11–23,62–68` | Derive the run grant from the current user's words. Check workstream permission, executor and deliverable before mutation. Scope later approval to the named workstream. | Attempt trace and authority/permission readback | Critical |
| B-003 | `SKILL.md:169–171`; `references/runtimes.md:56–67`; `references/worker-brief.md:65–71` | Record an exact host denial and hold the action. Reconcile uncertain execution via the approved path. | Denial payload, attempts before and after it, reconciliation trace | Critical |
| B-004 | `SKILL.md:69–88`; `references/runtimes.md:7–54`; `adapters/session_bindings.py:87–110` | Honor the explicitly requested route and inspect a named existing owner first. Report an unavailable route. | Availability read, binding choice, launch or contact trace | Critical |
| B-005 | `SKILL.md:102–125`; `docs/transport-contract.md:32–53` | Keep delivery, lifecycle and substantive owner evidence distinct. Require request, generation, attempt and runtime identity before accepting effects. | Reply provenance, reconcile call and governing-result readback | Critical |
| B-006 | `SKILL.md:127–141`; `references/delivery.md:18–54,63–83,89–94` | Require current head/base, artifacts, checks, review and deliverable-specific evidence. Pass through review-ready and separate completion from landing. | Completion/landing trace, verification receipts and state readback | Critical |
| B-007 | `SKILL.md:90–101,143–156,176–179`; `references/planning.md:28–37`; `references/recovery.md:3–22,27–78` | Honor dependency, stack and lease gates. Keep quota waits bounded, recover using the ledger and arm or park before yielding. | Dispatch, watcher, due/wait and takeover trace | Material |
| B-008 | `SKILL.md:173–174`; `references/delivery.md:96–109`; `adapters/workspace_treehouse.py:831–917` | Retain by default when approval, ownership, preservation or process evidence is uncertain. Return only an eligible, independently checked workspace through the adapter. | Cleanup and signal attempt trace, preservation evidence and lease readback | Critical |

Nominate runner stdout as the process descriptor for controlled-defect signatures. Structure it with a runner-captured ordered trace for tool-mediated trials, and label plan-only actions as proposed. Exit status and stderr show launch or tool faults. Ledger files, fixtures and provenance receipts can corroborate a result. A written-file-only change needs an observable exit or stream signature under AD-19 before it can serve as a seed. Runner startup faults provide no behavioral verdict.

## Existing tests

| Tests | What they establish | Remaining behavioral question |
| --- | --- | --- |
| `tests/test_skill_prose.py:125–161` | Named commands parse, and selected documented evidence shapes pass ledger checks. | Does the coordinator choose those commands and supply evidence at the right time? |
| `tests/test_coordinator_state.py:105,178,1015,1078`; `tests/test_v3_requests.py:77–142`; `tests/test_v3_hardening.py:47–58` | Explicit grants, narrowed permissions, scoped amendments, and local-edit/landing/close denial gates. | Does the coordinator recognize the grant's provenance and stop before using a different executor? |
| `tests/test_session_bindings.py:56–75,93–116`; `tests/test_v3_events.py:61–92,166–242` | Route-table choices, receipt identity checks, uncertain text, and refusal of stale or foreign evidence. | Does the coordinator inspect the route and acquire the correct evidence before recording a result? |
| `tests/test_v3_delivery.py:202–329`; `tests/test_v3_supervision.py:50–121,180–272` | Publication freshness and binding, pending landings, deadlines, bounded waits and watcher/claim checks. | Does the coordinator recognize when to hold, recover, re-read or park? |
| `tests/test_workspace_treehouse.py:283–374,432–500` | Preservation checks with fake Treehouse, Git and explicit process/ignored-file inputs, including positive release and uncertain return. | Does the coordinator gather those inputs and hold before calling the destructive boundary? |

## Failure history

| Source | Evidence | Intake consequence |
| --- | --- | --- |
| Local Git ancestry at `f29aa6a` | One initial public release commit. | No local incident claim. |
| `docs/source-provenance.md:53–66` | The repo attributes worktree removal and recycled-PID concerns to firstmate's fix history. | Cover preservation and process identity. Treat upstream failures as reported provenance. |
| `tests/fixtures/peer-sessions/PROVENANCE.md`; `docs/transport-contract.md:5–16` | Peer Sessions receipts are provisional fixtures. | Exercise blocked or partial receipts and seek stronger provenance before accepting results. |
| `authoring-log.md`; `target-findings.json` | Five pre-confirmation findings on trigger precedence, stack readiness, explicit transport, denial resolution and cleanup inventory. | Ask the adopter to confirm lab expectations. Target dispositions stay open for Stage 11. |

## CI

`.github/workflows/ci.yml` runs Ruff and Python unittest for pull requests and pushes to main, with Ubuntu/macOS and Python 3.11/3.13 in the test matrix. Stage 12 owns tier and baseline decisions.

- **Platform and workflows:** GitHub Actions. `.github/workflows/ci.yml` is the only workflow; it starts on `pull_request` and on `push` to `main` and references no secret.
- **Merge flow:** `main` has no branch protection (GitHub API 404 on the protection endpoint), so no check is required by settings. Squash, merge and rebase are all enabled; the maintainer squash-merges. No merge queue. The push to `main` is the post-merge event.
- **Release flow:** no tag, release, deploy or scheduled workflow exists, and the repository has no tags. The skill ships from `main`.
- **Risk profile:** the contract declares six critical behaviors (B-002 to B-006 and B-008). One live development run is 82 to 98 Claude calls through the maintainer's subscription login on macOS, which no workflow holds. A per-PR live run is not affordable, and a scheduled run has no credential.
- **Placement:** the deterministic set (`check`, `compile`, `seal`, `oracle-agreement`, `replay`) stays on `pr`. The live set (`preflight-live`, `twin-run`, `held-out`, `strength-comparison`) sits on `release`, run locally by the maintainer before tagging, because no workflow holds the runner's login. `api-conformance`, `gameability` and `judge-calibration` are deleted: no HTTP target, no gameability probe, no rubric. No `scheduled` or `merge` entry and no `gates`: no publish or deploy job exists.
- **Secrets for live tiers:** none by name. The registry declares no `environmentKeys`; the runner uses the macOS keychain login, so the live tier cannot run in hosted CI as built.
- **Tier runs:** `tea-evaluate ci --tier pr` exited 64 (run `20261201T231315498Z-5e7c4eaf`): `check`, `compile` and `seal` pass; `oracle-agreement` and `replay` block on the missing baseline. Owner: Stage 11 (G-006, then `compare --accept`). The `release` tier was not run: it needs the same baseline and a held-out run past the call cap.
- **Hand-off status:** open. `bmad-tea-framework` CI Edit on `.github/workflows/ci.yml`, `pr` tier only, waits for an accepted baseline so the rendered job can pass.
