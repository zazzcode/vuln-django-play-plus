# 002 Postgres without Docker

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [001](001-python-django-baseline.md) |
| Branch | `postgres-embedded-1` from `main`, then `postgres-embedded-2` from the reviewed first branch |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/002-postgres-without-docker-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

`python scripts/run_local.py serve` starts a private Postgres, creates the schema, loads the data and runs the app. No Docker, Node or installed database is needed, and everything is gone when it stops.

## Starting point

- `vuln_django/settings.py` already reads `SQL_ENGINE`, `SQL_DATABASE`, `SQL_USER`, `SQL_PASSWORD`, `SQL_HOST` and `SQL_PORT`. Without them the app uses the file `db.sqlite3`.
- Only `docker-micro.yml` uses Postgres, as the service `db`. The all-in-one image uses SQLite.
- The app uses no feature that only Postgres has. One link on the start page reads `sqlite_master` and therefore fails on Postgres.
- `scripts/migrations.sh` waits with `nc`, which the image no longer installs, so the script probably waits forever. Not run.

## Options

The Next.js lab uses PGlite: Postgres compiled to WebAssembly, in the server process, in memory. No Python package does exactly this without Node. Versions and dates were read from PyPI, npm and GitHub on 2026-12-15; these are pre-implementation estimates.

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
| `Dockerfile` | Modified | copy `scripts/` and start the launcher in the `micro` stage. Keep the existing [004 inventory](004-answer-key.md#first-rows-the-app-as-it-is) intact while isolating the database process |
| `nginx.conf.micro` | Modified | proxy to the shared loopback interface |
| `scripts/build-and-run.sh` | Modified | wait for the seeded app without separate setup commands |
| Micro startup and smoke checks in `scripts/` or `tests/` | As needed | forward signals and verify the running stack |
| `.github/workflows/tests.yml` | Modified | run the launcher matrix and a Linux Compose smoke test |
| `scripts/migrations.sh` | Removed | the launcher does this |
| `.travis.yml` and other CI files that call it | Modified | same |
| `polls/templates/polls/index.html` | Modified | the `sqlite_master` link gets a query that works on both databases |
| `README.md`, `CLAUDE.md`, `AGENTS.md` | Modified | commands |
| `docs/user-guide.md` | New | starting, resetting, testing and cleaning up the lab |
| `tests/__init__.py`, `tests/test_run_local.py` | New | discover launcher tests with the Django test runner |

`vuln_django/settings.py` stays as it is. Out of scope: a permanent database, MySQL, new models.

## Launcher

Use global options before the command. Omitting the command starts `serve` on port 8020.

```text
python scripts/run_local.py [--sqlite] [--data-root DIR] serve [--port PORT] [--gunicorn] [--create-superuser]
python scripts/run_local.py [--sqlite] [--data-root DIR] test [arguments ...]
python scripts/run_local.py [--sqlite] [--data-root DIR] manage COMMAND [arguments ...]
```

### Database lifetime

1. Create a private directory with `tempfile.mkdtemp` for every invocation. Use the system temporary directory or the existing parent given by `--data-root`. Never reuse or delete the parent or its other contents.
2. By default start Postgres 16 with `pixeltable-pgserver` and delete its cluster on shutdown. Parse the server URI with `psycopg.conninfo.conninfo_to_dict`. Keep the socket private on macOS and Linux. The package uses trust authentication. Any TCP listener must stay on 127.0.0.1.
3. With `--sqlite`, use a file inside the new directory. Leave the checkout’s `db.sqlite3` alone. Direct `manage.py` use outside the launcher retains its existing defaults.
4. Give all children the same database through a copy of the environment. Discard inherited `SQL_*` settings before setting the backend, database and connection details. Leave the caller’s environment unchanged.

Run embedded Postgres as an ordinary user. Refuse root before initializing the package because version 0.7.2 can create an operating system account and change access permissions on ancestor directories. This restriction does not apply to SQLite.

Keep any fallback socket directory for long paths private to the run and remove it on exit. Reject paths the package cannot safely pass to Postgres before starting it.

### Commands and shutdown

- For `serve` and `manage`, first migrate and run `seed_polls` (`load_demo` from specification 003). A separate seed invocation would lose its data when that invocation exits.
- Bind `serve` only to 127.0.0.1. Accept ports 1 through 65535. Run Django with `--noreload --insecure` so a single child serves local static assets with debug off. With `--gunicorn`, run a foreground master and share the database among its workers.
- Use `manage` for one-off management commands. Require a command and direct server starts to `serve`. Pass the command arguments through.
- Forward `test` arguments to `manage.py test` without a preliminary migration or seed. Django creates the test database.
- Wait for each child. Stop on failure and return a failing status. Handle Ctrl-C and `SIGTERM` through the same cleanup path as normal exit, including during startup. Stop and reap any active child and ensure its workers have exited before stopping Postgres. Remove only directories created for this run. Do not rely on the Django reloader or signal unrelated processes.

## Micro containers and CI

Use only `vuln-proxy` and `vuln-django` in `docker-micro.yml`. Publish nginx on `127.0.0.1:8020` only. Give the app `network_mode: service:vuln-proxy` and remove the proxy’s reverse dependency. This lets nginx reach Gunicorn at `127.0.0.1:8010` without exposing a separate app port. Keep the static files available through nginx.

Preserve the micro container’s default root process as recorded in the [original inventory](004-answer-key.md#first-rows-the-app-as-it-is). PID 1 must forward termination and reap children. Run the launcher, Postgres and Gunicorn as an ordinary user. The launcher owns migration, seeding and shutdown. During micro startup, use `--create-superuser` to create the existing synthetic administrator from the Compose values in that same database before serving. Leave ordinary local runs and the all-in-one SQLite image unchanged.

Remove the separate database service, database environment variables and obsolete migration script. Update its callers to wait for a ready application with a timeout. A later management process would use a different database.

Run GitHub Actions on stacked pull requests as well as pull requests to `main`. For each of the two requirements files, run both launcher test commands from AC5 on Ubuntu. Keep the baseline dependency, Django, migration and lint checks. Run the Compose smoke test on Linux and always tear down its containers. macOS Intel runners are not used.

## Acceptance criteria

- **AC1** With no Docker, Node or Postgres on the path, `python scripts/run_local.py serve` answers `/polls/` with the seeded polls. Verified by `tests/test_run_local.py`, which starts it on a free port.
- **AC2** After Ctrl-C and after `SIGTERM` no Postgres process and no data folder of that run is left. Verified by the same test on macOS and Linux.
- **AC3** A second start shows the original data again.
- **AC4** Two launchers run at the same time without seeing each other's data.
- **AC5** `python scripts/run_local.py test` and `python scripts/run_local.py --sqlite test` are green.
- **AC6** `docker-micro.yml` has no database service, and its pages answer through nginx.

## Test strategy

Use real launcher subprocesses in `tests/test_run_local.py`. Allow up to 60 seconds for each startup and bound shutdown waits. Collect output on failure and clean up even on failed assertions.

- For AC1, request the five sample polls on a free loopback port. Follow the rendered database link on both backends using a portable read of sample data. Keep the original route and view unchanged.
- For AC2, send Ctrl-C to an isolated foreground process group and send `SIGTERM` to the launcher in a separate run. Check the app, database processes and run directory are gone. Verify the supplied parent and an unrelated file survive. Use a separate temporary parent to check that the package leaves no shared lock behind. Check SQLite cleanup and a failed command as well.
- For AC3 and AC4, cast a normal vote, observe the changed count and compare it with a fresh run and a simultaneous second instance. A pair of successful HTTP responses alone cannot establish isolation.
- For AC5, run both commands on both Django lanes. Discover the tests through `tests/__init__.py`. Limit any nested test command to a specific non-launcher test to avoid recursion. Check forwarded arguments, inherited database settings and the seeded `manage` command. Both `manage runserver` and `manage testserver` must fail before migration.
- For AC6, inspect `docker compose -f docker-micro.yml config --services`, then build and start both containers. Check the seeded polls and a static asset through nginx at `http://127.0.0.1:8020`. Post the synthetic admin sign-in with the browser Origin including port 8020 and verify authenticated access. Check published ports, process users and clean shutdown. Record the Linux smoke job and both platforms’ test results.
- Measure startup time, group interruption and the package’s behavior as root in an isolated Python 3.13 container. Report observations by platform. Document where to find leftover directories after an uncatchable `SIGKILL`.

## Order of work

1. Deliver AC1–5 in one draft pull request. Write launcher tests first, then implement the launcher, common dependency, portable example link and setup instructions. The lead coordinates the specification, plan and run log. Assign implementation and tests to one contributor and environment checks and usage docs to another. Serialize shared edits and request one independent review.
2. After independent review and fixes for [step 1](https://github.com/zazzcode/vuln-django-play-plus/pull/4), branch from its reviewed head. Target that parent in the second draft while it remains open. Write the AC6 smoke check first. Assign container startup, nginx, scripts, tests and CI to one contributor. Keep setup documentation and verification separate. Review the step 2 diff against its parent. The owner merges in order.

## Definition of done

- [ ] Step 1 records AC1–5 evidence, startup timing, process group behavior and the container root probe.
- [ ] Step 2 verifies AC6 in Linux CI and runs Postgres and SQLite tests on Ubuntu in both Django lanes.

## Implementation and review change log

### 2026-12-15 15:30 EST — Clarify launcher isolation and review boundaries

**Source.** Pre-implementation comparison with the merged 001 baseline and the owner’s two-step delivery plan.

**Changed sections.** [Scope](#scope), [launcher](#launcher), [test strategy](#test-strategy), [order of work](#order-of-work) and [definition of done](#definition-of-done).

**Rationale.** The concurrency tests need selectable ports. Settings otherwise inherit a database or open the persistent SQLite file. The development server also needs explicit static serving and a predictable child lifetime.

**Summary.** Define per-run storage, non-root Postgres startup, argument forwarding, seeding and shutdown. Include the test package and usage documents. Keep Docker and CI integration in step 2.

**Verification impact.** Exercise AC1–5 against live processes in step 1, including interruption, data isolation and the portable link. Check AC6 and the CI matrix in step 2.

### 2026-12-15 15:39 EST — Verify private locks and the server entry point

**Source.** [Independent review of step 1](https://github.com/zazzcode/vuln-django-play-plus/pull/4#issuecomment-7749075984).

**Changed section.** [Test strategy](#test-strategy).

**Rationale and summary.** The database package selects a shared lock at import time.
Django has two management commands that can start a web server. Check both isolation
requirements in the launcher tests.

**Verification impact.** Confirm the temporary parent stays empty and both server
commands direct callers to `serve` before database setup. Repeat AC1–5.

### 2026-12-15 15:40 EST — Explain the lab to users

**Source.** Owner request for user documentation, upstream credit and CI guidance.

**Changed section.** [Scope](#scope).

**Summary and verification.** Credit the upstream project and distinguish current functionality
from planned examples in the README. Document temporary storage, reset and a CI smoke check in
the user guide. Check the links and run the documented smoke check locally.

### 2026-12-15 15:45 EST — Stack the container and CI changes

**Source.** Owner direction on stacked drafts and inspection of the existing micro setup.

**Changed sections.** Branch, [scope](#scope), [micro containers and CI](#micro-containers-and-ci), [test strategy](#test-strategy), [order of work](#order-of-work) and [definition of done](#definition-of-done).

**Rationale.** The launcher binds to loopback and owns a temporary database. The proxy needs to reach that interface and the administrator must be created during the same invocation.

**Summary.** Base step 2 on the reviewed first draft. Share the proxy network namespace, retain the original container identity and run the launcher as an ordinary user.

**Verification impact.** Exercise both backends across the platform and Django matrix. Verify the two-service stack through nginx on Linux.

### 2026-12-15 15:50 EST — Exercise browser sign-in through nginx

**Source.** [Step 2 independent review](https://github.com/zazzcode/vuln-django-play-plus/pull/5#issuecomment-7749378341).

**Changed section.** [Test strategy](#test-strategy).

**Rationale and verification.** The first check sent a Referer only. Include the browser
Origin and preserve the original Host with its port at the proxy. Verify that Django
accepts the synthetic login and serves the authenticated admin page.

### 2026-12-16 14:15 EST — Drop macOS Intel from CI

**Source.** Owner. macOS Intel runners are end of life, and those jobs were stopping at the runner limit.

**Changed sections.** [Micro containers and CI](#micro-containers-and-ci) and [definition of done](#definition-of-done).

**Rationale.** The hosted Intel jobs did not finish. Ubuntu already runs both Django lanes and both databases.

**Summary.** The test matrix is Ubuntu only.

**Verification impact.** Pull requests no longer wait on `macos-15-intel`. Local macOS runs are unchanged.
