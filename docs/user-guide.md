# Run and reset the polls lab

Use this lab on **127.0.0.1 only**, with synthetic data. It builds on
[kaakaww/vuln_django_play](https://github.com/kaakaww/vuln_django_play).
The original project provides the polls app. This fork adds a repeatable test
environment for comparing application code and dependency scanners. The
weaknesses that have proofs, including Django CVE-2025-57833, are listed in
the [README](../README.md#weaknesses) and the [scanning guide](scanning.md#catalogue-in-this-tree).

## Start the lab

Complete the [Python 3.13 setup](../README.md#local-setup) once. In the
activated environment, run this command from the repository root.

```bash
python scripts/run_local.py serve
```

Open [the polls](http://127.0.0.1:8020/polls/). You should see five questions.
Choose **Which season do you prefer?**, vote for **Spring**, and check that the
results show one vote. The application and database stay up while this command runs.

The launcher uses **PostgreSQL 16** from `pixeltable-pgserver==0.7.2`.
Postgres keeps its data in a private temporary directory on disk. This gives
Django a real database with separate connections for requests and tests.
The local server and Django test suite run without nginx or Docker. They need
no Node, database administrator account or running database service.

If your browser cannot reach the site, check that the launcher is still
running and use the port it printed. Opening a bookmark does not start
the server. If another app uses 8020, use the second port shown below.

## Explore workspaces

Use the [demo accounts](../README.md#usage) only in this local lab. If you
already installed the earlier polls app, run `python -m pip install -r requirements.txt`
in the default environment or use `requirements-fixed.txt` in the comparison
environment. Restart the launcher to load the new apps.

1. Open [Workspaces](http://127.0.0.1:8020/workspaces/) and sign in as
   `ben` with `benpassword`.
2. Open **North**. Ben is a voter here and sees the two published surveys.
   Open **Community garden** and follow the results and comments links.
   The results include historical votes. Hidden comments stay out of the list.
3. Return to Workspaces and open **South**. As its owner, Ben can also
   see the draft. Editors can see drafts in their own workspace too.
4. Open the [API root](http://127.0.0.1:8020/api/) in the same browser.
   It returns an empty JSON object until resources are registered.
   Sign out from the workspace pages and refresh the API. Expect HTTP 403.
5. Sign in as `dan` with `danpassword`. Only South is listed.
   [North](http://127.0.0.1:8020/workspaces/north/) returns HTTP 404.

The original polls and workspace pages have separate entry links. The
workspace pages are read-only. The demo administrator has no workspace
memberships and can manage records in Django admin.

## Reset the lab

1. Press Ctrl-C in the terminal running the lab. Wait for the command to finish.
2. Run `python scripts/run_local.py serve` again.
3. Open the same poll. The choices start at zero votes again.

Each start loads five polls, ten choices and the [workspace demo](../README.md#usage).
In [Django admin](http://127.0.0.1:8020/admin/), open **Surveys** to see
the six records. Each workspace has a draft. The vote totals include
historical votes beyond the two sample ballots.
Stopping the launcher discards votes and other changes. A second instance
gets its own database, so you can compare two runs without resetting the first.
In another terminal, activate the desired environment and run
`python scripts/run_local.py serve --port 8021`. Open
[the second instance](http://127.0.0.1:8021/polls/).

## Choose the database

| How you start it | Database selection |
| --- | --- |
| `python scripts/run_local.py serve` or `test` | Temporary Postgres by default |
| `python scripts/run_local.py --sqlite serve` or `--sqlite test` | Temporary SQLite for that invocation |
| Direct `python manage.py` commands | SQLite by default, configurable through the Django settings below |
| Docker micro setup | Temporary Postgres in the application container |
| All-in-one Docker image | SQLite |

The launcher uses a command-line switch for database selection. It ignores
inherited `SQL_*` settings and supplies connection values to its own children.
This keeps a local run from connecting to an existing database by accident.

To check which backend Django opened, run the following commands. Expect
`postgresql` from the first and `sqlite` from the second. Each runs in its
own fresh database.

```bash
python scripts/run_local.py manage shell -c "from django.db import connection; print(connection.vendor)"
python scripts/run_local.py --sqlite manage shell -c "from django.db import connection; print(connection.vendor)"
```

For direct `manage.py` use, [Django settings](../vuln_django/settings.py)
read `SQL_ENGINE` for the backend and `SQL_DATABASE`, `SQL_HOST`, `SQL_PORT`,
`SQL_USER` and `SQL_PASSWORD` for connection details. Setting
`SQL_ENGINE=django.db.backends.postgresql` alone does not start Postgres.
Use the launcher for the self-contained lab and keep all data synthetic.

## Choose a command

Put global options such as `--sqlite` and `--data-root DIR` before the command.
Omitting the command starts the development server on port 8020.

| Goal | Command |
| --- | --- |
| Use temporary SQLite | `python scripts/run_local.py --sqlite serve` |
| Run two Gunicorn workers on macOS or Linux | `python scripts/run_local.py serve --gunicorn` |
| Check migrations in a fresh seeded database | `python scripts/run_local.py manage showmigrations polls` |
| Run the full Django suite on Postgres | `python scripts/run_local.py test` |
| Run the full Django suite on SQLite | `python scripts/run_local.py --sqlite test` |
| Check only the original routes | `python scripts/run_local.py test polls.tests.RouteSmokeTests` |

Use `serve` for web servers. Both `manage runserver` and `manage testserver`
are rejected. Every `manage` invocation creates a separate seeded database,
so it cannot change a running instance. The development server serves local
stylesheets with debug off. Restart it to pick up code changes. Gunicorn
expects a separate static file server.

For persistent SQLite data, use Django directly with no database environment
overrides. These commands keep `db.sqlite3` in the checkout. The launcher
does not use or reset that file.

```bash
python manage.py migrate
python manage.py load_demo --force
python manage.py runserver 127.0.0.1:8020 --insecure
```

Use these commands only on a local lab database with synthetic data.
With debug off, the loader requires `--force`. Repeating a load leaves
the existing demo rows in place. The loader records which members and
workspaces it created. If a name conflicts with unrelated data, loading
stops and rolls back. It does not restore memberships you removed.
For a clean reset, use the temporary
launcher. The test command leaves seeding to the individual tests.

## Run through nginx

Use Docker Compose when you also want to exercise the proxy. Start with port
8020 free. From the checkout root, run `./scripts/build-and-run.sh` to build,
start and wait for the app. For a foreground run with logs, use the following
command instead.

```bash
docker compose -f docker-micro.yml up --build
```

Open [the polls](http://127.0.0.1:8020/polls/) after startup. The two services
are nginx and Django. Gunicorn and the temporary database run alongside the
launcher in the Django container. The proxy reaches Gunicorn on their shared
loopback interface. Only nginx publishes a host port.

The micro setup passes `serve --gunicorn --create-superuser` and supplies the
[synthetic administrator](../README.md#usage) before loading the demo.
Both Docker setups reuse their configured administrator. The launcher
creates the default administrator on a fresh local run. To stop and remove the containers, use the following command.

```bash
docker compose -f docker-micro.yml down
```

## Run end-to-end tests in CI

Use an ordinary user on a Linux or macOS runner with Python 3.13. Install
`requirements.txt` or [the comparison environment](../README.md#compare-django-versions)
in a clean environment. Run `python scripts/run_local.py test` for a temporary
Postgres database. The launcher tests start actual HTTP servers, cast a vote
and check reset, isolation and shutdown. They exercise both backends even
when the outer Django suite uses SQLite.

The [GitHub workflow](../.github/workflows/tests.yml) runs both database
commands on Ubuntu for both Django versions. macOS Intel runners are no
longer in that workflow. A separate Linux job
runs `bash tests/test-micro.sh` on an unused port 8020. It builds the micro
setup, checks the seeded page, static files, synthetic admin login, member session and API access through
nginx, then checks database cleanup and removes the containers. You can run
the same check locally with Docker Compose.

For a browser or HTTP test suite, keep the launcher and test client in the
same job and network namespace. This Bash example waits up to 60 seconds for
the seeded page and stops the launcher even if a check fails. Use an unused
port for each concurrent job on a shared runner.

```bash
set -eu
port=8020
url="http://127.0.0.1:$port/polls/"
python scripts/run_local.py serve --port "$port" &
lab_pid=$!
cleanup_lab() {
    kill -TERM "$lab_pid" 2>/dev/null || true
    wait "$lab_pid" || true
}
trap cleanup_lab EXIT
deadline=$((SECONDS + 60))
until page=$(curl --noproxy '*' -fs --max-time 2 "$url"); do
    kill -0 "$lab_pid" || exit 1
    [ "$SECONDS" -lt "$deadline" ] || exit 1
    sleep 1
done
grep -Fq 'Which season do you prefer?' <<< "$page"
# Run your end-to-end suite here against "$url".
```

## Storage and cleanup

The default parent is the system temporary directory. Print it with
`python -c "import tempfile; print(tempfile.gettempdir())"`.
To choose a different parent, create it first, then run
`python scripts/run_local.py --data-root DIR serve`, replacing `DIR`
with that directory. On macOS and Linux, use a path containing only ASCII
letters, digits, slashes, periods, underscores and hyphens for Postgres.
Run as an ordinary user. As root the bundled database package can change
parent directory permissions, so the launcher refuses to start Postgres.

Ctrl-C and SIGTERM stop the app and remove the run's private files.
A power loss or SIGKILL can leave a `polls-lab-*` folder under the chosen
parent. On macOS or Linux there may also be a `polls-socket-*` directory
under `/tmp`. Check that the app and Postgres have stopped and identify
the specific run before removing leftovers. Preserve other runs and the
parent directory.
