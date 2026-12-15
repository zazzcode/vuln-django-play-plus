# Pull request process

How branches, commits and pull requests work here. Adapted from the Zazz PR process standard; the
lab rules in [vulnerable-lab.md](vulnerable-lab.md) apply to every pull request.

## Repository

- This repository is a public fork. All branches and pull requests stay in
  `zazzcode/vuln-django-play-plus`. Pass `--repo zazzcode/vuln-django-play-plus` to every `gh` command,
  so that nothing reaches the original project.
- Start the first branch from an up-to-date `main`. Use the branch names in the specification.

## Dependent drafts

1. Use one checkout. The bottom draft targets `main`. Before stacking a dependent change, verify
   that the parent has passed its checks, received an independent review and resolved its findings.
2. Create the child from the reviewed parent tip and target that parent branch. Record the stack
   order in the PR and verify the remote base and the parent-to-child diff. Use the `gh-stack`
   workflow when available. If the extension cannot honor the required repository flag, use
   `gh pr create --repo zazzcode/vuln-django-play-plus --draft --base <parent> --head <child>`.
3. When a parent changes, update dependent branches in order and repeat the affected checks.
   Rebase unpublished branches. Merge parent updates into published branches and push normally.
   Avoid stack sync operations that rewrite published history.
4. The owner merges from the bottom up. After a parent lands, verify the next draft targets
   `main` and contains only its own changes. Update its base if needed and repeat the checks.

## Commits

- One logical change per commit. Tests and key rows go in the commit of the code they cover.
- Messages say what changed and why. Messages of commits that touch application code use neutral words,
  like application code itself.
- Titles begin with a bracketed label: `[APP]` application code, `[TEST]` tests only, `[KEY]` the answer
  key and its scripts, `[CI]` workflows and tooling, `[DOC]` documents, specifications and standards,
  `[AGENT]` `.agents/` and agent configuration. Combine labels with `+` and no spaces: `[APP+TEST]`.
- Check `git config user.name` before committing.

## Pull requests

- Open every pull request as a draft, from the first checkpoint on. The owner marks it ready and merges.
  Agents never merge and never force-push, and they push to `main` only when the owner asks for it in the
  task. Carry a fix upward by merging, not by
  rewriting pushed history.
- One logical change per pull request. A specification with several numbered steps gets one pull
  request per step.
- The body links the issue (`Refs #<n>`) and the specification, lists each acceptance criterion with its
  command and result, and lists the key rows the change adds or changes. The `pr-builder` skill drafts it.
- Every pull request gets one independent review by a person or an agent that did not write it, with the
  `pr-review` skill. Its findings, and the fixes with their commits, are posted as comments on the pull
  request (`pr-feedback-resolution` skill). Agents show their role and model in each comment.
- A pull request is ready for the owner when its review is posted, its tests pass and it has no
  conflict with its current base. Say which of the three is missing.
- After a pull request is ready, update the status in the
  [implementation plan](../project/implementation-plan.md) and add a note to the issue.
