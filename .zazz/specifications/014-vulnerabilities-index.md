# 014 Vulnerabilities index and class pages

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `docs-vulnerabilities-index`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/014-vulnerabilities-index-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md), [documentation.md](../standards/documentation.md), [answer-material.md](../standards/answer-material.md), the [answer key](004-answer-key.md) and the [class-page shape](#class-page-shape) below.

## Capability

`docs/` gets one page per example group, so that a person comparing a scanner report with the lab starts at the [vulnerabilities index](../../docs/vulnerabilities.md), reaches the page for a group, and reads every location of that group with its route, its file and symbol, its input and whether a report is expected. The scanning guide is folded into that index, because the two pages were claiming the same facts, and the page of planned examples shrinks to what is genuinely unbuilt.

This specification changes documents only. It adds no route, no test and no key row.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `docs/vulnerabilities.md` | Modified | Absorbs the unique parts of `docs/scanning.md` and links every class page |
| `docs/scanning.md` | Deleted | Its facts move to `docs/vulnerabilities.md`; one owner per fact |
| `docs/vulnerabilities/*.md` | New | One class page per group that has none, listed under [Class pages](#class-pages) |
| `docs/vulnerabilities/accounts.md` | Modified | Extended from `AUTH-001..003` to the whole `AUTH` group |
| `docs/vulnerabilities/sql.md`, `docs/vulnerabilities/orm.md` | Modified | Extended with the `SQL` and `ORM` rows the catalogue already holds past `SQL-009` and `ORM-003` |
| `docs/vulnerabilities/not-yet.md` | Modified | Shrunk to the examples the catalogue does not hold |
| `README.md`, `docs/user-guide.md`, `docs/defective-pins.md` | Modified | Their links to `docs/scanning.md`, see [References](#references) |
| `.zazz/specifications/004-answer-key.md` | Modified | Its two references to `docs/scanning.md`, with a change-log entry |
| `.zazz/standards/answer-material.md` | Modified | The row that names `docs/scanning.md` |
| `.zazz/specifications/README.md`, `.zazz/project/implementation-plan.md` | Modified | The index row and the plan row for this specification |

Out of scope:

- Any change to `polls/`, the other application packages, `tests/` or `tests/catalog.json`. The pages describe the catalogue; they never change it.
- The exploit lab walkthrough, which is specification [015](015-exploit-lab.md).
- A documentation linter or a new test module. The checks of this specification are commands, listed under [Test strategy](#test-strategy).
- Renaming or restructuring the pages that already exist, beyond extending `accounts.md`, `sql.md` and `orm.md`.

## Decisions

- **One page per group, not one page per ID.** A reader arrives from a scanner report with a CWE and a file, and the group is what a CWE maps to. A page per ID would be one page for every catalogue ID, each with two or three rows. Rejected: one page per class (HTML, TPL and OUT share CWE-79's neighbourhood but different sinks) because it would split a group across pages.
- **The pages list what the catalogue holds, they do not freeze an ID list.** `tests/catalog.json` is the source of truth, and specifications 010 to 013 add rows to these groups after this one lands. A page covers its group and grows with it, so a later example adds its row to the page in the same pull request as its code. This is the rule the handoff already states for the exploit lab, applied to the class pages.
- **The scanning guide is folded in, not kept beside the index.** `docs/scanning.md` and `docs/vulnerabilities.md` both described the answer key, the two origins and the export. `documentation.md` gives each fact one owner, and the index is where a reader of the lab arrives. Rejected: keeping the guide and linking it, because the duplicated half would go out of date in one of the two places.
- **The eight references are updated in the same pull request as the deletion.** A deleted page with live links fails the link check, and the check is part of the definition of done of every change.
- **`docs/` stays answer material.** The pages name routes, symbols and inputs, so they stay in [answer-material.md](../standards/answer-material.md) and out of the scanner export. The pages describe effects; they never paste scanner output or published exploit code.
- **The pages name the example IDs.** Unlike application source, `docs/` may name a weakness. IDs are what the reader matches a report against, so a page without them would not do its job.

## Class pages

One page per group. The fifteen groups below have none today. `docs/vulnerabilities.md` links every page in the order of this table.

| Page | IDs | CWE | Subject |
| --- | --- | --- | --- |
| `docs/vulnerabilities/html.md` | `HTML-001` to `HTML-010` | CWE-79 | Stored, reflected and browser-side markup |
| `docs/vulnerabilities/templates.md` | `TPL-001` to `TPL-003` | CWE-1336, CWE-134 | Text used as a template |
| `docs/vulnerabilities/exports.md` | `OUT-001` | CWE-1236 | Spreadsheet export |
| `docs/vulnerabilities/commands.md` | `CMD-001` to `CMD-005` | CWE-78, CWE-88 | Shell lines and search options |
| `docs/vulnerabilities/code.md` | `CODE-001` | CWE-95 | A formula evaluated as code |
| `docs/vulnerabilities/files.md` | `FILE-001` to `FILE-006` | CWE-22, CWE-434 | File paths and uploads |
| `docs/vulnerabilities/network.md` | `NET-001`, `NET-002` | CWE-918 | Outgoing requests |
| `docs/vulnerabilities/navigation.md` | `NAV-001` to `NAV-004` | CWE-601 | Redirects |
| `docs/vulnerabilities/data.md` | `DATA-001` to `DATA-003` | CWE-502, CWE-611 | Deserialization and imports |
| `docs/vulnerabilities/text.md` | `TEXT-001` | CWE-1333 | A pattern that backtracks |
| `docs/vulnerabilities/logging.md` | `LOG-001`, `LOG-002` | CWE-532, CWE-117 | Sign-in data in a log, and a line break in one |
| `docs/vulnerabilities/settings.md` | `CONF-001` to `CONF-006` | CWE-352, CWE-489, CWE-798, CWE-942, CWE-1004, CWE-1021 | Cookie attributes, deployment settings, origins and embedded keys |
| `docs/vulnerabilities/exposure.md` | `INFO-001` to `INFO-004` | CWE-200, CWE-209, CWE-488, CWE-497 | Status pages, error text and cached rows |
| `docs/vulnerabilities/race.md` | `RACE-001` | CWE-362 | A race between two requests |
| `docs/vulnerabilities/callers.md` | `CALL-001`, `CALL-002` | CWE-89, CWE-532 | Routes that share one caller |

The pages that already exist stay as they are, apart from the extensions below:

| Page | Change |
| --- | --- |
| `docs/vulnerabilities/accounts.md` | Covers the whole `AUTH` group. Title, intro, summary rows and notes by ID for `AUTH-001` to `AUTH-012`. |
| `docs/vulnerabilities/sql.md`, `docs/vulnerabilities/orm.md` | Extended with the `SQL` and `ORM` rows the catalogue holds past `SQL-009` and `ORM-003`. |
| `docs/vulnerabilities/access.md`, `mass-assignment.md`, `django-cve.md`, `original-polls.md` | Unchanged. |
| `docs/vulnerabilities/not-yet.md` | Keeps only the examples with no catalogue rows, see [AC4](#acceptance-criteria). |

## Class-page shape

Every page of [Class pages](#class-pages) and the extended `accounts.md` uses the shape of `docs/vulnerabilities/sql.md`:

```markdown
# <Subject> (`<GROUP>-001` to `<GROUP>-00n`, CWE-xxx)

Back to the [vulnerabilities index]: `../vulnerabilities.md`.

One or two sentences: what the rows have in common, and anything the reader needs to
know first, such as a database or a Django version the group depends on.

## Summary

| ID | CWE | Role | Route | File and symbol | Input | Expected finding |

## Notes by ID

- **<ID>:** what the main location does and what the safe twin does instead, in one or
  two sentences. Name the sink and the difference, not the payload.

See also the related page: `<related-page>.md`.
```

- One row per catalogue row, in catalogue order. `Role` is `Main`, `Variant` or `Twin`. `Input` is the catalogue's `input` value, such as `query:term` or `form:value`. `Expected finding` is `Yes` or `No`, from the row's `expectedFinding`.
- `Route` and `File and symbol` come from the row's `route` and `source`. A row with no route (a repository file) prints the file in place of the route and `—` for the symbol.
- The `CWE` column carries the row's `cwe`. Where a group has more than one, the heading lists them all and each row carries its own.
- A group whose rows depend on a database or a Django version says so in the intro and repeats it on the affected rows, as `sql.md` does for `SQL-006` and `SQL-008`.
- The two link targets in the shape are written as code spans, not as live links, so that this specification itself passes the repository's link check. The page a shape is copied into carries the real link.
- No page names a payload, a marker or a proof value. The effects are described, the inputs are named; the exploit lab of specification [015](015-exploit-lab.md) is where a person reproduces them.

## References

`docs/scanning.md` is referenced in eight places. Each one moves to `docs/vulnerabilities.md`, or to the anchor it already had there. The table names each link and its target rather than showing a live link, because a live link to a page this specification deletes would fail the repository's link check.

| File | Today | After |
| --- | --- | --- |
| `README.md` | the scanning-guide link, pointing at `docs/scanning.md` | the same link text, pointing at `docs/vulnerabilities.md#export-source-for-a-scanner` |
| `README.md` | the footer link `Scanning`, pointing at `docs/scanning.md` | the footer link `Export for scanning`, pointing at `docs/vulnerabilities.md#export-source-for-a-scanner`; that line already carries the `Vulnerabilities index` link |
| `docs/user-guide.md` | the scanning-guide link, pointing at `scanning.md#catalogue-in-this-tree` | the vulnerabilities-index link, pointing at `vulnerabilities.md#catalogue-in-this-tree` |
| `docs/defective-pins.md` | the exported-copy link, pointing at `scanning.md#export-source-for-a-scanner` | the exported-copy link, pointing at `vulnerabilities.md#export-source-for-a-scanner` |
| `docs/vulnerabilities.md` | the export link, pointing at `scanning.md#export-source-for-a-scanner` | the export link, pointing at `#export-source-for-a-scanner` |
| `.zazz/specifications/004-answer-key.md` | the scope row `docs/scanning.md` | the row names the index instead, with a change-log entry in that specification |
| `.zazz/specifications/004-answer-key.md` | the definition-of-done bullet naming `docs/scanning.md` | the same, pointing at the index |
| `.zazz/standards/answer-material.md` | the `docs/` row naming `docs/scanning.md` | the row names the index and the exploit lab |

## Acceptance criteria

- **AC1** `docs/scanning.md` is deleted, and no tracked file outside `.zazz/specifications/` and `.zazz/project/` names it. Verified by `git ls-files docs/scanning.md` returning nothing and `git grep -n 'scanning\.md' -- README.md docs/` returning nothing.
- **AC2** `docs/vulnerabilities.md` carries every fact `docs/scanning.md` held and nothing else does: the two answer-key files and their roles, the two origins, the `--check` command, what `expectedFinding: false` means, the catalogue table by group, the export command and what it omits, and the scan-and-compare steps. Verified by reading the two files side by side at the review, and by the link check of AC6.
- **AC3** Every group in `tests/catalog.json` has a class page, and every catalogue ID appears on exactly one class page. Verified by the command in [Test strategy](#test-strategy).
- **AC4** `docs/vulnerabilities/not-yet.md` names no example ID that `tests/catalog.json` holds, and every bullet names a specification that is still open. Verified by the command in [Test strategy](#test-strategy) for the first clause, and by reading the page against the [plan](../project/implementation-plan.md) for the second.
- **AC5** Each of the eight references in [References](#references) is updated, and specification 004 records the change in its change log. Verified by `git grep -n 'scanning\.md'` over the repository showing only the specification text that describes the deletion.
- **AC6** Every relative link in every tracked markdown file resolves. Verified by the tracked-markdown link check of [documentation.md](../standards/documentation.md#checks).
- **AC7** The manual pass of the `doc-check` skill is clean: final newline on every changed file, no trailing whitespace, no merge markers, no absolute local paths, no personal data, no scanner results.
- **AC8** `docs/` stays answer material and out of the scanner export. Verified by `tests/test_wording.py` and by `python scripts/export_scan_source.py <empty dir outside the checkout>` leaving no `docs/` directory.
- **AC9** `flake8` reports nothing and the suite is green on both Django lanes and both databases, so the documentation change broke nothing. Verified by the commands in [Test strategy](#test-strategy).

## Test strategy

This deliverable adds no Python and no test module. Its checks are the repository's own commands, and each one is evidence for an acceptance criterion.

The catalogue-coverage check, for AC3 and AC4. Run it from the repository root; it exits non-zero when a group has no page, when an ID appears on more than one page, or when a page names an ID the catalogue does not hold:

```bash
python - <<'PY'
import json, pathlib, re, sys

GROUPS = ('ORIG', 'SQL', 'ORM', 'CVE', 'ACC', 'MASS', 'AUTH', 'LOG', 'HTML',
          'TPL', 'OUT', 'CMD', 'CODE', 'FILE', 'NET', 'NAV', 'DATA', 'TEXT',
          'CONF', 'INFO', 'RACE', 'CALL')
ID_RE = re.compile(r'(?<![A-Za-z0-9])(?:' + '|'.join(GROUPS) + r')-\d{3}'
                   r'(?:-[A-Z]+)?(?![A-Za-z0-9])')

catalogue = {row['id'].split('/')[0] for row in json.load(open('tests/catalog.json'))}
folder = pathlib.Path('docs/vulnerabilities')
pages = {p.name: set(ID_RE.findall(p.read_text()))
         for p in folder.glob('*.md') if p.name != 'not-yet.md'}

missing = sorted(i for i in catalogue if not any(i in ids for ids in pages.values()))
shared = sorted(i for i in catalogue
                if sum(i in ids for ids in pages.values()) > 1)
invented = sorted({i for ids in pages.values() for i in ids} - catalogue)
index = pathlib.Path('docs/vulnerabilities.md').read_text()
unlinked = sorted(n for n in pages if n not in index)
planned = sorted(set(ID_RE.findall((folder / 'not-yet.md').read_text()))
                 & catalogue)

for label, items in (('missing', missing), ('on two pages', shared),
                     ('not in the catalogue', invented), ('unlinked', unlinked),
                     ('already built', planned)):
    print(f'{label}: {items}')
sys.exit(1 if missing or shared or invented or unlinked or planned else 0)
PY
```

The rest:

- AC6, AC7: the tracked-markdown link check of `documentation.md` and the manual pass of the `doc-check` skill.
- AC8: `tests/test_wording.py`, which already exports the source tree and asserts that `docs/` is absent.
- AC9: `python scripts/run_local.py test` and `python scripts/run_local.py --sqlite test` with `.zazz/ephemeral/default/bin/python` and `.zazz/ephemeral/fixed/bin/python`, and `flake8` over the changed Python files. This change touches no Python, so `flake8` has nothing to report and the suite must stay at its current count.

Existing coverage reused: nothing new is added. A documentation page has no observable behaviour for a Django test to assert, and the checks above cover what the specification claims.

## Order of work

One pull request. The whole change is documentation, it is reviewed by reading it against the catalogue, and splitting it would leave the index pointing at a page that does not exist yet.

1. Fold `docs/scanning.md` into `docs/vulnerabilities.md`: keep the index's own rows, add the two answer-key files, the two origins, the `--check` command, the meaning of `expectedFinding: false`, the export command with what it omits, the verify-the-export step, and the scan-and-compare list. Keep the anchors `#catalogue-in-this-tree` and `#export-source-for-a-scanner` in the new file, because three links point at them.
2. Write the fifteen class pages of [Class pages](#class-pages) in the shape above, from `tests/catalog.json`.
3. Extend `docs/vulnerabilities/accounts.md` to the whole `AUTH` group, and `sql.md` and `orm.md` to the `SQL` and `ORM` rows the catalogue holds.
4. Shrink `docs/vulnerabilities/not-yet.md` to the examples the catalogue does not hold.
5. Update the eight references of [References](#references) and delete `docs/scanning.md`.
6. Run the checks of [Test strategy](#test-strategy) and put each result in the pull request body.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] The catalogue-coverage check exits 0.
- [ ] The tracked-markdown link check reports no broken link.
- [ ] `python scripts/run_local.py test` and `python scripts/run_local.py --sqlite test` are green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated, and the [specifications index](README.md) has the row for this specification.

## Open questions

1. **Page names.** The fifteen slugs in [Class pages](#class-pages) are proposed, not agreed. `commands.md` and `code.md` could be one page, and `settings.md` could be `configuration.md`. Does the owner want different names, or one page per flaw class rather than one per group?
2. **`docs/vulnerabilities/not-yet.md` when nothing is left.** After the last example lands, the page has no content. Delete it then, or keep it with a line saying every group is in the catalogue?

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
