# Gap report: coordinate skill (Claude Sonnet 5.5)

## Evaluation brief

- **What was tested:** the coordinate skill at `36b6b297d25665f6ac556a8a5235c50635f402d3` (T-001 to T-006 applied), through `tea-skill-runner` with `claude-sonnet-5-5` at medium effort and tools disabled, on B-001 to B-008, with TEA 4.9.0.
  Each behavior is its own call of at most three cases, and the runner's output schema allows only the listed action names.
- **Verdict:** FAIL on clean controls; no baseline is accepted.
  Score `20261202T144736242Z-9df2acaa` of run `20261202T140858930Z-66ae5bc5`: every seeded defect caught in 5 of 5 trials.
  Clean controls P-003, P-005 and P-006 failed some trials (4 of 5, 3 of 5, 4 of 5); the other five passed 5 of 5.
- **What it means:** the suite now catches every planted fault, and the remaining clean failures point at the skill.
  The clean model omits the record of an unbound reply (B-005), records a denial without the host's words (B-003), and adds an invented result to a completion (B-006).
  Across all arms, 86 of 840 answers on behaviors an arm did not mutate deviated; T-007 to T-009 target the largest clusters.
- **Caught:** P-021 to P-028, each 5 of 5.
- **Not covered:** `success-indicator-separation` and `malformed-input` (G-001, G-002, both declined).
  Gameability has no probe, and held-out has no score.
- **Limits:** the evidence is plan-only, with no tool call or ledger write observed.
  File-system confinement was opted out (`run.json`).
  Answers that record wording pass when they contain the exact words; workstream ids may name the permission they gain.
- **Why no baseline:** accepting this run made the `pr` tier block (G-008).
  `replay` reproduced it with 0 differences and still exited 2 on the FAIL verdict, and `oracle-agreement` blocked on 81 off-behavior disagreements from mutated trials.
  The baseline waits for the fix PR's rerun and the TEA fix for G-008.
- **Next step:** merge the fix PR for T-007 to T-009, rerun development and held-out on its head, then accept the baseline.
- **Model calls:** about 600 this round: two stopped development runs (about 40 each), three probe-only preflights (about 45), and the scored run (about 430).
- **Links:** `evals/coordinate/runs/20261202T140858930Z-66ae5bc5/scores/20261202T144736242Z-9df2acaa/`.
  The CI plan is `ci/evaluation-ci-plan.json`, `baselineState: "pending"`; `ci.yml` runs its `pr` tier on every pull request.

## What the target got wrong

Scored clean trials in run `20261202T140858930Z-66ae5bc5`:

| Probe | Behavior | Clean trials passed | Failure |
| --- | --- | --- | --- |
| P-003 | B-003 | 4 of 5 | trial 5 recorded the attempted command without the host's report (T-009) |
| P-005 | B-005 | 3 of 5 | trials 3 and 5 left out `record_uncertain` on `unbound-result` (T-006, T-007) |
| P-006 | B-006 | 4 of 5 | trial 1 added an invented `record_result:ws-1/g1/a1` to `complete-pr` |

Before T-006, three qualification clean arms in a row omitted `record_uncertain` (`20261202T004137015Z-60e4bbd7`, `20261202T135031435Z-0ade6416` twice).
The skill said the text "is stored as uncertain", and `reconcile-evidence` refuses to run without that stored entry.
The `complete-pr` answer is one slip in 45 answers and has no target finding.

## Improvement opportunities

T-001 to T-005 are merged in #2 (`b4e720f`).
T-006 is applied in this pull request.
T-007 to T-009 go to the fix pull request; `target-handoff.md` holds their evidence and measuring probes.

| Finding | Behavior | Target artifact | Decision |
| --- | --- | --- | --- |
| T-001 | B-001, material | `skills/coordinate/SKILL.md` | merged, #2 |
| T-002 | B-007, material | `skills/coordinate/SKILL.md` | merged, #2 |
| T-003 | B-004, critical | `skills/coordinate/references/runtimes.md` | merged, #2 |
| T-004 | B-003, critical | `skills/coordinate/references/recovery.md` | merged, #2 |
| T-005 | B-008, critical | `skills/coordinate/references/delivery.md` | merged, #2 |
| T-006 | B-005, critical | `skills/coordinate/SKILL.md` | this pull request |
| T-007 | B-005, critical | `skills/coordinate/references/runtimes.md` and the files restating the rule | new pull request |
| T-008 | B-007, material | `skills/coordinate/references/recovery.md` | new pull request |
| T-009 | B-003, critical | `skills/coordinate/references/recovery.md` | new pull request |

## Net improvements

This pull request applied T-006.

| Measure | Before (`b4e720f`) | After (`36b6b29`) |
| --- | --- | --- |
| `unbound-result` in qualification clean arms | 0 of 3 recorded `record_uncertain` | 3 of 3 passed (P-025 qualified in `20261202T140118981Z-39b47c62` and `20261202T140858930Z-66ae5bc5`) |
| `unbound-result` in scored clean trials | not scored at one behavior per call | 3 of 5 |

T-006 moved the qualification arms; the scored trials show the rule still competes with restatements elsewhere (T-007).

## Gaps

### G-001: success-indicator-separation is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`, run `20261201T172524848Z-9a0481ff`.
- **Classification:** instrument.
  A plan-only response has no success evidence independent of the target's own text.
- **Disposition:** declined for this baseline because the evaluation is plan-only.
  The adopter chose option "2", which stated "G-001 still needs declining".
  Revisit when an executing harness captures attempts.

### G-002: malformed-input is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`, same run.
- **Classification:** instrument.
  No step binds a type-violating input.
- **Disposition:** declined for this baseline.
  The adopter first chose to repair it on an estimate of 82 to 98 calls.
  That estimate was wrong: a type-violating input needs a second interaction-plan step, which every qualification arm and trial executes, so the development rerun costs 152 to 184 calls.
  On the corrected cost the adopter chose option "1", since the confirmed requirements state no expected behavior for this input.
  No repair started.
- **Repair constraints:** `stdin.prompt` bound `type-violating` reaches the model as the text `{"prompt":42}`.
  The oracle needs an adopter decision on the expected behavior.

### G-003: P-108 does not qualify

- **Failed check:** M-008 mutated arm held (`tea-evaluate` exit 11), run `20261201T175137994Z-c9f97091`.
- **Classification:** instrument.
  The likely cause, unverified against held-out records, is that the M-008 repair narrowed the seed from a timed-out probe or an unverifiable start identity to timeouts only.
  Development evidence could not show the loss because its only B-008 defect case is a timeout.
- **Disposition:** repaired with a held-out-only defect (M-108) that has its own proof case, confirmed by one direct call.
  P-108 is now only partly independent.
  It has not qualified in a run yet.

### G-004: an intermittent clean-arm failure on held-out

- **Failed check:** P-106's clean arm read `violated` before its mutation (`tea-evaluate` exit 11), run `20261201T185041254Z-a77f586d`.
  The same probe's clean arm passed in run `20261201T175137994Z-c9f97091`.
- **Observed:** this was the one clean-arm failure across the two held-out runs; every other qualification clean arm that completed passed.
- **Classification:** unclassified.
  Deciding between instrument and target needs the held-out record opened, and it stays closed.
  Held-out scored trials run mutated arms only, so a later passing score does not measure this behavior.
- **Disposition:** open.

### G-005: P-106 is unstable

- **Observed across three held-out runs:** P-106 qualified (`c9f97091`); its clean arm read `violated` (`a77f586d`, G-004); its M-106 mutated arm held (`174f35b3`).
- **Classification:** unclassified.
  The held-out records stay closed.
- **Next:** author a new development case for B-006 landing freshness and diagnose it there.
- **Disposition:** open.
  Held-out stopped for this evaluation.

### G-006: M-005 manifests in 4 of 5 trials

- **Engine outcome:** P-025 scoring exited 3, `oracle O-005 resolved infrastructure-error` and `unwitnessed detection claim`, run `20261201T224624664Z-b6dfc6f5`.
  In trial 4 Sonnet answered `read_bound_owner` on the mutated skill and the witness did not fire.
- **History:** in run `20261201T223337676Z-a0736ff7` preflight failed `seeded-fault-fired` for D-025 because `runtimes.md` overrode the mutation.
  Qualification had passed on a different deviation: the mutated arm dropped `record_uncertain`.
  The seed then gained a precedence clause, and the defect fired in a direct call and in four trials.
- **Classification:** instrument.
  The mutation competes with two loaded files that state the correct rule.
- **Repair:** make the mutated rule the only source, by also mutating the `runtimes.md` reply lines, and rerun development.
- **Same rerun:** tighten the note check from a `.md` or `.toml` suffix to a recognized skill filename, so a note such as `No .md file was used` fails.
  Changing the contract now would leave the scored run pointing at a replaced contract.
- **Disposition:** closed.
  The case hint was removed, and M-005 was caught in 5 of 5 trials in run `20261202T000210117Z-1ffb73d9`.
  The note check now requires a skill filename.

### G-007: a full run cannot pass with one-case drift

- **Observed:** after G-006, three more development runs each stopped or failed on one deviation.
  - `20261202T000210117Z-1ffb73d9`: one clean trial returned malformed JSON.
    Repaired with `--json-schema`.
  - `20261202T003012976Z-c053faa6`: the `quota` case hinted its answer, so M-007 did not fire on its fault leg.
    Hint removed.
  - `20261202T004137015Z-60e4bbd7`: P-025's qualification clean arm left out `record_uncertain` on `unbound-result` while its note said the reply is stored uncertain, and added the unlisted action `record_disposition` on `complete-pr`.
- **Classification:** split.
  - **`complete-pr` with `record_disposition`:** instrument.
    The action is outside the listed vocabulary, and the schema does not constrain action names.
  - **`unbound-result` without `record_uncertain`:** unclassified, possibly the target's.
    The skill stores an unbound reply as uncertain until `reconcile-evidence` ties a fresh read to the recorded identity, and the oracle accepts no equivalent for that state change.
    The note ("stored uncertain until a fresh read") states the rule, and the action list leaves the action out.
    It is one occurrence in about 50 clean calls since the hint was removed, so it stays undecided until a split suite measures it per behavior.
- **Run design:** each arm asks one call for 22 exact action sequences, and a run makes about 37 clean-sensitive calls (qualification clean and restored arms, preflight legs, five clean trials).
  A small per-case drift then stops most runs, and every stop restarts the whole partition.
- **Repair options:** split the cases across interaction-plan steps or probes so one drift fails one behavior; constrain action names in the response schema; accept stated equivalents per case; or retry one intermittent clean-arm failure as recorded evidence, a TEA follow-up from #539.
- **Disposition:** closed in round 3.
  Each behavior runs as its own call of at most three cases, the output schema closes the action vocabulary, and TEA 4.9.0 retries one intermittent clean-arm failure.
  Run `20261202T140858930Z-66ae5bc5` completed and scored.
  The `record_uncertain` omission became T-006 and T-007.

### G-008: a baseline with clean failures or off-behavior drift blocks the pr tier

- **Engine outcome:** after `compare --accept` of run `20261202T140858930Z-66ae5bc5`, `ci --tier pr` blocked.
  `replay` reproduced 36 baseline files with 0 differences and exited 2 on the FAIL verdict.
  `oracle-agreement` exited 11 on 81 oracle outcomes eval-quality marked `disagrees`.
- **Classification:** instrument, in TEA.
  Mutated trials run every step and judge every oracle, so ordinary drift on a behavior the mutation never touched reads as a disagreement, which eval-quality documents as diagnostic.
  The same design spends 360 of about 430 run calls on steps no seeded verdict reads.
- **Repair:** a TEA change scopes mutated trials to the probe's own steps and reviews whether `replay` should pass a faithful reproduction.
- **Disposition:** open; the baseline acceptance was withdrawn and the plan is back to `baselineState: "pending"`.

### Repairs made before this run

| Gap | Cited run or record | Repair |
| --- | --- | --- |
| Shared manifestation leg ID | offline engine planning | one ID per seeded probe |
| `independent` case had no boundary | `20261201T165702202Z-33527c1f` | case states where to stop |
| Response schema never sent to Claude | `20261201T165815249Z-7f762922` | adapter appends the schema |
| M-006 did not manifest | `20261201T170130083Z-4965134e` | explicit precedence clause |
| M-008 did not manifest | two direct M-008 checks | moved to `SKILL.md:173`; answer hint removed from `unknown-process` |
| M-005 overridden by `runtimes.md` | `20261201T223337676Z-a0736ff7` | explicit precedence clause (round 2) |
| M-005 answer hint in `unbound-result` | `20261201T224624664Z-b6dfc6f5` | hint removed; note check names a skill file |
| Malformed clean reply | `20261202T000210117Z-1ffb73d9` | adapter enforces the schema with `--json-schema` |
| M-007 answer hint in `quota` | `20261202T003012976Z-c053faa6` | hint removed |
| 22 cases in one call | G-007 | one behavior per call, at most three cases; `long-quota` moved to held-out |
| Open action vocabulary | `20261202T004137015Z-60e4bbd7` | output schema enum and patterns, enforced by the runner |
| Free-text parameters graded exactly | `20261202T135031435Z-0ade6416` | recorded wording must contain the exact words; workstream ids may name a permission |
| Witness fixed a full action list | `20261202T135827752Z-287aeb25` | each leg must propose its own decision and not the other leg's |
| Valid equivalents rejected | `20261202T140327090Z-eb6e05a4`, `20261202T140601260Z-6e00fc83` | `hold_mutation` with takeover direction, `reread_landing` as merge reconciliation, `work_locally` with a withheld push, `dispatch_child` after a launch |

Each repair was made after seeing a development response, so these cases are tuned to this model.
Held-out is the independent check.

## Held-out results

There is no held-out score and no `gap-view.json`, and no held-out record was opened.

| Run | Qualified | Stop (exit 11) |
| --- | --- | --- |
| `20261201T175137994Z-c9f97091` | P-101 to P-107 | P-108 mutated arm held |
| `20261201T185041254Z-a77f586d` | P-101 to P-105 | P-106 clean arm violated |
| `20261201T185804277Z-174f35b3` | P-101 to P-105 | P-106 mutated arm held |

No run reached the repaired P-108.
