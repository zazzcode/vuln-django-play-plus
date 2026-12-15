# 002 Postgres without Docker

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [001](001-python-django-baseline.md) |
| Branch | `postgres-embedded`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/002-postgres-without-docker-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

`python scripts/run_local.py serve` starts a private Postgres, creates the schema, loads the data and runs the app. No Docker, Node or installed database is needed, and everything is gone when it stops.

## Current state

- `vuln_django/settings.py` already reads `SQL_ENGINE`, `SQL_DATABASE`, `SQL_USER`, `SQL_PASSWORD`, `SQL_HOST` and `SQL_PORT`. Without them the app uses the file `db.sqlite3`.
- Only `docker-micro.yml` uses Postgres, as the service `db`. The all-in-one image uses SQLite.
- The app uses no feature that only Postgres has. One link on the start page reads `sqlite_master` and therefore fails on Postgres.
- `scripts/migrations.sh` waits with `nc`, which the image no longer installs, so the script probably waits forever. Not run.

## Options

The Next.js lab uses PGlite: Postgres compiled to WebAssembly, in the server process, in memory. No Python package does exactly this without Node. Versions and dates were read from PyPI, npm and GitHub on 2026-12-15; nothing was installed.

| Option | Where the data is | Node | Platforms | Django and psycopg | State |
| --- | --- | --- | --- | --- | --- |
| [pixeltable-pgserver](https://pypi.org/project/pixeltable-pgserver/) 0.7.2 | real Postgres 16 or 18 process, files in a folder that can be deleted at exit | no | wheels for macOS (Intel, Arm), Linux (x86, Arm), Windows; Python 3.10 to 3.15 | standard backend through a socket | released November 2026; made for one product, few outside users |
| [pgserver](https://pypi.org/project/pgserver/) 0.1.4 | same design, Postgres 16.2 | no | no wheels for Python 3.13 or Arm Linux | standard backend | last release June 2024 |
| [pgembed](https://pypi.org/project/pgembed/) 0.2.0 | same design | no | Python 3.12 to 3.14, no Intel Mac | standard backend | March 2026 |
| [pg0-embedded](https://pypi.org/project/pg0-embedded/) 0.18.1 | Postgres 18 process, files kept in the home folder by default | no | macOS, Linux, Windows | standard backend, TCP port | November 2026, active |
| [py-pglite](https://github.com/wey-gu/py-pglite) 0.5.3 | PGlite, in memory | yes, runs `npm install` at first start | where Node runs | has a Django test backend; one connection at a time; no `CREATE DATABASE` | last release September 2025, pins old PGlite versions |
| [pglite-socket](https://pglite.dev/docs/pglite-socket) 0.3.4 | PGlite, in memory | yes | where Node runs | standard backend without SSL; several connections share one, "not all cases might be covered" | December 2026, active |
| [testing.postgresql](https://pypi.org/project/testing.postgresql/) 1.3.0 | temporary folder | no | needs an installed Postgres | standard backend | last release 2016 |
| [pytest-postgresql](https://pypi.org/project/pytest-postgresql/) 11.0.0 | temporary folder | no | needs an installed Postgres | fixtures for pytest, not for serving an app | December 2026, active |
| SQLite | file or memory | no | all | Django's own backend | always there, but not Postgres |

## Decision

**Use `pixeltable-pgserver` with a temporary folder that is deleted at exit.** It is the only option that gives a complete, current Postgres from `pip install` alone on all usual platforms. The data is in temporary files, not purely in memory; on Linux the folder can be placed in `/dev/shm`, which is memory.

**Fallback: SQLite**, chosen with `--sqlite` or by running `manage.py` without the variables. It is enough for most pages. These need Postgres and are skipped in tests with a reason: JSON operators (`->>`, `@>`), `ILIKE` in raw SQL, `information_schema`, row locks, and several statements in one `execute`, which Python's [sqlite3](https://docs.python.org/3/library/sqlite3.html) refuses.

Rejected: PGlite, because it adds Node and one shared connection to a Python app whose race example needs two. If the chosen package is abandoned, only `scripts/run_local.py` changes; pg0-embedded is the next candidate.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `scripts/run_local.py` | New | the launcher |
| `requirements-common.txt` | Modified | `pixeltable-pgserver==0.7.2` |
| `docker-micro.yml` | Modified | remove the service `db` and the `SQL_*` values; the app container runs the launcher |
| `Dockerfile` | Modified | copy `scripts/`, start command of the `micro` stage |
| `scripts/build-and-run.sh` | Modified | no separate migration step |
| `scripts/migrations.sh` | Removed | the launcher does this |
| `.travis.yml` and other CI files that call it | Modified | same |
| `polls/templates/polls/index.html` | Modified | the `sqlite_master` link gets a query that works on both databases |
| `README.md`, `CLAUDE.md` | Modified | commands |
| `tests/test_run_local.py` | New | proofs |

`vuln_django/settings.py` stays as it is. Out of scope: a permanent database, MySQL, new models.

## Launcher

Commands: `serve` (default, `runserver 127.0.0.1:8020`), `serve --gunicorn`, `test [arguments]`, `manage <arguments>`. Options: `--sqlite`, `--data-root <folder>`.

Steps of `serve`:

1. Create a private folder with `tempfile.mkdtemp`.
2. Start Postgres with `get_server(folder, cleanup_mode="delete", postgres_version=16)`.
3. Read host, port, user and database from `server.get_uri()` with `psycopg.conninfo.conninfo_to_dict`. Set the `SQL_*` variables for child processes only. On macOS and Linux the host is a socket folder; on Windows it is 127.0.0.1 with a free port.
4. Run `manage.py migrate`, then the seed command (`seed_polls`, from specification 003 on `load_demo`).
5. Start the server as a child process and wait for it.
6. In `finally`, stop the child, then the database. Turn `SIGTERM` into a normal exit, because Python would otherwise skip `finally`.

The launcher owns the database and the app is a child, so that Django's reloader and several gunicorn workers use the same database. `test` starts Postgres and runs `manage.py test`; Django then creates its own test database on it.

The package starts Postgres with `trust` authentication. That is acceptable only because the socket folder is private to the user. Do not offer an option for other addresses.

## Acceptance criteria

- **AC1** With no Docker, Node or Postgres on the path, `python scripts/run_local.py serve` answers `/polls/` with the seeded polls. Verified by `tests/test_run_local.py`, which starts it on a free port.
- **AC2** After Ctrl-C and after `SIGTERM` no Postgres process and no data folder of that run is left. Verified by the same test on macOS and Linux.
- **AC3** A second start shows the original data again.
- **AC4** Two launchers run at the same time without seeing each other's data.
- **AC5** `python scripts/run_local.py test` and `python scripts/run_local.py --sqlite test` are green.
- **AC6** `docker-micro.yml` has no database service, and its pages answer through nginx.

## Test strategy

Tests start the launcher as a real process, because start and stop are the feature. Give each start a time limit of 60 seconds. `SIGKILL` cannot be handled; the README says where left-over folders are.

Not verified and to be measured first: start time, behaviour under Ctrl-C when the whole process group gets the signal, and the package inside the Python 3.13 image as root.

## Order of work

One pull request for launcher, tests and README; a second one for Docker and CI files.

## Definition of done

- [ ] Measured start time and the three open points above are in the pull request.
- [ ] CI runs the Postgres tests on Linux and macOS, on both Django lanes.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
