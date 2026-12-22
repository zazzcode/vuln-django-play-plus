# Vulnerable Polls Plus

This local training lab starts with [kaakaww/vuln_django_play](https://github.com/kaakaww/vuln_django_play).
Credit goes to the original project's contributors for the deliberately vulnerable
polls app, based on the [Django polls tutorial](https://docs.djangoproject.com/en/3.0/intro/tutorial01/).

We're extending that starting point to compare how well security tools detect
vulnerabilities in application code and widely publicized CVEs in libraries and
frameworks. The lab includes the original polls flaws, a resettable PostgreSQL
database, Django 5.2.5 and 5.2.20, and a separate dependency inventory. The
machine-readable list is `tests/catalog.json`. The readable map starts at the
[vulnerabilities index](docs/vulnerabilities.md).
Give scanners only the export described in the [scanning guide](docs/scanning.md).

## Weaknesses

Each extension example has a main location and a safe twin, and most have a
variant in another style. The original polls flaws do not have twins.

| IDs | CWE | What is in this tree |
| --- | --- | --- |
| ORIG-001..025 | several | Original polls app: SQL injection, cross-site scripting, CSRF, missing access checks, hardcoded secrets, and the preserved SCA inventory |
| CVE-001 | CWE-89 | [CVE-2025-57833](https://nvd.nist.gov/vuln/detail/CVE-2025-57833), SQL injection in a `FilteredRelation` column alias. Present on Django 5.2.5. Django 5.2.20 rejects the same request |
| CVE-001-SCA | CWE-1395 | Dependency row for that CVE: report it on `requirements.txt` (Django 5.2.5), not on `requirements-fixed.txt` (Django 5.2.20) |
| SQL-001..009 | CWE-89 | Request data built into SQL: search, `raw()`, `extra()`, `RawSQL`, sort, identifiers, a saved query, JSON operators, and statements that write |
| ORM-001..003 | CWE-943 | Request data used as ORM lookup keys, field lists, ordering, and a code lookup |
| ACC-001..009 | CWE-639, CWE-862, CWE-863 | Missing or misplaced object and role checks. `ACC-009-COOKIE` is the extra CWE-565 row for an unsigned cookie |
| MASS-001..004 | CWE-915 | Request data copied into a profile, a membership, a survey, or object attributes |
| AUTH-001..012 | several | Passcodes, registration, recovery, sessions, PIN attempts, and access tokens |
| LOG-001..002 | CWE-532, CWE-117 | A sign-in log that includes a password and an API token, and a line break in a log line |
| HTML-001..007 | CWE-79 | Stored, reflected, and browser-side markup |
| TPL-001..003 | CWE-1336, CWE-134 | Invitation, notice, and certificate text used as a template |
| OUT-001 | CWE-1236 | Spreadsheet export of comment text |
| CMD-001, CMD-002, CODE-001 | CWE-78, CWE-88, CWE-95 | An archive command, a search option, and a score formula |

File paths, uploads, outgoing requests, redirects, imports, settings, and the
branch examples are specified and not in the catalogue yet. See the
[planned examples](docs/vulnerabilities/not-yet.md).

CVE-2025-57833 is the Django SQL-injection comparison. Affected releases include
5.2 before 5.2.6. This lab pins 5.2.5, the last affected 5.2 release, and
compares it with 5.2.20. The group report is on `/reports/groups/` and on the
API. A preset-alias twin of that report is safe on both versions. Django 5.2.5
also carries later advisories, including CVE-2025-64459. Those are not separate
catalogue rows. The lab stays on 127.0.0.1.

**Run only on 127.0.0.1 with synthetic data.** Never publish this app.

[Vulnerabilities index](docs/vulnerabilities.md) · [Defective dependency pins](docs/defective-pins.md) · [User guide](docs/user-guide.md) · [Scanning](docs/scanning.md) · [Reset the lab](docs/user-guide.md#reset-the-lab) · [Run end-to-end tests in CI](docs/user-guide.md#run-end-to-end-tests-in-ci)

## Local setup

**PostgreSQL 16 is the default for the launcher**, including `serve` and `test`.
No environment variable is needed. Use Python 3.13 and an ordinary user account.
The `pixeltable-pgserver` package supplies the database and stores temporary
files on disk. The launcher needs no nginx, Docker, Node or system database
installation.

From the repository root, create the Django 5.2.5 environment and start the app.

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/run_local.py serve
```

Open [the polls](http://127.0.0.1:8020/polls/). Each start creates a private
database, applies migrations and loads the [demo data](#usage). Stop with Ctrl-C. The
launcher stops the app and database and deletes the temporary data. The next
start resets all votes. The development server serves local static files with
debug off. Restart it to pick up code changes.

To run the suite on Postgres, use `python scripts/run_local.py test`.
Add `--sqlite` before the command to opt into SQLite. Direct `manage.py`
commands default to SQLite and read the existing `SQL_*` environment settings.
The [database selection guide](docs/user-guide.md#choose-the-database) shows
how to verify the active backend.

### Compare Django versions

For Django 5.2.20 use a separate environment with the same common packages.

```bash
deactivate
python3.13 -m venv .venv-fixed
. .venv-fixed/bin/activate
python -m pip install -r requirements-fixed.txt
python scripts/run_local.py test
python scripts/run_local.py --sqlite test
```

### Software composition analysis

Give SCA tools [the original dependency inventory](sca/requirements.txt) to compare
their reports on the same historical versions. This file is for scanning only.
Keep its findings separate from those for the two installed environments.

## Run with Docker Compose

Both configurations publish the app only on [127.0.0.1:8020](http://127.0.0.1:8020/polls/).
Stop any other instance on that port first.

### PostgreSQL and nginx

Use this option to test the same temporary Postgres database behind nginx.
The app container runs migrations, loads the demo and creates the synthetic
administrator at startup. There is no separate database container.

```bash
./scripts/build-and-run.sh
```

To stop the two containers and discard the run, use
`docker compose -f docker-micro.yml down`. See the
[user guide](docs/user-guide.md#run-through-nginx) for manual startup and the
end-to-end check.

### All-in-one SQLite image

The original all-in-one image includes Django, SQLite and nginx.

```bash
docker compose up --build
```

Press Ctrl-C and run `docker compose down` when finished.

## Using Dockerfile

### Build the docker image
```docker build -t vuln_django .```

### Run the docker container
```docker run -it -p 127.0.0.1:8020:8020 vuln_django:latest```

## Usage

Open [Workspaces](http://127.0.0.1:8020/workspaces/) and sign in as
`ben` with `benpassword` to compare voter and owner access.
See [the walkthrough](docs/user-guide.md#explore-workspaces) for survey
results, comments and the API. You can also open [the original polls](http://127.0.0.1:8020/polls/)
or [Django admin](http://127.0.0.1:8020/admin/).
The launcher and both Docker setups include five polls, two workspaces,
six surveys, eighteen options, two sample ballots and four comments.

| Synthetic user | Password | North | South |
| --- | --- | --- | --- |
| `ada` | `adapassword` | Owner | — |
| `ben` | `benpassword` | Voter | Owner |
| `cleo` | `cleopassword` | Editor | — |
| `dan` | `danpassword` | — | Voter |
| `admin` | `adminpassword` | — | — |

Only the administrator can use Django admin. The launcher runs migrations
and `load_demo --force` on a fresh private database for each `serve` or
`manage` command. For a persistent lab database, see the
[user guide](docs/user-guide.md#choose-a-command).
