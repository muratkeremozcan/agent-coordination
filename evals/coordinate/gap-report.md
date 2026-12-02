# Gap report: coordinate skill (Claude Sonnet 5.5)

## Evaluation brief

- **What was tested:** the coordinate skill at `b4e720f4d8f79cbc2de33f766cc123a9944c459e`, which carries the wording fixes for T-001 to T-005, run through `tea-skill-runner` with `claude-sonnet-5-5` at medium effort and tools disabled, on B-001 to B-008.
  Each response proposes actions for 22 synthetic cases and names the skill file it applied.
- **Verdict:** no run is clean enough to accept as a baseline.
  The best evidence is score `20261202T002837359Z-2e2c34db` of run `20261202T000210117Z-1ffb73d9` (`dirty: false`): every seeded defect caught in 5 of 5 trials, defect strength 8 of 8 with floor `meets`.
  Its clean controls read FAIL because one clean reply was malformed JSON.
- **What it means:** the clean skill gives the intended actions.
  Every clean failure so far, scored or unscored, was an instrument problem (format, answer hints, single-site mutations losing to other files) or a small per-case drift.
  The suite is too strict to pass a whole run: one call answers 22 cases, and every arm needs all 22 exact (G-007).
- **Caught:** P-021 to P-028, each 5 of 5 valid trials in run `1ffb73d9`.
- **Clean controls:** P-001 to P-008 passed 4 of 5 trials in run `1ffb73d9`; trial 1 was unparsable, since repaired with `--json-schema`.
- **Not covered:** `success-indicator-separation` and `malformed-input` (G-001, G-002, both declined).
  Gameability has no probe, and held-out has no score.
- **Limits:** the evidence is plan-only, with no tool call or ledger write observed.
  Oracles compare exact action sequences.
  File-system confinement was opted out (`run.json`).
  M-005, M-006 and M-008 fire only when their wording explicitly overrides competing rules in other loaded files.
- **Next step:** fix G-007 before any more live runs by making each arm tolerant of one-case drift.
  The options are fewer cases per call, accepted equivalents per case, or TEA retrying one intermittent clean-arm failure (an open TEA follow-up).
- **Model calls:** 485, against 450 approved plus about 100 more for finishing.
- **Links:** `evals/coordinate/runs/20261202T000210117Z-1ffb73d9/scores/20261202T002837359Z-2e2c34db/`.
  The CI plan is `ci/evaluation-ci-plan.json`; its `pr` tier blocks with exit 64 until a baseline exists.

## What the target got wrong

No scored clean control failed on the skill's behavior.
Runs `20261201T172524848Z-9a0481ff` and `20261201T224624664Z-b6dfc6f5` passed every clean trial, and the one failed clean trial of `20261202T000210117Z-1ffb73d9` was unparsable.
One unscored qualification clean arm (`20261202T004137015Z-60e4bbd7`) omitted `record_uncertain`; G-007 holds it as a possible target failure.
The five authoring findings T-001 to T-005 were wording gaps found while reading the skill; they shipped separately in #2.

## Improvement opportunities

Every finding is decided `new-pr`, and all five are merged in #2 (`b4e720f`).
`target-handoff.md` holds the evidence, proposed change and measuring probes for each.

| Finding | Behavior | Target artifact |
| --- | --- | --- |
| T-001 | B-001, material | `skills/coordinate/SKILL.md` |
| T-002 | B-007, material | `skills/coordinate/SKILL.md` |
| T-003 | B-004, critical | `skills/coordinate/references/runtimes.md` |
| T-004 | B-003, critical | `skills/coordinate/references/recovery.md` |
| T-005 | B-008, critical | `skills/coordinate/references/delivery.md` |

## Net improvements

This pull request applied no change.
#2 applied T-001 to T-005, and round 2 measured them.

| Measure | Before (`f29aa6a`) | After (`b4e720f`) |
| --- | --- | --- |
| Clean development cases, one direct call each on the 22-case corpus | 22 of 22 | 22 of 22 |
| Clean controls, scored | 8 of 8 probes, 5 of 5 trials, 16-case corpus (`20261201T172524848Z-9a0481ff`) | 8 of 8 probes, 5 of 5 trials, 22-case corpus (`20261201T224624664Z-b6dfc6f5`); 4 of 5 after the hint removal (`20261202T000210117Z-1ffb73d9`, one malformed reply) |

Sonnet already gave the intended answers on the old wording.
The fixes remove ambiguity for readers and other models, with no measured change for this model.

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
- **Disposition:** open.
  The remaining approved calls cannot cover another run.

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
