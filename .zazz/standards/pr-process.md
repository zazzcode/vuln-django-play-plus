# Pull request process

How branches, commits and pull requests work here. Adapted from the Zazz PR process standard; the
lab rules in [vulnerable-lab.md](vulnerable-lab.md) apply to every pull request.

## Repository

- This repository is a public fork. Every pull request targets `main` of
  `zazzcode/vuln-django-play-plus`. Pass `--repo zazzcode/vuln-django-play-plus` to every `gh` command,
  so that nothing reaches the original project.
- Work on a branch from an up-to-date `main`, named in the specification.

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
  conflict with `main`. Say which of the three is missing.
- After a pull request is ready, update the status in the
  [implementation plan](../project/implementation-plan.md) and add a note to the issue.
