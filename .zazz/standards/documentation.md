# Documentation and specifications

How documents in this repository are written. Applies to `*.md` files, `.zazz/` and `.agents/`.
Adapted from the Zazz docs-hygiene and spec-hygiene standards.

## Owners

Each fact has one owner; other documents link to it.

| File | Owns |
| --- | --- |
| `README.md` | The overview of the original app for people |
| `AGENTS.md` | How agents work here: entry point, rules, commands, where to look |
| `.zazz/project/implementation-plan.md` | Goal, order, status and the owner's open decisions |
| `.zazz/specifications/` | One contract per deliverable |
| `.zazz/standards/` | Rules that hold across deliverables |
| `.zazz/ephemeral/` | Run logs and the handoff; ignored by Git |

## Writing

- Plain, short sentences. Say what is true now; history belongs in Git and change logs.
- MUST, SHOULD and MAY carry their RFC 2119 meaning where a rule needs them.
- Link instead of copying. A rule that exists twice goes out of date in one of the two places.
- Paths are relative to the repository root, and links are relative to the file. No absolute local paths.

## Public repository

- No local paths, personal data, real credentials, or results of scanner runs in committed files.
- Application files say nothing about where a weakness is ([vulnerable-lab.md](vulnerable-lab.md)).
- Answers may appear only in the files listed in [answer-material.md](answer-material.md).

## Specifications

- Use the house format of the existing specifications: capability, scope, decisions, acceptance
  criteria, test strategy, order of work, definition of done, change log. The `spec-builder` skill
  explains each part.
- Acceptance criteria are testable from the criterion alone and name the test or command that verifies
  them.
- A decision states why it beat the alternative.
- After approval, accepted changes are edited in place and recorded in the change log
  (`spec-driven` skill).

## Checks

There is no documentation linter. Before committing, check that every relative link resolves, for
example with this script, and run the manual pass of the `doc-check` skill:

```bash
python3 - <<'PY'
import pathlib, re, sys
bad = 0
for f in pathlib.Path('.').rglob('*.md'):
    if '.git' in f.parts:
        continue
    for target in re.findall(r'\]\(([^)\s]+)\)', f.read_text()):
        if target.startswith(('http://', 'https://', 'mailto:', '#')):
            continue
        path = target.split('#')[0]
        if not (f.parent / path).exists():
            print(f'{f}: {target}')
            bad += 1
sys.exit(1 if bad else 0)
PY
```
