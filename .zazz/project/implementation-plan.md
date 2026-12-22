# Implementation plan

Issue: [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1). Specifications: [index](../specifications/README.md).

## Goal

Turn this small Django polls app into a lab for security scanners, like [vuln-nextjs](https://github.com/zazzcode/vuln-nextjs): many realistic flaws that need Django's ORM and a real data model, a safe twin for each, a local start without Docker, and a machine-readable answer key.

## Starting point

Read from the source on 2026-12-15; the app was not run.

- A fork of [kaakaww/vuln_django_play](https://github.com/kaakaww/vuln_django_play), based on the Django polls tutorial. One app, `polls`, with the models `Question` and `Choice`, seven routes and Django's admin. No Django REST framework, forms, own sign-in, roles or record owners.
- Django 3.2.25 on Python 3.9 with older packages. SQLite by default; Postgres only in `docker-micro.yml`.
- A few flaws, mostly on pages that name them. The inventory with lines is in [004](../specifications/004-answer-key.md#first-rows-the-app-as-it-is).
- No licence file. `setup.py` says BSD, marked as an example.

## Way of working

[AGENTS.md](../../AGENTS.md) is the entry point. It maps each task to its documents and to a skill in `.agents/skills/`: `spec-builder` writes a specification, `spec-driven` implements it, `qa-testing` verifies it, `pr-builder` opens the draft pull request, `pr-review` gives the one independent review, and `pr-feedback-resolution` fixes its findings. The standards are routed by [index.yaml](../standards/index.yaml); [vulnerable-lab.md](../standards/vulnerable-lab.md) applies to every change. The layout of `.zazz/` and the sources of copied files are in [.zazz/README.md](../README.md).

## Result

| | Count |
| --- | --- |
| Examples | 98 |
| Locations in source that must be reported (main and variant; main only in 012 and for two of the three examples of 017) | 177 |
| Dependency row that must be reported (CVE-2025-57833 on the affected Django) | 1 |
| Safe twins in source | 98 |
| Safe twin by version (CVE-2025-57833 on a fixed Django) | 1 |

Counted from the rows of `tests/catalog.json` with origin `extension`. They carry 100 IDs for 98 examples: `CVE-001-SCA` is the dependency row of CVE-001 and `ACC-009-COOKIE` is a second variant of ACC-009, so neither is an example of its own. The 177 locations are 98 main rows, 78 variant rows (20 examples have none) and the `ACC-009-COOKIE` row. The per-specification counts are in the [index](../specifications/README.md).

## Order

Each specification defines its own split into draft pull requests. Once the parent has an independent review and its findings are resolved, the next draft may branch from and target that reviewed parent. The owner merges in dependency order. See [the pull request process](../standards/pr-process.md).

| Step | Specification | Pull requests | Status |
| --- | --- | --- | --- |
| 1 | [001 Python and Django baseline](../specifications/001-python-django-baseline.md) | 1 | [Merged #3](https://github.com/zazzcode/vuln-django-play-plus/pull/3) |
| 2 | [002 Postgres without Docker](../specifications/002-postgres-without-docker.md) | 2 | [Launcher #4](https://github.com/zazzcode/vuln-django-play-plus/pull/4) merged. [Containers and CI #5](https://github.com/zazzcode/vuln-django-play-plus/pull/5) merged |
| 3 | [003 Shared data model and seed data](../specifications/003-shared-data-model.md) | 2 | [Models and demo data #7](https://github.com/zazzcode/vuln-django-play-plus/pull/7) merged. [Member pages and API #8](https://github.com/zazzcode/vuln-django-play-plus/pull/8) merged to `main` |
| 4 | [004 Answer key](../specifications/004-answer-key.md) | 2 | [#9](https://github.com/zazzcode/vuln-django-play-plus/pull/9) and [#10](https://github.com/zazzcode/vuln-django-play-plus/pull/10) are on `main` through [#24](https://github.com/zazzcode/vuln-django-play-plus/pull/24) |
| 5 | [006 CVE-2025-57833](../specifications/006-cve-2025-57833.md) | 1 | [#11](https://github.com/zazzcode/vuln-django-play-plus/pull/11) is on `main` through [#24](https://github.com/zazzcode/vuln-django-play-plus/pull/24) |
| 6 | [005 SQL and ORM](../specifications/005-sql-and-orm.md) | 3 | [#12](https://github.com/zazzcode/vuln-django-play-plus/pull/12), [#13](https://github.com/zazzcode/vuln-django-play-plus/pull/13), and [#14](https://github.com/zazzcode/vuln-django-play-plus/pull/14) are on `main` through [#24](https://github.com/zazzcode/vuln-django-play-plus/pull/24) |
| 7 | [007 Access control and mass assignment](../specifications/007-access-and-assignment.md) | 3 | [#15](https://github.com/zazzcode/vuln-django-play-plus/pull/15) and [#16](https://github.com/zazzcode/vuln-django-play-plus/pull/16) are on `main` through [#24](https://github.com/zazzcode/vuln-django-play-plus/pull/24). [#17](https://github.com/zazzcode/vuln-django-play-plus/pull/17) is a draft for MASS-001..004 and targets `main` |
| 8 | [008 Accounts and logging](../specifications/008-accounts-and-logging.md) | 3 | [#18](https://github.com/zazzcode/vuln-django-play-plus/pull/18) AUTH-001..003, [#19](https://github.com/zazzcode/vuln-django-play-plus/pull/19) AUTH-004..009, [#20](https://github.com/zazzcode/vuln-django-play-plus/pull/20) AUTH-010..012, LOG-001, and LOG-002. LOG-001 logs the password and the API token. Drafts stacked above #17 |
| 9 | [009 Output and templates](../specifications/009-output-and-templates.md) | 3 | [#21](https://github.com/zazzcode/vuln-django-play-plus/pull/21) HTML-001..004, [#22](https://github.com/zazzcode/vuln-django-play-plus/pull/22) HTML-005..007, [#23](https://github.com/zazzcode/vuln-django-play-plus/pull/23) TPL-001..003 and OUT-001. Drafts stacked above #17 |
| 10 | [010 Files, commands, network, data](../specifications/010-files-commands-network.md) | 4 | [#25](https://github.com/zazzcode/vuln-django-play-plus/pull/25) is merged for CMD-001, CMD-002, and CODE-001. [#30](https://github.com/zazzcode/vuln-django-play-plus/pull/30) is FILE-001 to FILE-003. Step 3, NET-001, NET-002, and NAV-001, is [#31](https://github.com/zazzcode/vuln-django-play-plus/pull/31). Step 4, DATA-001 to DATA-003 and TEXT-001, is on `examples-files-4` |
| 11 | [011 Settings, exposure, race](../specifications/011-settings-and-exposure.md) | 3 | Step 1, CONF-001 to CONF-006, merged through [#33](https://github.com/zazzcode/vuln-django-play-plus/pull/33). Step 2, INFO-001 to INFO-004, is [#35](https://github.com/zazzcode/vuln-django-play-plus/pull/35). Step 3, RACE-001, is on `examples-settings-3` |
| 12 | [012 Branch examples](../specifications/012-branch-examples.md) | 4 | Step 1, SQL-010, SQL-011, CMD-003, CMD-004, ORM-004 and ORM-005, merged through [#38](https://github.com/zazzcode/vuln-django-play-plus/pull/38). Step 2, HTML-008, FILE-004, NAV-002, SQL-012 and FILE-006, is [#39](https://github.com/zazzcode/vuln-django-play-plus/pull/39) on `examples-branches-2`. Step 3, CMD-005, FILE-005, HTML-009 and NAV-003, is [#41](https://github.com/zazzcode/vuln-django-play-plus/pull/41) on `examples-branches-3`. Step 4, HTML-010, SQL-013 and NAV-004, is [#42](https://github.com/zazzcode/vuln-django-play-plus/pull/42) on `examples-branches-4`. Includes `if` / `elif` / `else`, a value stored in a dictionary then used, and dispatch through a dictionary, `getattr` or a class-based view's method. Routes do not need a UI link |
| 13 | [013 Shared callers](../specifications/013-shared-callers.md) | 1 | [Draft #29](https://github.com/zazzcode/vuln-django-play-plus/pull/29) implements CALL-001 and CALL-002. Hours does not call the price function. `/api/preview/listed/` is the twin prefix |
| 14 | [014 Vulnerabilities index and class pages](../specifications/014-vulnerabilities-index.md) | 1 | Not started. Documents only: one page per example group in `docs/vulnerabilities/`, the scanning guide folded into the index, and the planned-examples page shrunk to what is unbuilt |
| 15 | [015 Exploit lab](../specifications/015-exploit-lab.md) | 1 | Not started. Documents only: one page per area in `docs/exploit-lab/`, extending what #38 and #39 started |
| 17 | [017 Desk service](../specifications/017-desk-service.md) | 1 | On `examples-desk-service`. CALL-003 to CALL-005: a gRPC desk and kiosk with two interceptors and a shared helper, and the REST framework throttle list. Adds the optional key field `entries` |

Steps 1 to 4 must be in this order. Steps 5 to 13 depend only on step 4, but work on them one after another, because they share `api/`, `accounts/`, the settings, the root URLs and the key. Steps 14 and 15 change `docs/` only, so they do not serialize with the others and may land at any time; each grows a page as the examples it describes arrive.

## Code shapes that are hard for scanners

| Shape | Examples |
| --- | --- |
| Class-based views and mixins | SQL-001, SQL-005, ORM-002, ACC-002, ACC-004, TPL-003, NAV-001 |
| Helpers in other modules | SQL-001, SQL-008, CVE-001, MASS-004, AUTH-007, CMD-001, CALL-001 |
| Custom managers and querysets | SQL-002, SQL-003 |
| Signals | SQL-007, NET-001 |
| Middleware | ACC-007, LOG-001, CONF-003, CONF-006, CALL-002 |
| Loops and comprehensions | SQL-001, SQL-006, SQL-009, ORM-001, MASS-004, HTML-001, TPL-002 |
| Decorators | ORM-003, ACC-005, CONF-003 |
| Value stored first, used later | SQL-007, HTML-001, TPL-003, DATA-001 |
| Framework option with no effect | ACC-004, ACC-008, MASS-002 |
| `match` statements: same case, after the match, shared patterns, default, guard, no default | SQL-010, CMD-003, HTML-008, FILE-004, NAV-002, ORM-004 |
| The same logic with `if`, `elif` and `else` | SQL-011, CMD-004, ORM-005 |
| Dispatch through a dictionary, `getattr` or a class-based view's method | CMD-005, FILE-005, HTML-009, NAV-003 |
| Early exit next to a branch that only warns | SQL-012, FILE-006 |
| Value or container element joined after the branches | CMD-003, CMD-004, HTML-010 |
| Branch chosen in the query, data in a JSON body, and the reverse | SQL-013, NAV-004 |

## Owner decisions

1. **Default Django release.** Use 5.2.5 for the lab and 5.2.20 for comparison. See the [version decision](../specifications/006-cve-2025-57833.md#version-decision).
2. **Database.** Use real Postgres with temporary files through `pixeltable-pgserver` and keep SQLite as the fallback.
3. **Old package pins.** Retain the original manifest for software composition analysis (SCA) only, separate from both runtime lanes in [001](../specifications/001-python-django-baseline.md).
4. **Licence.** Leave the licence file absent. Clarify the terms with the original project before copying code elsewhere.

## Decisions for the owner

**Licence of the review fix skill.** `pr-feedback-resolution` comes from a project published under the GNU GPL version 3; the other skills come from an MIT project, whose licence is kept in `.agents/LICENSE-zazz-skills`. Keep the skill under its terms; or, as its author, allow it here without them; or replace it.

## Done when

- `python scripts/run_local.py serve` starts the lab without Docker, and stopping it leaves nothing behind.
- All 98 examples have proofs that pass on both Django lanes.
- The answer key check and the export run in CI, and the export names no flaw.
