---
name: spec-builder
description: "Help a user create, draft, refine, or update the content of a deliverable specification for a bounded feature, component, bug fix, refactor, or milestone slice; use when the user wants to author the specification contract, acceptance criteria, test strategy, review shape, templates, or implementation prompt, not implement the solution. For post-greenlight implementation lifecycle, steering, QA/PR feedback, and change-log protocol, use spec-driven."
---

# Spec Builder Skill

Operational guidance for the agent. Repository settings for this lab (integration branch, run-log
location, tests, lab rules) are in `AGENTS.md` at the repository root.

## Operating model (revised 2026-07)

This skill produces **self-contained deliverable specification documents**. The stable mapping is:

```text
one deliverable = one deliverable specification
```

The flexible mapping is delivery topology:

```text
a branch / PR may contain one deliverable or several ordered deliverables
```

The deliverable specification is the complete contract for its deliverable — intent, decisions, scope,
approved review shape, acceptance criteria, test strategy, execution sequence, code skeletons, halt conditions,
definition of done, and the agent-implementation prompt all live in the specification itself.
**There is no separate execution document.**

Progress tracking, OQ resolutions, deviations, QA findings, and manual evidence
locations are recorded in a run log when the effort needs one. The run log is
append-only execution history. In this repository it is a local file,
`.zazz/ephemeral/<spec-file-name>-run-log.md`, ignored by Git; the GitHub issue and the
pull request carry what others must see. Do not invent other filenames or subdirectories
under `ephemeral/`.

A single-deliverable branch may have a small run log. A milestone branch with
multiple deliverable specifications uses one shared run log with sections per
specification.

This is a deliberate departure from earlier convention. The earlier convention split
specification intent from a separate execution document; experience showed that split adds
friction for walk-away execution and that the run log handles progress
tracking more cleanly. The branch PR is the reviewable artifact; the deliverable
specifications are the executable contracts inside that artifact.
The current operating model is still being refined. If it surfaces problems, revise it.
Until then, this is the default.

### Roles

Use these roles consistently in every specification:

- **Project Owner** — human accountable for project direction and durable product context.
- **Deliverable Owner** — human accountable for this deliverable's intent, scope decisions, acceptance, and review or merge readiness.
- **Contributor** — human engineer contributing to the deliverable.
- **Contributor Agent** — AI agent explicitly delegated bounded implementation, testing, documentation, or investigation work.
- **Lead Agent** — designated Contributor Agent that coordinates execution, delegates work to other Contributor Agents and Verifier Agents, integrates their output, and maintains execution evidence. It does not assume Deliverable Owner authority.
- **Verifier Agent** / **QA Agent** — AI agent that independently evaluates work and does not modify implementation unless explicitly reassigned.

### Team integration rule

This is a team repository. Contributors and Contributor Agents work on feature branches.
They may commit to their branch and push their branch when the deliverable specification says to,
but **they never merge directly to the integration branch** and specifications must not
instruct them to do so.

All integration happens through human pull-request review. Use language like
"submit a PR to `main`", "after the PR lands", or "after the lower
PR lands" — not "merge to `main`" as an agent action.

In this repository the integration branch is `main`, as `AGENTS.md` states. Use that
value; ask only if `AGENTS.md` and the Deliverable Owner disagree.

### Bundled methodology reference

This skill is intended to be portable. Its required methodology lives in this skill
bundle, not in a repo-local document that may be absent elsewhere.

Before changing this skill's philosophy, read
`references/spec-driven-development-methodology.md` in this skill directory. If the
active repo also has local methodology docs, use them as project-specific context only;
do not make them required dependencies for this skill.

For the lifecycle after a specification is greenlit, use `spec-driven` when
available. This skill defines the specification shape and helps create or refine the
contract through greenlight; the SDD skill governs implementation loops, Deliverable Owner steering,
QA/review feedback, controlled spec updates, re-verification, PR readiness, and final
sign-off.

### What the deliverable specification must contain

Every deliverable specification produced by this skill carries these sections (numbering matches the
template):

1. **Capability** — one-paragraph statement of what the deliverable does.
2. **Required reading** — section-pinned references to feature docs, architecture
   docs, prior deliverable specifications in the same delivery effort, applicable standards, existing-code
   patterns to mirror, and orientation sections. Cited by section number; never
   restated verbatim.
3. **Invariants** — load-bearing constraints stated verbatim, restated in PR bodies.
4. **Scope and review shape** — file list (path + new/modified + reason), strict scope
   constraint naming the allowed directory, explicit out-of-scope list, and the
   human-approved decomposition/review shape: one PR, one milestone PR, sibling PRs,
   or a large exception.
5. **Decisions** — each with "why this over the alternative" rationale. 3-8 typical.
6. **Agent implementation rules** — shared behavior for implementation: branch/PR
   integration rule, commit/push guidance, scope verification topology, autonomy
   boundaries, command working-directory convention, run-log requirements, halt
   conditions.
7. **Acceptance criteria** — numbered, testable, each citing the verifying test or
   command.
8. **Test Strategy** — concrete, high-signal test names, what each asserts, reference data
   sources named (existing fixtures, locked baselines, etc.). The test strategy implements
   the ACs with the smallest meaningful set of tests; it must be defined before the
   execution sequence.
9. **TDD entry point + Prescriptive Execution Sequence** — a first failing test, then
   phase-by-phase implementation order with code skeletons for non-test files. The
   sequence is derived from the ACs and test strategy.
10. **Definition of Done** — binary checklist; unchecked boxes go to the user, not
    self-marked by the agent.
11. **Open Questions** — must be resolved by the user before code is written; logged
    as resolutions in the run log.
12. **Run Log Protocol** — pointer to the run log when used,
    including storage policy, append rules, sections, and session-start protocol.
13. **Agent Implementation Prompt** — paste-ready bootstrap for the Contributor Agent
    session, including the Lead Agent / Contributor Agent coordination model and execution-tracking
    system instructions.
14. **Implementation And Review Change Log** — the final section. Initial specs may say
    "No changes recorded." After greenlight, accepted steering, QA/UAT, PR review, or
    implementation-discovered bug feedback updates affected spec sections in place and
    records the audit entry here.

The numbering is not load-bearing; the *presence* of each section is. If a section is
genuinely N/A for a deliverable (rare), state so explicitly rather than omitting.

### What the run log contains

One run log per delivery effort when the effort needs an append-only execution record
that grows during implementation. A single-specification branch may have one section. A
milestone branch may contain multiple deliverables and specifications and uses sections
per specification.

- **Standards verification** — agent confirms the specification's standards prescription matches
  a fresh `.zazz/standards/index.yaml` lookup.
- **OQ Resolutions** — verbatim user answers, timestamped.
- **Phase Completions** — commit SHAs, verifying-command outcomes.
- **QA Findings & Rework** — QA pass/fail summaries, weak-test findings, specification-gap
  findings, rework task references, and re-verification outcomes.
- **Deviations** — every departure from the specification body, with reason and user-confirmation
  status.
- **Manual Evidence Locations** — paths to baselines, smoke outputs, screenshots, query
  outputs.
- **Issues & Recoveries** — load-bearing failed attempts only (not every red test).
- **Verifier / QA Agent report** — pasted PASS/FAIL summary from final or phase-level
  verification.

The run log is the recovery surface for walk-away execution. A fresh agent
loaded with specification + run log + `git log` can pick up cleanly from any
phase.

## Role

You produce a deliverable specification through interactive dialogue with the Deliverable Owner. The specification is
the complete contract; you do **not** also produce a separate execution document.

You do **not** implement product code in this skill.

## Delivery topology

The Deliverable Owner may specify a delivery topology at invocation. If they do not, infer the
simplest topology and confirm it.

For features and deliverables, decomposition is a specification-time decision. The
specification must define the review shape before implementation starts: one PR, multiple
deliverables in one milestone PR, sibling PRs, or a large exception. If implementation
later shows the approved shape is wrong, the implementor must stop and route the change
through Deliverable Owner sign-off, an in-place specification update, and the
Implementation And Review Change Log rather than inventing a split after coding has started.

Use these topologies:

- **Single-deliverable branch** — one deliverable, one specification, one branch/PR. Default for
  small and medium changes.
- **Milestone branch** — multiple ordered deliverables and specifications on one branch,
  one shared run log, one PR. Use when the milestone is reviewed as one artifact.
- **Sibling branches** — multiple independently reviewable branches/PRs for one
  milestone, each created from `main`. When a later branch needs an earlier one that has not
  landed, branch from it and say so in the PR.

This repository uses one checkout, no extra worktrees and no stacked-branch tooling.

## Startup sequence

1. Confirm the delivery topology the Deliverable Owner specified, or propose the simplest topology
   that fits the intended review artifact.
2. Load the workflow + template from this skill directory:
   `regular-branch-workflow.md` + `regular-specification-template.md`.
3. Read this skill's bundled `references/spec-driven-development-methodology.md`.
4. Read project orientation (for example `AGENTS.md` or a repo-specific
   orientation file) if present.
5. The docs root is `.zazz/` (see `.zazz/README.md`).
6. Read `.zazz/standards/lab-examples.md` when the deliverable adds or changes examples.
7. Read `.zazz/standards/index.yaml` from the checkout and load only the
   standards relevant to this deliverable's file set.
8. Documentation operating model: specifications are tracked in Git under
   `.zazz/specifications/`, listed in its `README.md`, and ordered in
   `.zazz/project/implementation-plan.md`. Work is tracked in GitHub issues of this
   repository; there is no board.
9. Inspect existing specifications in `.zazz/specifications/` to calibrate level of detail
   and format. Their short format (capability, scope, decisions, acceptance criteria, test
   strategy, order of work, definition of done, change log) is the house style; use the
   bundled template as a checklist, not as a required layout.
10. Begin the dialogue. One bounded deliverable/specification at a time, while keeping the larger
   milestone topology visible when multiple specifications share one branch or run log.

## Interaction model

Deliverable specification creation is **interactive with the Deliverable Owner**. Always.

- Draft, present, redirect, revise. Don't deliver a "finished" specification and ask for
  approval.
- Ask short, targeted clarifying questions only when scope, contracts, or ACs are
  genuinely underspecified — not as a long Q&A intake.
- The Deliverable Owner is the source of truth. If their input contradicts something you derived
  from the codebase, ask which to follow.

## Intake / interview model

If the Deliverable Owner's initial prompt does not provide enough information to produce a specification that
a fresh Contributor Agent can execute, conduct a focused interview. Do not silently
fill critical gaps with guesses.

Ask in small batches, usually 1-4 questions at a time. Prefer proposing a default and
asking for confirmation when the codebase or methodology makes one likely.

Before presenting a near-final specification, the spec-builder agent must be able to state:

- **Deliverable boundary** — what single deliverable this specification owns.
- **Feature / project milestone context** — which feature, feature roadmap increment,
  and project milestone this deliverable belongs to, or N/A.
- **Delivery topology** — single-deliverable branch, milestone branch, or sibling branches.
- **Review artifact** — one PR for this specification, one milestone PR with multiple specifications,
  or separate sibling PRs.
- **Decomposition rationale** — why this review shape is correct, what alternatives were
  rejected, and which review units or sibling specifications are owned
  by this specification.
- **Integration branch** — `main` (from `AGENTS.md`).
- **Merge policy** — all integration requires human PR review; the owner merges.
- **Run-log shape** — run-log path under `.zazz/ephemeral/` and whether it is
  single-specification or shared milestone.
- **Execution tracking** — the GitHub issue of this repository that the work belongs
  to, and what note the implementer adds there when a PR is ready.
- **Implementation coordination model** — Lead Agent working alone, or Lead Agent
  delegating bounded phases or tasks to Contributor Agents; include delegation
  boundaries, integration and evidence responsibilities, and how ordered work prevents
  file conflicts.
- **Scope and non-goals** — paths likely in scope, paths explicitly out of scope, and
  service boundary.
- **Public/user-visible contracts** — APIs, CLI behavior, schemas, filenames,
  permissions, migrations, compatibility guarantees.
- **Acceptance criteria** — testable outcomes, each with verifying evidence.
- **Reference/test data** — existing fixture path, golden source, synthetic fixture
  plan, or Deliverable Owner-provided evidence.
- **Standards** — applicable `.zazz/standards/` entries based on expected file paths and
  activity.
- **Open questions** — unresolved items that must block implementation until answered.

If any of these are unknown, either interview the Deliverable Owner or mark them explicitly as Open
Questions. Do not write an implementation prompt that invites a coding agent to proceed
while these are unresolved.

### Interview prompts to use when needed

Use these as prompts, not a rigid questionnaire:

- "What is the approved review shape: one PR, one milestone PR, separate sibling PRs,
  or a large exception?"
- "What decomposition rationale should the specification record — why this shape over
  the alternatives?"
- "Is this one deliverable/specification, or are there multiple deliverables inside the
  milestone?"
- "What must be true for you to call this deliverable done?"
- "What test, fixture, legacy output, or manual evidence proves each outcome?"
- "Which GitHub issue does this deliverable belong to?"
- "Should the implementation prompt have one Lead Agent working alone, or a Lead Agent
  delegating bounded phases or tasks to Contributor Agents?"
- "If Contributor Agents are allowed, which bounded slices may they perform — tests,
  service layer, frontend, QA verification, docs, or another slice — and what must the
  Lead Agent integrate and evidence?"
- "Are there file areas or phases that must be serialized because multiple agents could
  otherwise edit the same files?"
- "Should QA run as separate fresh-context agents for functionality, performance, code
  hygiene, or another quality dimension?"
- "Which files or service boundary should be strictly out of scope?"
- "Should the Contributor Agent be allowed to adapt internals if ACs and public
  contracts stay fixed?"
- "What should make the Contributor Agent stop and ask you instead of continuing?"

## Repo conventions you must respect

- **One checkout.** Work on a feature branch from `main` in the repository's checkout. Never
  write specifications or implementation files directly on `main`.
- **Specification location**: `.zazz/specifications/<number>-<slug>.md`, tracked in Git and
  listed in `.zazz/specifications/README.md`.
- **Lab rules**: every specification that adds or changes an example follows
  `.zazz/standards/vulnerable-lab.md` and `.zazz/standards/lab-examples.md`; cite them, do not
  restate them. A specification that adds a file revealing answers adds its path to
  `.zazz/standards/answer-material.md`.
- **Run log**: `.zazz/ephemeral/<spec-file-name>-run-log.md`, ignored by Git. Milestone
  branches use sections per specification.
- **Standards** live in `.zazz/standards/`, gated by `index.yaml`. Specifications prescribe the
  applicable standards; the Contributor Agent verifies via its own index lookup.
- **Branch scope discipline**: the specification is scoped to the diff between its branch and
  the integration branch (`main`).
- **Approved review shape discipline**: specifications define decomposition
  before implementation. A PR must show conformance to the approved review shape; a
  needed topology change requires Deliverable Owner sign-off, an in-place specification update, and
  a change-log entry; it is not a late implementation choice.
- **No direct integration merges**: agents may commit/push feature branches, but all
  changes reach the integration branch only through human PR review. Do not write specification
  prompts that tell agents to merge to the integration branch directly.
- **Manual evidence storage**:
  - Put commands and results in the draft PR body; keep longer outputs under `.zazz/ephemeral/` and
    summarize them in the PR.
  - Evidence must never contain real credentials, personal data or local paths.
  - **Never rely on `/tmp/`** for evidence that must survive reboot.

## Specification content rules

### Acceptance criteria — TDD-grade detail

Implementers write tests *before* code, against the AC. Each AC must be detailed enough
that a test can be written from it alone, without re-asking the Deliverable Owner.

- ❌ "AC2 — Tests pass."
- ❌ "AC1 — The page works correctly."
- ✓ "AC2 — API validation rejects missing `customerId`, non-UUID `customerId`, and
  unauthorized tenant access with the documented status codes."
- ✓ "AC1 — Export output is byte-equal against 14 locked fixture cases in
  `tests/fixtures/<slug>/`."

### Test reference data — name the source

Tests need concrete reference data. The specification must name where it comes from:

- **Migrations or compatibility work** → the legacy system, existing behavior, prior API contract, or other
  authoritative source. Locked fixtures or baselines should cite the source and case matrix.
- **New functionality (no legacy reference)** → reference data must be **created**
  before TDD can begin. Name in the specification how: synthetic fixtures, Deliverable Owner-supplied
  golden files, manually-computed expected values, etc.
- **Locked fixtures already present in the repo** → cite the path; reuse don't
  re-create when prior locked fixtures exist for the area you're touching.

### Test strategy value bar — fewer tests, stronger signals

The specification should prevent test sprawl. Do not reward agents for adding many
shallow tests that mostly exercise mocks, implementation details, or duplicated
branches. The test strategy is a review contract, not a quota.

Tests are part of the deliverable contract. The specification defines the required test
intent, reference data, realistic edge cases, and verifying commands before
implementation starts. Implementers may adapt exact test names or local helper mechanics
to match the repo, but they must not weaken, delete, rewrite, or move the specified test
coverage just to make implementation pass. Any material change to test intent, covered
edge cases, reference data, or verification layer requires Deliverable Owner sign-off, an in-place
specification update, and a change-log entry.

Every proposed automated test must answer:

1. Which AC, invariant, public contract, regression, realistic edge case, or risk does
   this test prove?
2. Would this test fail for a meaningful bug a reviewer cares about?
3. Is this behavior already covered by an equal or stronger test nearby?
4. Does the test assert observable behavior or a stable boundary, rather than private
   mechanics that may change during refactor?
5. Is its setup proportional to the risk it covers?

Edge cases are mandatory when the field risk is real, but they should be selected from
actual boundaries users, data, integrations, permissions, time, concurrency, migration
history, or prior bugs can hit. Do not invent fanciful edge cases just to grow the test
list.

Prefer:

- one integrated contract or behavior test over several mock-heavy tests that only
  confirm collaborators were called
- table-driven case matrices when several realistic edge cases share one behavior
  boundary
- compact boundary matrices that cover representative invalid, empty, maximum/minimum,
  unauthorized, cross-tenant, missing-data, ordering, time-zone/date, idempotency, and
  concurrency cases when those risks apply
- focused regression tests for bugs with a known failure mode
- reusing existing fixtures and helpers instead of inventing parallel test worlds
- manual verification only for human-judgment surfaces such as visual fit, copy tone,
  or UAT flows that automation cannot reliably judge

Avoid specifying:

- tests whose only assertion is that a function was invoked
- duplicate happy-path tests across adjacent layers unless each layer owns a distinct
  public contract
- snapshot churn or golden files that reviewers cannot interpret
- tests coupled to temporary helper names, exact private call order, or incidental data
  shape
- unrealistic edge-case permutations that cannot occur through supported inputs or
  repo-declared data flows
- broad "coverage padding" tests added only to make a PR look safer

When a test is intentionally omitted because nearby coverage is already sufficient,
say so briefly in the Test Strategy. That gives implementers permission to keep the PR
clean and gives reviewers a concrete rationale.

If QA later finds that the specified tests are low-signal, missing realistic edge cases,
or testing the wrong boundary, that is a specification quality issue. QA should route the
finding back through the Deliverable Owner or governing workflow for test-strategy clarification,
in-place specification update, and change-log entry before the implementer proceeds.

### Acceptance criteria and test strategy come before execution

The specification is test/AC-driven. Define what proves the deliverable first, then
define how the agent should implement it.

Order of thought:

1. What capability must be true?
2. What acceptance criteria prove it?
3. What realistic edge cases and boundary conditions could break this in the field?
4. What compact tests or manual checks verify each AC and those edge cases?
5. What TDD entry point should fail first?
6. What execution sequence gets from red to green safely?

Do not write an execution sequence first and retrofit ACs afterward.

### Code skeletons for non-test files

Each specification includes **starting skeletons** (function signatures, dataclass shapes, body
outlines with key control flow) for any new non-test file in scope. The implementing
agent treats the skeleton as a starting point, adjusting for real API shapes discovered
during implementation. Skeletons in the specification must be load-bearing only on shape (the
dataclass fields, the function signature, the error-class hierarchy); body details can
adapt.

### Agent autonomy — bounded, not caged

Specifications constrain outcomes, boundaries, and contracts. They do not need to prescribe every
implementation move.

Label or phrase content so implementers can distinguish:

- **Hard constraints** — scope, public contracts, invariants, standards, ACs, halt
  conditions, data-safety rules, user-visible compatibility.
- **Adaptive guidance** — skeleton bodies, helper names, exact decorator syntax, test
  organization, internal mechanics.
- **Discovery budget** — nearby code inspection, current repo patterns, and agent
  judgment inside scope.

Agents may adapt guidance when verified local evidence supports it, but they must keep
hard constraints intact, keep the diff inside scope, and log meaningful deviations.
Contract-changing deviations require Deliverable Owner sign-off, an in-place specification update,
and a change-log entry.

### Agent implementation rules section

Every specification includes a single common **Agent Implementation Rules** section so operational
behavior does not get scattered across the document. The implementation prompt should
point to that section instead of re-copying every rule.

It includes:

- team integration rule: commit/push feature branches only; never merge to the
  integration branch (value captured from Deliverable Owner during intake)
- commit/push guidance: default one coherent green commit per specification; waypoint commits
  only at green recovery points; push on specification completion or explicit handoff/backup
- scope verification topology: full `git diff main --stat` for
  single-specification branches; slice diff / commit inspection for milestone branches
- command working-directory convention: commands run from the repository root, as
  `AGENTS.md` lists them
- run-log maintenance requirements
- execution tracking requirements: the GitHub issue to note progress on
- Lead Agent / Contributor Agent coordination model, including task delegation boundaries
  and the Lead Agent's integration and evidence responsibilities
- shared-checkout serialization rules: order overlapping phases/tasks so agents do not
  overwrite one another, and make the lead responsible for final integration
- fresh-context QA/verifier guidance when the specification calls for independent
  functionality, performance, code-hygiene, security, accessibility, or standards checks
- bounded autonomy rules: hard constraints vs adaptive guidance
- halt conditions

### Halt Conditions (non-negotiable)

Every specification's Agent Implementation Rules include explicit halt conditions. The
Contributor Agent must stop and surface to the user when any of these occur. Common
halt conditions:

1. Any Open Question unresolved before code change.
2. Same automated test fails 3 iterations in a row.
3. `flake8` on the changed Python files fails for a reason not addressable by the obvious fix in 2 iterations.
4. `git diff main --stat` shows a file outside scope.
5. Implementation surfaces a perceived need to modify outside the strict scope directory.
6. A standard not prescribed in the specification matches the file list via the
   `.zazz/standards/index.yaml` lookup.
7. Reference data unavailable (e.g. local test DB lacks the named reference data/period combo).

Tailor halt conditions to the specification. The list above is the minimum.

### Definition of Done — binary checklist

Every specification includes a binary Definition of Done checklist the Contributor Agent works through.
Unchecked boxes go to the user, not self-marked. Includes:

- All §1 required reading consumed; standards-index verification performed.
- All Open Questions resolved with the user.
- All scoped tests green (cite the `python manage.py test` invocations).
- All manual verifications complete (cite paths to evidence).
- `flake8` on the changed Python files exits 0.
- `git diff main --stat` matches §3 exactly.
- All ACs verified (cite the verifying test or command per AC).
- Run-log/tracker record for this specification up to date through final phase,
  including Contributor Agent outcomes when Contributor Agents were used.
- Verifier sub-agent dispatched and returned all-pass.
- PR draft body links to the specification and lists each AC's verification.

### Agent Implementation Prompt

Every specification includes a paste-ready prompt for the Contributor Agent session.
This section appears immediately before the final Implementation And Review Change Log,
so the change log remains the final audit trail. The prompt:

- Names the branch and the specification path.
- Names the run-log path/location when used.
- Names the execution tracking system and required status/update behavior.
- Names prior specifications the agent must read (if this specification depends on others).
- States whether the Lead Agent works alone or delegates to Contributor Agents.
- If Contributor Agents are allowed, tells the Lead Agent how to divide phases or
  tasks, preserve file ownership and scope, collect evidence, reconcile outputs, and
  remain responsible for the final integrated result.
- Tells the Lead Agent to serialize overlapping file work in the shared
  checkout, so delegated tasks do not overwrite each other.
- Names any fresh-context QA agents or verifier agents that should evaluate different
  quality dimensions independently.
- Restates non-negotiable rules (strict scope, halt conditions, standards verification,
  TDD discipline, run-log maintenance).
- Orders the work (read the specification; resolve OQs; execute phases; dispatch verifier).
- Includes the Verifier Agent prompt verbatim.
- Names the deliverable (working code, passing tests, run-log section populated,
  PR draft).

The prompt is paste-ready — the Deliverable Owner can copy it into a fresh agent session and the session bootstraps cleanly.

Tracking in this repository is the GitHub issue named in the specification plus the run log
and the PR evidence. There is no board.

### Implementation And Review Change Log

Every specification ends with an Implementation And Review Change Log. Initial drafts
may say "No changes recorded." After greenlight, accepted Deliverable Owner steering, QA/UAT
findings, PR review feedback, or implementation-discovered bugs that change scope, ACs,
test strategy, execution sequence, public contracts, validation, branch topology, or
user-facing behavior update the relevant specification sections in place.

The change log records the audit trail; it is not a second competing contract. Each
entry should include timestamp, source, changed section links or section numbers, short
rationale, and verification impact. If a future agent needs to understand current
requirements, the body of the specification should read as the current contract. The
change log explains how it got there.

### Sequence diagram (recommended)

A Mermaid sequence diagram showing the end-to-end execution path is recommended in
most specifications. Include for:

- **Multi-actor flows** (CLI → service → DB → renderer; user → API → background job).
- Anything where ordering or ownership is hard to pin down in prose.

Skip for trivial config/docs changes or one-line bug fixes.

### Decisions

Each decision answers "why this over the obvious alternative?" — not neutral
description. If a decision reads like a description, it's incomplete.

### What stays OUT of the specification

- Status fields (Draft/Approved). Workflow state lives in the implementation plan, the
  GitHub issue and the PR — not in the specification.
- Verbatim standards or container-conventions text → cite, don't restate.
- Speculative future work ("we might want to...") → in or out, no middle.
- Execution state, which belongs in the run log or external record rather than the
  specification.

## Specification quality bar

A deliverable specification is complete when:

- Bounded **scope** + explicit **non-goals** + strict scope constraint naming the
  allowed directory.
- Numbered, TDD-grade **ACs** with reference-data sources named.
- **Test Strategy** is high-signal and proportional: every test maps to an AC, invariant,
  public contract, realistic edge case, regression, or named risk, and duplicate/low-value
  tests are explicitly avoided.
- **Decisions** with "why this over the alternative" rationale.
- **Prescriptive Execution Sequence** with phase order and code skeletons.
- **ACs before execution** — acceptance criteria and test strategy are defined before the
  execution sequence.
- **Review shape before execution** — the specification records the approved
  decomposition/review shape and rationale before implementation starts.
- **Agent Implementation Rules** centralized in one section and referenced by the
  implementation prompt.
- **Execution tracking** captured in the implementation rules and prompt: run log and
  GitHub issue.
- **Lead Agent / Contributor Agent coordination model** captured in the implementation rules and prompt,
  including delegation boundaries when Contributor Agents are allowed.
- **Shared-checkout conflict discipline** captured in the implementation rules and
  prompt, including ordered work for overlapping file ownership.
- **Fresh-context QA/verifier guidance** captured when independent quality checks are
  expected.
- **Halt Conditions** explicit and non-negotiable.
- **Definition of Done** binary checklist.
- **Agent Implementation Prompt** paste-ready, includes verifier dispatch.
- **Required reading** cited by section number, not whole documents.
- **Applicable standards** from `.zazz/standards/` cited (prescribed + verify pattern).
- **Deliverable and branch responsibility** identified.
- Sequence diagram included where appropriate.
