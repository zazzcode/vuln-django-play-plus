# Branch workflow (spec-builder)

Use this workflow for every topology this repository uses:

- single-deliverable branch
- milestone branch with multiple deliverables and specifications in one branch
- sibling branches where each branch has its own specification or small specification group

The stable rule is one deliverable per specification. The flexible part is where those
deliverables live during implementation and review.

For features and deliverables, the specification must approve the review shape before
implementation starts. Use this workflow to document one PR, one milestone PR, sibling
PRs, or a large exception.

## Naming and location

- Specification path: `.zazz/specifications/<number>-<slug>.md`, tracked in Git, with a row in
  `.zazz/specifications/README.md` and a step in `.zazz/project/implementation-plan.md`.
- Run log: `.zazz/ephemeral/<spec-file-name>-run-log.md`, ignored by Git.
- Branches start from `main`. Never write specifications or implementation files directly on `main`.

## Workflow

1. Confirm the current branch and intended review artifact.
2. Confirm whether this is:
   - one deliverable / one specification / one PR;
   - multiple deliverables / multiple specifications / one PR;
   - multiple sibling branches / separate PRs.
3. Record the decomposition rationale: why this review shape is approved and why the
   alternatives were rejected.
4. Choose the next free number under `.zazz/specifications/`.
5. Resolve the run-log path. Reuse the milestone run log when multiple specifications
   share one branch or one review artifact.
6. Draft the specification in the house format of the existing specifications, using
   `regular-specification-template.md` as a checklist.
7. Read this skill's bundled `references/spec-driven-development-methodology.md`.
8. Read `.zazz/standards/index.yaml`; load standards whose `applies_to` matches files this
   specification will affect. Examples always load `vulnerable-lab.md` and `lab-examples.md`.
9. Iterate to Deliverable Owner approval.

## Output

- One specification file for the deliverable, plus its rows in the specification index and the plan.
- A run-log path referenced by the specification when a run log is used.
- No separate execution document.

For milestone branches, repeat this workflow once per deliverable/specification while preserving
one shared run log and one intended PR review artifact.
