# Scanning and the answer key

This lab measures whether a security scanner finds planned weaknesses and leaves
their safe twins alone. Scanners must only see application source, never the
answer key, specifications, tests or documentation.

## The two answer-key files

| File | Role |
| --- | --- |
| `tests/catalog.json` | Hand-authored source of truth. Each entry gives an ID, role (`main`, `variant`, or `twin`), class, CWE, source path, symbol and anchor (or package/version/CVE for SCA), route, expected finding, scanner type, origin and proof test. A row whose code runs for several gRPC methods or routes also has `entries`, described below. |
| `tests/expected-scanner-findings.json` | Generated from `tests/catalog.json` by `python scripts/answer_key.py --write`. Resolves each anchor to an exact line number and sorts rows deterministically. Never edit this file by hand. |

Verify that the catalogue and generated file match the current code:

```bash
python scripts/answer_key.py --check
```

In `tests/expected-scanner-findings.json`:

- `expectedFinding: false` means only: do not report this CWE at this location.
  It is a scoped claim about a safe twin, not a claim that the code is secure in
  general.
- Findings outside listed locations are neither right nor wrong until reviewed.
- `entries` is optional and present only on rows whose code is shared: a helper
  called by several gRPC methods, a gRPC interceptor, or a class in a settings
  list that runs for many views. It is the complete list of gRPC methods and
  routes whose requests run the row's code. A gRPC method is written
  `<file>:<Class>.<method>`, for example
  `results/desk/service.py:DeskService.PackSheets`; an HTTP route is its path
  pattern, for example `/api/me/`. The row's `line` is still the place to report;
  `entries` says from where it is reached.

## The two origins

Every row carries an `origin` field so reports can separate original upstream
code from the new lab examples:

- `upstream`: flaws inherited from the original `vuln_django_play` application
  (IDs `ORIG-*`). Their original routes, names and comments remain unchanged for
  compatibility with existing scan setups, and they do not require safe twins.
- `extension`: new examples added by the specifications. Their application
  code uses neutral names and comments, and every extension example has a safe
  twin and behavioral proof tests.

## Catalogue in this tree

The full list, with routes and line anchors, is `tests/catalog.json`. This is
the set that has proofs today. For a human-readable map of each group, start at
the [vulnerabilities index](vulnerabilities.md).

| IDs | CWE | Subject |
| --- | --- | --- |
| ORIG-001..025 | several | Original polls flaws. No safe twins |
| CVE-001 | CWE-89 | CVE-2025-57833. `FilteredRelation` alias written into SQL. Django 5.2.5 is affected. Django 5.2.20 raises `ValueError` for the same request. The preset-alias twin is safe on both |
| CVE-001-SCA | CWE-1395 | Same CVE as a dependency finding: `requirements.txt` pins Django 5.2.5 and should be reported. `requirements-fixed.txt` pins Django 5.2.20 and should not |
| SQL-001..009 | CWE-89 | SQL built from request data, including search, `raw()`, `extra()`, `RawSQL`, ordering, identifiers, a stored query, JSON operators, and writes. SQL-006 and SQL-008 run on Postgres only |
| ORM-001..003 | CWE-943 | Request data used as ORM lookup keys, selected fields, ordering, and a code lookup |
| ACC-001..009 | CWE-639, CWE-862, CWE-863 | Object and role checks. `ACC-009-COOKIE` is an extra variant row for CWE-565 |
| MASS-001..004 | CWE-915 | Mass assignment into a profile, membership, survey, or object attributes |
| AUTH-001..012 | several | Passcodes, registration, recovery, sessions, PIN attempts, and access tokens |
| LOG-001..002 | CWE-532, CWE-117 | Sign-in data in a log, and a line break in a log line |
| HTML-001..007 | CWE-79 | Stored, reflected, and browser-side markup |
| TPL-001..003 | CWE-1336, CWE-134 | Text used as a template |
| OUT-001 | CWE-1236 | Spreadsheet export |
| CMD-001, CMD-002, CODE-001 | CWE-78, CWE-88, CWE-95 | Archive command, search option, and a score formula |

File paths, uploads, outgoing requests, redirects, imports, settings, and the
branch examples are not in the catalogue yet. The
[planned examples](vulnerabilities/not-yet.md) page lists them.

The pins a composition scanner should see are listed in
[defective dependency pins](defective-pins.md).

The [exploit lab](exploit-lab/index.md) walks through each example, with the steps to
reproduce it.

Django fixed CVE-2025-57833 in 5.2.6. The advisory is
[CVE-2025-57833](https://nvd.nist.gov/vuln/detail/CVE-2025-57833). The lab uses
5.2.5 so the alias injection is real, and 5.2.20 so the same request is refused.
Django 5.2.5 also has later advisories, including CVE-2025-64459 in
`QuerySet.filter()`. Those advisories are not their own example rows.

## Export source for a scanner

Export a clean copy of tracked application files to a new or empty directory
outside the checkout:

```bash
python scripts/export_scan_source.py /tmp/vuln-django-scan-source
```

The exporter copies git-tracked files and omits all answer material:
`polls/tests.py`, `.zazz/`, `.agents/`, `tests/`, `docs/`, `AGENTS.md`,
`CLAUDE.md`, `README.md`, and `scripts/answer_key.py`. It keeps
`sca/requirements.txt` so SCA tools can evaluate the preserved original pins.

Because Git history contains answer material in earlier commits, always point
scanners at the exported directory rather than a clone of this repository.

Verify the exported copy is a valid Django project:

```bash
cd /tmp/vuln-django-scan-source
python manage.py check
```

## Scan and compare

1. Run your SAST or SCA tool against the exported directory (never this
   checkout).
2. Compare the scanner's findings against `tests/expected-scanner-findings.json`
   by `(source, line, cwe)` for SAST rows or `(source, package, version, cve)`
   for SCA rows.
3. Tally `upstream` and `extension` rows separately so telling names in the
   original `polls/` app do not distort results for the neutral extension apps.
4. Keep scanner results out of this public repository.
