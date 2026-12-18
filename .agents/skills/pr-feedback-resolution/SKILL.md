---
name: pr-feedback-resolution
description: "Resolve review feedback on a pull request: verify each finding against the code, implement the ones that hold with failing-first evidence, challenge or defer the rest with a stated rationale and settle each challenge with the PR owner, then commit, push and reply on the PR; use when asked to address, implement, triage, accept or challenge PR review comments, including feedback from a pr-review pass or another agent."
---

# PR feedback resolution

## Purpose

Turn a set of review findings into a resolved PR. Every finding is either **fixed** or
**challenged**. Deferring a finding is a kind of challenge: it accepts the finding but argues
against fixing it in this PR. Each disposition carries evidence, and the PR records which and why. This skill follows the
`pr-review` skill: `pr-review` produces findings, this skill resolves them. The human owner still
decides scope and approval.

A finding is a claim, not an instruction. Read it the way you would read a bug report: reproduce
it, then decide.

## Core rules

- **Verify before acting.** Confirm each finding against the current code, the specification and
  the standards it cites. A reviewer's patch, prototype or "verified" note is input. It is not
  evidence. Apply it only after its tests pass on the branch, and fix it when they do not.
- **Work on the PR's head branch only.** Resolve the head branch from the PR, not from the
  current checkout. Never commit to another branch, and never switch a checkout that another
  session is using.
- **Never remove a planned weakness to make a finding go away.** This application is vulnerable
  on purpose. Read `.zazz/standards/vulnerable-lab.md` first. A finding that asks to repair a
  weakness the answer key lists is rejected with that standard as evidence. An unplanned weakness
  is fixed by giving it a key row and a proof test, or by removing it, as the standard says.
- **Failing first.** For a behavior finding, add the reviewer's case, or your own, as a test.
  See it fail, then fix the code. A fix with no test that would have caught the finding is not
  done.
- **Keep the spec and docs in step.** When a fix changes what the code does, update the
  specification's test table and change log, and every user and architecture document that
  describes the behavior, in the same change.
- **Re-check evidence that depends on behavior.** A fix after recorded acceptance evidence can
  invalidate it. Re-run the proof tests of every example the fix touches, and the answer key
  check when the key exists.
- **Challenge with reasons, never by silence.** Every finding gets a disposition.
- **Fix valid feedback without asking.** When a finding holds and its fix is in scope, fix it.
  Do not ask the owner for permission to fix it. Questions are for challenges.

## Dispositions

| Disposition | When | Record |
|---|---|---|
| Fixed | The finding holds and the fix belongs in this PR | What changed, the test or check that proves it, the commit |
| Fixed differently | The finding holds, but the proposed fix is wrong or incomplete | The fix made and why the proposal was not used as is |
| Challenged: deferred | The finding holds, but fixing it now costs more than it saves (for example, churn on files another open PR is editing) | Where and when it will be done, and who owns it |
| Challenged: rejected | The finding is wrong, out of scope, or conflicts with the spec, an owner decision or a standard | The evidence: a file and line, a spec clause, a test result, an owner decision |

Severity guides urgency, not disposition. A challenge, whether deferred or rejected and of any
severity, is a proposal to the owner (the person who committed or owns the PR), not a final
decision. A challenged `[rock]` or `[boulder]` keeps the PR unapprovable until the owner agrees.

## Where to work

Work in the repository's one checkout, on the PR's head branch. Do not create extra worktrees or
clones. If another session has the checkout on a different branch, or has uncommitted changes there,
stop and ask the owner instead of switching, stashing or resetting.

## Workflow

1. **Collect.** Read every review comment, inline comment and review summary on the PR. Number
   each finding and note its severity, its location and the fix it proposes.
2. **Locate.** Verify the PR's head branch, the base branch and the checkout you will edit, using
   the startup checks of `AGENTS.md`, as "Where to work" describes.
3. **Triage.** For each finding, reproduce it and assign a disposition. When a finding has a
   reasonable reading and the cited rule supports it, implement it. Challenge it only with
   evidence.
4. **Implement.** One logical change per commit, following the commit labels of the PR process
   standard. Tests and answer key rows go in the commit of the code they cover. Check only the
   files you changed with `flake8`.
5. **Verify.** Run the gate that the assigned contract and `AGENTS.md` name. Re-check
   any acceptance evidence the fix may affect. Confirm that only the intended answer key rows changed.
6. **Discuss challenges with the owner.** Fixed findings need no discussion. For each challenged
   finding, start a dialog with the owner before you close it. In one message, give the finding,
   your challenge and its evidence, the alternative (fixing it now, and what that would cost), and
   your recommendation. The owner may accept the challenge, ask for the fix, or redirect you. Fix
   anything the owner sends back, and then go through steps 4 and 5 again. Record each item's final
   outcome, and who decided it, in the challenge comment. If the owner is unavailable, publish the
   fixes and post the challenge comment with each item marked as awaiting the owner's decision.
7. **Publish.** Re-verify the branch, the Git identity and authentication. Then push the head
   branch only, never with force. Pass `--repo zazzcode/vuln-django-play-plus` to every `gh` command. Edit the PR title or body when a finding is about them.
8. **Reply on the PR.** Post one comment that lists the fixed findings, each with its commit and
   evidence. When any finding is challenged, whether deferred or rejected, post a second, separate
   comment that lists those findings and the rationale for each, so the owner can decide on them
   apart from the fixes.
9. **Hand over.** Apply the readiness rule in `.zazz/standards/pr-process.md`, section *Pull
   requests*: it says when the loop is closed and who marks the draft ready. Tell the owner what is
   ready and what still needs their decision. Start the PR comments and the hand-over with your role
   and model.

## Output

The two PR comments are the durable record. Each one names the finding by its original label,
severity and location, so a reader can match it to the review without re-reading the review.

## Halt conditions

Challenges go through the dialog in step 6. The situations below need an answer before the
affected work goes on, so raise each one as soon as it appears. Stop and ask the owner when:

- the only way to do the work is to switch a checkout another session is using;
- a finding can only be resolved by removing or weakening a planned weakness;
- implementing a finding would change scope that the specification or an owner decision fixed;
- the feedback and the specification, or two findings, contradict each other.
