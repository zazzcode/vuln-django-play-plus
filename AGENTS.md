# Agent instructions

A Django polls app with intended security flaws, used to test security scanners. Never repair an intended flaw.

## Where things are

- Docs root: `.zazz/`, laid out in [.zazz/README.md](.zazz/README.md). Start with the [implementation plan](.zazz/project/implementation-plan.md).
- Contracts: [specifications](.zazz/specifications/README.md), tracked in git. One specification per deliverable, with the steps for implementing it.
- Rules for flaws, safe twins and names: [lab-examples.md](.zazz/standards/lab-examples.md). Read it before changing application code.
- Standards: [index](.zazz/standards/index.yaml). Load only the entries that match the task; [vulnerable-lab.md](.zazz/standards/vulnerable-lab.md) always applies.
- Run logs, notes and scratch files: `.zazz/ephemeral/`, ignored by git. The current handoff is `.zazz/ephemeral/HANDOFF.md`.
- Commands and app overview: [README.md](README.md) and [CLAUDE.md](CLAUDE.md). Use `scripts/run_local.py` for a temporary database. Specification 004 adds `scripts/answer_key.py`.
- Skills: `.agents/skills/`. Load only the skill that matches the task.

The way of working is a small part of the [Zazz methodology](https://github.com/zazzcode/zazz-skills): a specification is the contract, tests prove its acceptance criteria, and people review and merge.

## Task, document and skill

| Task | Read | Skill |
| --- | --- | --- |
| Write or change a specification | [specifications](.zazz/specifications/README.md), [documentation.md](.zazz/standards/documentation.md) | `spec-builder` |
| Implement a specification | the specification, [lab-examples.md](.zazz/standards/lab-examples.md), [python-django.md](.zazz/standards/python-django.md), [testing.md](.zazz/standards/testing.md) | `spec-driven` |
| Verify acceptance criteria | the specification, [testing.md](.zazz/standards/testing.md) | `qa-testing` |
| Open or update a pull request | [pr-process.md](.zazz/standards/pr-process.md) | `pr-builder` |
| Review a pull request | [vulnerable-lab.md](.zazz/standards/vulnerable-lab.md), the specification, the answer key | `pr-review` |
| Fix review findings | [vulnerable-lab.md](.zazz/standards/vulnerable-lab.md#fixing-review-findings) | `pr-feedback-resolution` |
| Edit documents | [documentation.md](.zazz/standards/documentation.md) | `doc-check` |
| Pause or hand over work | `.zazz/ephemeral/HANDOFF.md` | `handoff` |

## Start and test

Use Python 3.13 in separate environments for Django 5.2.5 and 5.2.20.
See [local setup](README.md#local-setup). Install nothing and start nothing unless the task asks for it.
Keep `sca/requirements.txt` for inventory scans only.

```bash
python -m pip install -r requirements.txt  # requirements-fixed.txt for comparison
python scripts/run_local.py test
python scripts/run_local.py --sqlite test
python scripts/run_local.py manage check
flake8 <changed files>
python scripts/run_local.py serve
```

Run the launcher as an ordinary user. It binds to 127.0.0.1 and removes its temporary
database on exit. Use `serve --port 8021` for a second independent instance.
The all-in-one Docker image remains available with `docker-compose up --build`.

## Rules

- Start on current `main` or a reviewed parent under the [stack rules](.zazz/standards/pr-process.md#dependent-drafts). Open a draft pull request and never merge a PR or force-push. The owner merges; agents push to `main` only when the owner asks for it in the task. Mark it ready for review when the [review-fix loop](.zazz/standards/pr-process.md#pull-requests) is clean.
- This repository is a fork. Pass `--repo zazzcode/vuln-django-play-plus` to every `gh` command, so that nothing reaches the original project.
- Stay in the scope of the specification. Serialize work on shared files.
- The repository is public: no local paths, personal data, real credentials or scanner results.
- Run the lab only on 127.0.0.1.
- Application source must not say where the flaws are. Specifications, tests and the answer key do, so never give them to a scanner.
- Check `git config user.name` (`zazzcode`) before committing. Commit labels are in [pr-process.md](.zazz/standards/pr-process.md).

## Agents

- Every agent shows its role and model when it starts and in every report, and passes an explicit model to any agent it starts.
- Agents share this one checkout; they do not create worktrees or clones, and they own disjoint files.
- Each pull request gets one independent review by an agent or person that did not write it (`pr-review`). Its findings, and the fixes with their commits (`pr-feedback-resolution`), are posted as comments on the pull request.

## Lab rules

The full rules are in [vulnerable-lab.md](.zazz/standards/vulnerable-lab.md); in short:

- The app is vulnerable on purpose and runs on localhost only. All data is synthetic.
- Names, comments, routes, templates and messages in application code never reveal what is vulnerable.
- Each vulnerable example has a proof test and a safe twin, and the twin has a test with the same input.
- Answers live only in the answer key, in `.zazz/` and in the tests that prove them. [answer-material.md](.zazz/standards/answer-material.md) lists every such file.
- A review never reports a planned weakness as a defect, and a fix never removes one. An unplanned weakness gets a key row and a test, or is removed.
- A failing proof of a weakness is a regression: restore the weakness, do not weaken the test.
