# .zazz

Internal documents for building this lab with the [Zazz methodology](https://github.com/zazzcode/zazz-skills).
Agents start at [AGENTS.md](../AGENTS.md). Everything here names the planned weaknesses, so none of
it is given to a scanner ([answer-material.md](standards/answer-material.md)).

## Layout

| Path | Contents | In Git |
| --- | --- | --- |
| [project/implementation-plan.md](project/implementation-plan.md) | Goal, order of the specifications, status, the owner's open decisions | yes |
| [specifications/](specifications/README.md) | One contract per deliverable, with its index | yes |
| [standards/](standards/index.yaml) | Rules that hold across deliverables, routed by `index.yaml` | yes |
| `ephemeral/` | Run logs, `HANDOFF.md`, scratch | no, ignored by [.gitignore](.gitignore) |

Skills live in [.agents/skills/](../.agents/skills/). Each one is loaded only for its task; `AGENTS.md`
says which.

## Sources of copied files

The framework files were copied and then adapted for this lab: no worktrees, stacks or boards; `main`
as the integration branch; GitHub issues as the tracker; and the lab rules of
[vulnerable-lab.md](standards/vulnerable-lab.md) for review and fixing.

| Files | Source | Commit |
| --- | --- | --- |
| `.agents/skills/spec-builder/` (`SKILL.md`, `regular-branch-workflow.md`, `regular-specification-template.md`, `references/`) | [zazzcode/zazz-skills](https://github.com/zazzcode/zazz-skills) | `fe0b3bf` |
| `.agents/skills/spec-driven/`, `pr-builder/`, `pr-review/`, `qa-testing/`, `doc-check/`, `handoff/` | zazzcode/zazz-skills | `fe0b3bf` |
| `.agents/skills/pr-feedback-resolution/` | [zazzcode/zazzles](https://github.com/zazzcode/zazzles) | `e888efd` |

zazz-skills is under the MIT licence; its licence text, with the copyright notice, is in
[LICENSE-zazz-skills](../.agents/LICENSE-zazz-skills).
zazzles is published under the GNU GPL version 3. Whether its skill may be used here under other
terms is an open decision of the owner; see the [implementation plan](project/implementation-plan.md#decisions-for-the-owner).

The standards were written for this lab. `pr-process.md`, `documentation.md` and `testing.md` follow
the structure of the Zazz standards of the same topics, shortened; the lab rules and the shape of
`AGENTS.md` follow the vulnerable Next.js lab [zazzcode/vuln-nextjs](https://github.com/zazzcode/vuln-nextjs)
(commit `aeae20a`). `lab-examples.md` and everything under `project/` and `specifications/` were
written for this repository.
