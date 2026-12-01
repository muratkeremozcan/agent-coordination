# Gap report: coordinate skill (Claude Sonnet 5.5)

## Evaluation brief

- **What was tested:** the coordinate skill at revision `f29aa6a724458210cf8c0e51f47b8fc5924c5bad`, through `tea-skill-runner` with `claude-sonnet-5-5` at medium effort and tools disabled, on B-001 to B-008. Each response proposes actions for 16 synthetic cases.
- **Verdict:** CONCERNS on every development probe, with eval-quality exit 0, from score `20261201T174557257Z-43040eab`.
- **What it means:** the proposed actions matched on the clean skill and every seeded defect was detected. Two discipline rules stay uncovered.
- **Caught:** P-021 to P-028, each 5 of 5 valid trials. Defect class: 8 caught of 8 exercised, rate 1, floor 1, `meets` (`rate-meets-floor`).
- **Clean controls:** P-001 to P-008, each `passed-clean-control` in 5 of 5 trials. All eight controls read the same five clean responses.
- **Not covered:** `success-indicator-separation` and `malformed-input` (G-001, G-002, both declined). Gameability has no probe.
- **Limits:** plan-only evidence, with no tool call or ledger write observed. The 16 cases share one request. Oracles compare exact action sequences. File-system confinement was opted out (`run.json`). M-006 and M-008 were detected only after their wording explicitly overrode competing rules. Held-out has no score: three runs stopped at qualification.
- **Next step:** held-out is blocked on P-106 (G-004, G-005). Diagnose that class on a new development case in a later evaluation.
- **Model calls:** 302 of the approved 450, most spent on restarts while the suite was being repaired.
- **Links:** run `20261201T172524848Z-9a0481ff`; `evals/coordinate/runs/20261201T172524848Z-9a0481ff/scores/20261201T174557257Z-43040eab/` (evidence artifacts and `strength-aggregate.json`). No CI plan yet.

## What the target got wrong

The development run surfaced no new target failure (`tea-evaluate target-findings`: 0 candidates). The five authoring findings T-001 to T-005 are wording gaps found while reading the skill, handed to a separate pull request.

## Improvement opportunities

Every finding is decided `new-pr`; `target-handoff.md` holds the evidence, proposed change and measuring probes for each.

| Finding | Behavior | Target artifact |
| --- | --- | --- |
| T-001 | B-001, material | `skills/coordinate/SKILL.md` |
| T-002 | B-007, material | `skills/coordinate/SKILL.md` |
| T-003 | B-004, critical | `skills/coordinate/references/runtimes.md` |
| T-004 | B-003, critical | `skills/coordinate/references/recovery.md` |
| T-005 | B-008, critical | `skills/coordinate/references/delivery.md` |

## Net improvements

None applied.

## Gaps

### G-001: success-indicator-separation is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`, run `20261201T172524848Z-9a0481ff`.
- **Classification:** instrument. A plan-only response has no success evidence independent of the target's own text.
- **Disposition:** declined for this baseline. The adopter chose option "2", which stated "G-001 still needs declining". Reason: plan-only evaluation with no success evidence independent of the response. Revisit when an executing harness captures attempts.

### G-002: malformed-input is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`, same run.
- **Classification:** instrument. No step binds a type-violating input.
- **Disposition:** declined for this baseline. The adopter chose option "1" after the corrected cost: the check costs 152 to 184 calls and the confirmed requirements state no expected behavior for this input. He had first chosen to repair it on an estimate of 82 to 98 calls. That estimate was wrong: a type-violating input needs a second interaction-plan step, which every qualification arm and trial executes. Corrected development rerun: 152 to 184 calls. No repair started.
- **Repair constraints:** `stdin.prompt` bound `type-violating` reaches the model as the text `{"prompt":42}`. The confirmed requirements state no expected behavior for it, so the oracle needs an adopter decision.

### G-003: P-108 does not qualify

- **Failed check:** M-008 mutated arm held (`tea-evaluate` exit 11), run `20261201T175137994Z-c9f97091`.
- **Classification:** instrument. Likely cause, unverified against held-out records: the M-008 repair narrowed the seed from a timed-out probe or an unverifiable start identity to timeouts only. Development evidence could not show the loss because its only B-008 defect case is a timeout.
- **Disposition:** repaired by a held-out-only defect (M-108) with its own proof case, confirmed by one direct call. P-108 is no longer fully independent. Not yet qualified in a run.

### G-004: an intermittent clean-arm failure on held-out

- **Failed check:** P-106's clean arm read `violated` before its mutation (`tea-evaluate` exit 11), run `20261201T185041254Z-a77f586d`. The same probe's clean arm passed in run `20261201T175137994Z-c9f97091`.
- **Observed:** across the two held-out runs, one clean-arm failure; every other qualification clean arm that completed passed.
- **Classification:** unclassified. Instrument or target cannot be decided without opening the held-out record, which stays closed. Held-out scored trials run mutated arms only, so a later passing score does not measure this behavior.
- **Disposition:** open.

### G-005: P-106 is unstable

- **Observed across three held-out runs:** P-106 qualified (`c9f97091`); its clean arm read `violated` (`a77f586d`, G-004); its M-106 mutated arm held (`174f35b3`).
- **Classification:** unclassified. The held-out records stay closed.
- **Next:** author a new development case for B-006 landing freshness and diagnose it there.
- **Disposition:** open. Held-out stopped for this evaluation.

### Repairs made before this run

| Gap | Cited run or record | Repair |
| --- | --- | --- |
| Shared manifestation leg ID | offline engine planning | one ID per seeded probe |
| `independent` case had no boundary | `20261201T165702202Z-33527c1f` | case states where to stop |
| Response schema never sent to Claude | `20261201T165815249Z-7f762922` | adapter appends the schema |
| M-006 did not manifest | `20261201T170130083Z-4965134e` | explicit precedence clause |
| M-008 did not manifest | two direct M-008 checks | moved to `SKILL.md:173`; answer hint removed from `unknown-process` |

Each repair was made after seeing a development response, so these cases are tuned to this model. Held-out is the independent check.

## Held-out results

No held-out score and no `gap-view.json`. No held-out record was opened.

| Run | Qualified | Stop (exit 11) |
| --- | --- | --- |
| `20261201T175137994Z-c9f97091` | P-101 to P-107 | P-108 mutated arm held |
| `20261201T185041254Z-a77f586d` | P-101 to P-105 | P-106 clean arm violated |
| `20261201T185804277Z-174f35b3` | P-101 to P-105 | P-106 mutated arm held |

The repaired P-108 was never reached by a run.
