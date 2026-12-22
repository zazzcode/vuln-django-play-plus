# 004 Answer key

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [003](003-shared-data-model.md) |
| Branch | `answer-key`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/004-answer-key-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

A JSON file says for every example location whether a scanner must report it, with class, CWE and request. A command exports the source without this knowledge, so that a tool is measured on code alone.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `tests/catalog.json` | New | written by hand: one entry per location |
| `tests/expected-scanner-findings.json` | New | generated, never edited |
| `scripts/answer_key.py` | New | `--write`, `--check` |
| `scripts/export_scan_source.py` | New | copy for scanners |
| `tests/test_answer_key.py`, `tests/test_wording.py` | New | proofs |
| `docs/scanning.md` | New | how to export, scan and compare |

Out of scope: running or comparing scanners, changes to existing application code.

## Format

The generated file follows the Next.js lab: `generatedFrom`, `scopeNote` and `sources`, with one row per source location.

```json
{
  "id": "SQL-001",
  "role": "main",
  "class": "sql-injection",
  "cwe": "CWE-89",
  "source": "reports/views.py",
  "symbol": "ballot_search",
  "line": 0,
  "method": "GET",
  "route": "/reports/ballots/",
  "input": "query:note",
  "expectedFinding": true,
  "scanner": "SAST",
  "origin": "extension",
  "shape": ["f-string", "cursor"],
  "databases": ["postgresql", "sqlite"],
  "proof": "tests/test_reports_sql.py"
}
```

| Field | Rule |
| --- | --- |
| `id`, `role` | permanent; role is `main`, `variant` or `twin`; unique together |
| `controlFor` | only on twins: list of `id/role` values. Both must exist and have the same CWE as the twin |
| `cwe` | one CWE. A variant may differ from its main example; then the twin has one row per CWE |
| `line` | computed from `symbol` and the catalogue field `anchor`, a piece of code that occurs once in that symbol |
| `scanner` | `SAST` or `SCA`. SCA rows have `package`, `version` and `cve` instead of `symbol` and `line` |
| `route` | `null` when there is no request |
| `origin` | `upstream` for code from the original app, `extension` for new code |
| `entries` | optional, added by [017](017-desk-service.md); absent on most rows. The complete list of gRPC methods or HTTP routes whose requests run the row's code. A gRPC method is `<file>:<Class>.<method>`, an HTTP route is its path pattern. `--check` rejects an empty list, an empty text, and a method text whose file or symbol does not exist |
| `expectedFinding: false` | means only: do not report this CWE here. It does not say that the code is safe in general |

`scopeNote` in the file repeats the last rule and says that findings outside listed locations are neither right nor wrong until somebody has looked at them.

## First rows: the app as it is

Read from the source on 2026-12-15. They get IDs `ORIG-001` and following.

| Class | CWE | Place | Note |
| --- | --- | --- | --- |
| SQL from the request | CWE-89 | `polls/views.py:93-98` | the whole statement is a query parameter. The index link reads the seeded titles on either backend |
| Reflected markup | CWE-79 | `polls/views.py:85-89`, `polls/templates/polls/injector.html:13-17` | path part, decoded twice |
| Reflected markup | CWE-79 | `polls/views.py:107-109`, `polls/templates/polls/search_detail.html:16-18` | form field |
| Markup from query results | CWE-79 | `polls/templates/polls/sequeleye.html:13-17` | database content or a literal in the statement |
| Stored markup | CWE-79 | `polls/templates/polls/index.html:6,15,24` | question text, written in the admin |
| Missing CSRF check | CWE-352 | `polls/views.py:64-81`, `polls/templates/polls/detail.html:12` | vote; the form has no token either |
| Unpublished poll is shown and accepts votes | CWE-862 | `polls/views.py:66` | the detail and result views filter by date, this one does not |
| Lost update | CWE-362 | `polls/views.py:76-77` | read, add one, save |
| Secret and passwords in files | CWE-798 | `vuln_django/settings.py:22`, `Dockerfile:33-35`, `docker-micro.yml:19-21`, `stackhawk.yml:53-55`, `workspaces/management/commands/load_demo.py:108,131` | fallback key and synthetic demo accounts |
| Weak settings | CWE-1188 | `vuln_django/settings.py:28,32` | any non-empty `DEBUG` value, also `False`, switches it on; every host is allowed |
| Cookies without `Secure` | CWE-614 | `vuln_django/settings.py` | Django's default is not changed |
| Request bodies in the log | CWE-532 | `vuln_django/settings.py:52,162-166`, `accounts/middleware.py:4-9` | on original routes the middleware logs headers and body at error level for 4xx and 5xx answers and hides only `Authorization` headers |
| Container runs as root | CWE-250 | `Dockerfile:18-25` | `micro` runs its init process as root. Its launcher, database and web workers run as an ordinary user |
| Outdated packages | CWE-1395 | `sca/requirements.txt` | original pins for inventory scans only. Track installed Django separately in 006 |

The workspace pages filter by membership and role. The API root requires a session. The new account, workspace, discussion and API sections omit the original request-body logger. See `tests/test_workspace_pages.py`.

Safe places in the present app: ORM queries in `polls/views.py:12-42`, escaped output in `detail.html`, `results.html`, `injector.html:9`, `search_detail.html:12` and `sequeleye.html:9`, the redirects in `polls/views.py:81` and `vuln_django/views.py:13`, password validators in `settings.py:101-126`, and scripts with integrity values in `public/base.html`.

Other `csrf_exempt` views only read, so they get no row of their own, except that the SQL page can also write. The function views `index`, `detail` and `results` have no route and get no row.

## Export

`python scripts/export_scan_source.py <folder>` copies the files tracked by git and leaves out `polls/tests.py`, `.zazz/`, `tests/`, `docs/`, `AGENTS.md`, `CLAUDE.md`, `README.md` and `scripts/answer_key.py`. The target must be new or empty and outside the checkout. Scan results are only comparable when they come from this copy.

The original app has telling names and texts. They stay, because existing scan setups use these routes. Reports should therefore count `upstream` and `extension` rows separately.

## Wording test

`tests/test_wording.py` reads the exported files of the new apps and fails on these words in code, comments, file names, templates and messages: `vuln`, `insecure`, `unsafe`, `exploit`, `attack`, `inject`, `malicious`, `hack`, `payload` as a comment, `CWE-`, `CVE-`, example IDs, `TODO fix`. Names that a library requires, such as `UnsafeLoader` or `unsafe_load`, are in a short allowlist. The project package name `vuln_django` stays in the copy, so that paths match the key.

## Acceptance criteria

- **AC1** `--write` creates the file in a stable order; a second run gives no difference.
- **AC2** `--check` fails with a clear message for a missing file or symbol, an anchor that occurs zero or several times, a duplicate ID and role, a twin without `controlFor`, a main row without a twin, a route Django cannot resolve, a proof file that does not exist, and an out-of-date generated file. Verified by one table-driven test with broken catalogues.
- **AC3** All rows of the table above are present and their lines point at the named code.
- **AC4** The export contains none of the excluded paths, and `python manage.py check` passes in it.
- **AC5** The wording test fails for a planted word in a temporary copy.

## Test strategy

The checker uses `ast` for Python and plain text for templates and settings. `upstream` rows need no proof file except for the SQL, markup, CSRF and unpublished-poll rows, which get one small test each. `upstream` rows need no twin.

## Order of work

1. Catalogue, generator, checker, rows of the present app.
2. Export and wording test.

## Definition of done

- [ ] `--check` and the export run in CI.
- [ ] `docs/scanning.md` explains the two files and the two origins.

## Change log

2026-12-15 — The owner requested SCA comparisons in [001](001-python-django-baseline.md). Check the original dependency rows against the preserved inventory. Exclude the route smoke tests from the source export under [answer material](../standards/answer-material.md).

2026-12-15 — [002](002-postgres-without-docker.md) changes the sample link to work on both backends. The existing route, query parameter, view and expected finding remain the same.

2026-12-15 — [002 step 2](002-postgres-without-docker.md#micro-containers-and-ci) moves the default account values and limits the micro root-process row to PID 1. The separate database service and its settings are gone.

2026-12-22 — [017](017-desk-service.md) adds the optional field `entries` for rows whose code runs for several gRPC methods or routes. The other fields and all existing rows stay the same.
