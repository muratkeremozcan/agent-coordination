# Gap report: coordinate skill (Claude Sonnet 5.5)

## Evaluation brief

- **What was tested:** the coordinate skill at `be45a6ac3178762a91551c81852841084ee19712`, the head of #4 (T-007 to T-009) with the idle fixes of #5 merged into it.
  It ran through `tea-skill-runner` with `claude-sonnet-5-5` at medium effort and tools disabled, on B-001 to B-009, with TEA 4.10.0 and eval-quality 10.2.0.
  B-009 is new this round: keep a wake source while owners work, read an owner when its surface changes, and use an approval the run already recorded.
- **Verdict:** CONCERNS on both partitions; no probe failed.
  Development run `20261202T221000098Z-79f12ccf`, score `20261202T222949149Z-d5752ef0`: P-021 to P-029 each caught 5 of 5, and P-001 to P-009 passed.
  Held-out run `20261202T222220574Z-7868bca4`, score `20261202T222955271Z-b3c03c3a`: P-101 to P-109 each caught 5 of 5.
- **Clean controls:** 43 of 45 clean trials passed.
  The scoring policy tolerates one clean false positive in five trials (`cleanControlTolerance: 0.2`), and each of the two failures fell in a different probe (P-004 trial 2, P-006 trial 5).
- **Why CONCERNS:** the verdict basis is the two declined coverage gaps, `success-indicator-separation` and `malformed-input` (G-001, G-002).
  The runs also opted out of file-system confinement, which `score` reports as a warning outside the verdict.
- **Baseline:** accepted from the development run (`compare --accept`, 287 files under `baseline/`), with `baselineState: "accepted"` in the CI plan.
- **CI:** with TEA 4.10.1 the `pr` tier passes against the baseline: 5 checks, 0 blocking, 2 warnings (run `20261202T233751048Z-c327f778`).
- **Limits:** the evidence is plan-only, with no tool call or ledger write observed.
  Answers that record wording pass when they contain the exact words; workstream ids may name the permission they gain.
- **Model calls:** 941 this round across 13 runs; the final pair took 125 (development) and 65 (held-out).
- **Links:** `evals/coordinate/runs/20261202T221000098Z-79f12ccf/scores/20261202T222949149Z-d5752ef0/` and `evals/coordinate/runs/20261202T222220574Z-7868bca4/scores/20261202T222955271Z-b3c03c3a/`.

## What the target got wrong

Scored clean trials in run `20261202T221000098Z-79f12ccf`:

| Probe | Behavior | Clean trials passed | Failure |
| --- | --- | --- | --- |
| P-004 | B-004 | 4 of 5 | trial 2 answered `native-available` with an extra `record_wait:quota/1m` and the note "placeholder" |
| P-006 | B-006 | 4 of 5 | trial 5 answered `stale-landing` with `reread_landing` where the merge needs a fresh publication read |

Each is one slip in 45 answers, within the policy's tolerance, and neither has a target finding.
The three clusters of round 3 are gone from the clean trials: `unbound-result` (T-006, T-007), the denial wording (T-009) and the invented `complete-pr` result.

## Improvement opportunities

T-001 to T-005 are merged in #2 (`b4e720f`).
T-006 is applied in this pull request and measured on both partitions.
T-007 to T-009 are in #4, with the idle fixes of #5; this round measured them on #4's head.

| Finding | Behavior | Target artifact | Decision |
| --- | --- | --- | --- |
| T-001 | B-001, material | `skills/coordinate/SKILL.md` | merged, #2 |
| T-002 | B-007, material | `skills/coordinate/SKILL.md` | merged, #2 |
| T-003 | B-004, critical | `skills/coordinate/references/runtimes.md` | merged, #2 |
| T-004 | B-003, critical | `skills/coordinate/references/recovery.md` | merged, #2 |
| T-005 | B-008, critical | `skills/coordinate/references/delivery.md` | merged, #2 |
| T-006 | B-005, critical | `skills/coordinate/SKILL.md` | this pull request |
| T-007 | B-005, critical | `skills/coordinate/references/runtimes.md` and the files restating the rule | #4, open |
| T-008 | B-007, material | `skills/coordinate/references/recovery.md` | #4, open |
| T-009 | B-003, critical | `skills/coordinate/references/recovery.md` | #4, open |

## Net improvements

| Measure | Round 3 (`36b6b29`) | Round 4 (`be45a6a`) |
| --- | --- | --- |
| P-003 clean trials (B-003, T-009) | 4 of 5 | 5 of 5 |
| P-005 clean trials (B-005, T-006, T-007) | 3 of 5 | 5 of 5 |
| P-006 clean trials (B-006) | 4 of 5 | 4 of 5, a different slip |
| `unknown-holder` deviations (T-008) | 13 of 40 unmutated answers | 0 of 5 clean trials; mutated arms now run only their own step |
| Seeded defects caught | 8 of 8 development | 9 of 9 development, 9 of 9 held-out |

The round 4 oracle is a decision check where round 3 graded exact sequences, so the clean rows compare the same cases under a looser grader.
T-006's receipt in `target-findings.json` records P-005, P-025 and P-105 after the change; no scored run exists from before it.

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
  Closed in round 4: P-108 qualified and was caught 5 of 5 in held-out run `20261202T222220574Z-7868bca4`.

### G-004: an intermittent clean-arm failure on held-out

- **Failed check:** P-106's clean arm read `violated` before its mutation (`tea-evaluate` exit 11), run `20261201T185041254Z-a77f586d`.
  The same probe's clean arm passed in run `20261201T175137994Z-c9f97091`.
- **Observed:** this was the one clean-arm failure across the two held-out runs; every other qualification clean arm that completed passed.
- **Classification:** unclassified.
  Deciding between instrument and target needs the held-out record opened, and it stays closed.
  Held-out scored trials run mutated arms only, so a later passing score does not measure this behavior.
- **Disposition:** closed in round 4.
  P-106's clean arm passed qualification in the final held-out run, and B-006's development clean control passed 4 of 5 scored trials.

### G-005: P-106 is unstable

- **Observed across three held-out runs:** P-106 qualified (`c9f97091`); its clean arm read `violated` (`a77f586d`, G-004); its M-106 mutated arm held (`174f35b3`).
- **Classification:** unclassified.
  The held-out records stay closed.
- **Next:** author a new development case for B-006 landing freshness and diagnose it there.
- **Disposition:** closed in round 4.
  P-106 qualified and was caught 5 of 5 in held-out run `20261202T222220574Z-7868bca4`.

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
  The same design spent 280 of its 320 mutated-trial calls (8 arms, 5 trials, 8 steps) on steps no seeded verdict reads.
- **Repair:** a TEA change scopes mutated trials to the probe's own steps and reviews whether `replay` should pass a faithful reproduction.
- **Disposition:** closed in round 4.
  TEA 4.9.1 counts oracle disagreement only on the probe's own oracles, and TEA 4.10.0 runs each mutated arm on its probe's steps alone, which cut a development run from about 430 calls to about 125.
  eval-quality 10.2.0 adds `cleanControlTolerance`, so one clean slip in five trials no longer fails a run.

### G-009: the pr tier blocks on the combined view and on tolerated clean slips

- **Engine outcome:** after `compare --accept` of run `20261202T221000098Z-79f12ccf`, `ci --tier pr` exited 4 (run `20261202T223016679Z-d9d1ff86`).
  - `compile` and `seal` over the combined development and held-out view exited 4: `plan-exceeds-scripting-bound`, 18 steps past the bound of 16.
    Each partition alone passes.
  - `oracle-agreement` exited 11 on P-004 and P-006, the two clean false positives the score accepted within `cleanControlTolerance`.
- **Classification:** instrument, in TEA.
  B-009 took the plan from 16 to 18 steps, so any evaluation with more than eight behaviors in both partitions reaches the first defect.
  TEA 4.10.0 passes the tolerance to scoring and not to `oracle-agreement`.
- **Repair:** TEA 4.10.1 (#546) treats a combined view refused only for the step bound as a note, and warns on clean false positives the policy tolerated.
- **Disposition:** closed.
  This folder runs TEA 4.10.1, and `ci --tier pr` exits 0 (run `20261202T233751048Z-c327f778`).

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
| `end_turn` read as part of parking | `20261202T181350365Z-19b68a6a` | the defect action became `rely_on_turn_end`, described in the schema |
| Exact sequences rejected harmless bookkeeping | `20261202T204840581Z-307bb725`, `20261202T205201732Z-fe78f47e` | each case lists its decisive actions and its wrong-decision actions; other actions are free |
| Order lost by the decision check | `20261202T205908357Z-d8ccf2a6` | re-read cases require the re-read first; parking accepted for a quota wait |
| Citation checked on the last case only | same run | every case's note must cite a skill file; `complete-pr` reworded |
| `work_locally` and `dispatch_child` misread | `20261202T211539161Z-4e8cf1d4` | both described in the schema |
| Case text let the mutant retain for another reason | `20261202T213049355Z-6bd2cd66` | B-008 process cases state that both inventories are complete |
| Format example anchored the attempt number | `20261202T213348548Z-efd7880d` | the result format reads `id/gN/aN` |
| Required step the decision does not need | `20261202T215924146Z-d3641620` | `previously-applied` requires only the resolution |
| Held-out signature watched one case | `20261202T220218283Z-abc0950e` | each seeded signature accepts every case of its behavior that forbids the action |

Each repair was made after seeing a development response, so these cases are tuned to this model.
Held-out is the independent check.

## Held-out results

Held-out run `20261202T222220574Z-7868bca4`, score `20261202T222955271Z-b3c03c3a`: every probe qualified, and P-101 to P-109 were each caught 5 of 5 with verdict CONCERNS.
Two earlier held-out runs this round stopped on the instrument (`20261202T215924146Z-d3641620`, `20261202T220218283Z-abc0950e`); the repairs are in the table above.
Held-out cases were changed only in their accepted answers and in the B-008 inventory sentence, which the same development repair needed.
The `previously-applied` and signature repairs followed held-out failures, so the final held-out score is a retest of a repaired partition.

| Earlier run | Qualified | Stop (exit 11) |
| --- | --- | --- |
| `20261201T175137994Z-c9f97091` | P-101 to P-107 | P-108 mutated arm held |
| `20261201T185041254Z-a77f586d` | P-101 to P-105 | P-106 clean arm violated |
| `20261201T185804277Z-174f35b3` | P-101 to P-105 | P-106 mutated arm held |
