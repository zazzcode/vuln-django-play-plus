# Scanning and the answer key

This lab measures whether a security scanner finds planned weaknesses and leaves
their safe twins alone. Scanners must only see application source, never the
answer key, specifications, tests or documentation.

## The two answer-key files

| File | Role |
| --- | --- |
| `tests/catalog.json` | Hand-authored source of truth. Each entry gives an ID, role (`main`, `variant`, or `twin`), class, CWE, source path, symbol and anchor (or package/version/CVE for SCA), route, expected finding, scanner type, origin and proof test. |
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

## The two origins

Every row carries an `origin` field so reports can separate original upstream
code from the new lab examples:

- `upstream`: flaws inherited from the original `vuln_django_play` application
  (IDs `ORIG-*`). Their original routes, names and comments remain unchanged for
  compatibility with existing scan setups, and they do not require safe twins.
- `extension`: new examples added by specifications 005 through 012. Their
  application code uses neutral names and comments, and every extension example
  has a safe twin and behavioral proof tests.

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
