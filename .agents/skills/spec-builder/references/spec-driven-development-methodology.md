# Deliverable Specification Methodology Reference

This reference is the portable spec-builder summary of the Zazz methodology. Repo-local methodology documents and
`AGENTS.md` remain the source of truth when they declare stricter project rules.

## Core Mapping

The stable rule is:

```text
one deliverable = one deliverable specification
```

The flexible rule is where deliverables live during implementation and review:

```text
a branch / PR may contain one deliverable or several ordered deliverables
```

This repository works in one checkout, without extra worktrees or stacked-branch tooling.

For features and deliverables, decomposition is part of specification approval. The
specification defines whether the work is one PR, one milestone PR, sibling PRs, or a
large exception before implementation starts. PR-time review verifies conformance to that
approved shape; it does not invent a new split after coding is already underway.

## Document Locations

When specifications are committed to Git, store them under:

```text
.zazz/specifications/
```

Because the directory already names the artifact type, specification filenames do not need to end in `SPEC`.

In this repository specifications are committed. Related long-lived methodology documents would use these
directories; none exists yet, so create one only when a specification needs it:

- `.zazz/features/` for feature requirements documents.
- `.zazz/architecture/` for architecture documents.
- `.zazz/standards/` for standards.

Architecture documents can be project-level, such as `.zazz/architecture/project-architecture.md`, or
feature-level, such as `.zazz/architecture/{feature-key}-architecture.md`.

## What A Specification Does

A deliverable specification is the executable contract for one deliverable. It captures:

- capability and scope
- approved review shape and decomposition rationale
- required reading
- invariants
- decisions and rationale
- acceptance criteria
- test strategy
- execution sequence
- halt conditions
- definition of done
- implementation prompt
- implementation and review change log
- execution tracking system and Lead Agent / Contributor Agent coordination model

The specification should distinguish hard constraints from adaptive guidance. It should constrain outcomes, contracts,
and boundaries without over-prescribing every internal implementation move.

After greenlight, accepted steering or review feedback updates the affected
specification sections in place. The final Implementation And Review Change Log records
timestamp, source, changed sections, rationale, summary, and verification impact. The
change log is an audit trail, not a second source of current requirements.

## Run Logs

Use a run log when the effort needs append-only execution history: open-question answers, phase progress, deviations,
manual evidence, recovery notes, or verifier output.

In this repository the run log is an ignored local file under `.zazz/ephemeral/`. Work is tracked in GitHub issues of
this repository; the specification names its issue.

## Review Topologies

Use the simplest topology that matches the intended review artifact:

- Single-deliverable branch: one deliverable, one specification, one branch/PR.
- Milestone branch: multiple ordered deliverables and specifications in one branch, reviewed as one PR.
- Sibling branches: multiple independently reviewable branches/PRs.

Keep one deliverable per specification.
Do choose and record the review shape in the specification before implementation starts.
If implementation reveals the shape is wrong, stop for Deliverable Owner sign-off, update the
affected specification sections in place, and record the change in the Implementation
And Review Change Log before continuing.

Do not enforce universal file-count, line-count, or branch-count caps. Instead, optimize for human reviewability:
focused purpose, clear dependency, concrete acceptance criteria, and a PR body that explains what to review.

## Human Review

Agents may commit and push feature branches when instructed, but they must not merge directly into the integration
branch. Integration happens through human PR review.

A strong flow is:

1. Open a draft PR.
2. Run author-side automated agent review and address feedback.
3. Mark the PR ready for formal review.
4. Run or receive formal automated agent review as part of the ready PR process.
5. Require human sign-off before merge.

## Change Rule

If implementation, QA, UAT, or PR review changes the contract or the approved review
shape, update the affected specification sections with Deliverable Owner sign-off and record the
change in the Implementation And Review Change Log. Do not hide contract changes only in
commits, PR comments, or run-log entries.
