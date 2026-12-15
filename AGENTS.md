# Agent instructions

A Django polls app with intended security flaws, used to test security scanners. Never repair an intended flaw.

## Where things are

- Docs root: `.zazz/`. Start with the [implementation plan](.zazz/project/implementation-plan.md).
- Contracts: [specifications](.zazz/specifications/README.md), tracked in git. One specification per deliverable, with the steps for implementing it.
- Rules for flaws, safe twins and names: [lab-examples.md](.zazz/standards/lab-examples.md). Read it before changing application code.
- Run logs, notes and scratch files: `.zazz/ephemeral/`, ignored by git.
- Commands and app overview: [README.md](README.md) and [CLAUDE.md](CLAUDE.md). `scripts/run_local.py` and `scripts/answer_key.py` exist only after specifications 002 and 004.

The way of working is a small part of the [Zazz methodology](https://github.com/zazzcode/zazz-skills): a specification is the contract, tests prove its acceptance criteria, and people review and merge.

## Rules

- Work on a branch from `main`, open a draft pull request, and do not merge or force-push.
- This repository is a fork. Pass `--repo zazzcode/vuln-django-play-plus` to every `gh` command, so that nothing reaches the original project.
- Stay in the scope of the specification. Serialize work on shared files.
- The repository is public: no local paths, personal data, real credentials or scanner results.
- Run the lab only on 127.0.0.1.
- Application source must not say where the flaws are. Specifications, tests and the answer key do, so never give them to a scanner.
