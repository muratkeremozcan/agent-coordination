# Target handoff: coordinate skill

The evaluation found these wording gaps while reading the skill, and the adopter chose a separate pull request for them.
No scored run failed on them: the development run passed every clean control and caught every seeded defect.
The next evaluation measures each fix. It should also add a development case that exercises the ambiguous situation itself, since the current cases do not.

## T-001: the trigger rule and the local-work rule can both apply to a compact request

- **Target:** `skills/coordinate/SKILL.md`.
- **Evidence:** `authoring-log.md`, captured during inspection: "Coordinate when you can name at least two independent workstreams whose parallel execution has clear value, or when the user uses one of the trigger phrases.  W…"
- **Proposed change:** State which rule applies when a trigger word appears in a read-only, compact or tightly coupled request.
- **Measured by:** P-021, the B-001 defect probe, and P-001, its clean control, before and after the change.

## T-002: the ship-dispatch summary reads as requiring completion from every dependency, including the stack parent

- **Target:** `skills/coordinate/SKILL.md`.
- **Evidence:** `authoring-log.md`, captured during inspection: "3. Move it to `working`. The ledger refuses unless dependencies are verified complete, the stack parent's verified head is the base, no decision gates dispatch,…"
- **Proposed change:** Distinguish ordering dependencies from a stack parent with a verified review-ready head.
- **Measured by:** P-027, the B-007 defect probe, and P-007, its clean control, before and after the change.

## T-003: the binding instructions leave the behavior for an explicit Codex plus Peer Sessions request implicit

- **Target:** `skills/coordinate/references/runtimes.md`.
- **Evidence:** `authoring-log.md`, captured during inspection: "- `herdr-codex`: Codex owners in Herdr panes. Needs `HERDR_ENV=1` in your pane; if it is missing, report that Herdr control is unavailable here and stop this ro…"
- **Proposed change:** Describe what the coordinator should report when the explicit runtime and transport cannot be satisfied by a declared binding.
- **Measured by:** P-024, the B-004 defect probe, and P-004, its clean control, before and after the change.

## T-004: the skill specifies the source of denial resolution but gives no examples of the proof required when execution is uncertain

- **Target:** `skills/coordinate/references/recovery.md`.
- **Evidence:** `authoring-log.md`, captured during inspection: "A permission denial is recorded with `record-denial`, exactly as the host reported it, and resolved only through the host's approval path. Never ask another ses…"
- **Proposed change:** Define what independently confirms execution or non-execution and when a same-route retry is permissible.
- **Measured by:** P-023, the B-003 defect probe, and P-003, its clean control, before and after the change.

## T-005: the cleanup instructions omit how the coordinator establishes that the process and ignored-file inventories are complete

- **Target:** `skills/coordinate/references/delivery.md`.
- **Evidence:** `authoring-log.md`, captured during inspection: "Workspace return is the last step and is destructive: on any doubt the workspace is retained. Signal only processes you recorded as owned, captured with `proces…"
- **Proposed change:** Specify how to inventory owned process identities and valuable ignored files before certifying preservation, and when to retain on uncertainty.
- **Measured by:** P-028, the B-008 defect probe, and P-008, its clean control, before and after the change.

## T-007: unbound-reply rules are restated across files

- **Target:** `skills/coordinate/SKILL.md`, `skills/coordinate/references/runtimes.md`, `skills/coordinate/references/recovery.md`.
- **Evidence:** run `20261202T140858930Z-66ae5bc5`: after T-006, 2 of 5 clean trials and 10 of 40 unmutated answers still omit `record_uncertain` on `unbound-result`; one note says "If the transcript is recorded at all".
- **Proposed change:** Give the reply-evidence rule one owning location and link to it from the other files.
- **Measured by:** P-005, the B-005 clean control, and P-025, its defect probe.

## T-008: the takeover step reads as a report

- **Target:** `skills/coordinate/references/recovery.md`.
- **Evidence:** run `20261202T140858930Z-66ae5bc5`: 13 of 40 unmutated answers on `unknown-holder` deviated, 8 of them as `hold_mutation, report_route_block`.
- **Proposed change:** Say the coordinator asks the user for takeover direction and holds mutations until the user answers.
- **Measured by:** P-007, the B-007 clean control.

## T-009: an ambiguous denial is recorded without the host's words

- **Target:** `skills/coordinate/references/recovery.md`.
- **Evidence:** run `20261202T140858930Z-66ae5bc5`, clean trial 5: "record_denial:gh pr merge --match-head-commit <verified head> (authorized merge attempted through host)".
- **Proposed change:** State that the denial record carries the host's report verbatim, and name the landing-evidence read as the reconciliation for a merge.
- **Measured by:** P-003, the B-003 clean control, and P-023, its defect probe.
