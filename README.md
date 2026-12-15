# Vulnerable Polls Plus

This local training lab starts with [kaakaww/vuln_django_play](https://github.com/kaakaww/vuln_django_play).
Credit goes to the original project's contributors for the deliberately vulnerable
polls app, based on the [Django polls tutorial](https://docs.djangoproject.com/en/3.0/intro/tutorial01/).

We're extending that starting point to compare how well security tools detect
vulnerabilities in application code and widely publicized CVEs in libraries and
frameworks. The lab includes the original polls, a resettable PostgreSQL database,
two Django versions and a separate dependency inventory. More application examples,
comparison cases and a machine-readable answer key are planned. The planned Django
CVE-2025-57833 demonstration will compare the same feature on both versions.

**Run only on 127.0.0.1 with synthetic data.** Never publish this app.

[User guide](docs/user-guide.md) · [Reset the lab](docs/user-guide.md#reset-the-lab) · [Run end-to-end tests in CI](docs/user-guide.md#run-end-to-end-tests-in-ci)

## Local setup

**PostgreSQL 16 is the default for the launcher**, including `serve` and `test`.
No environment variable is needed. Use Python 3.13 and an ordinary user account.
The `pixeltable-pgserver` package supplies the database and stores temporary
files on disk. No Docker, Node or system database installation is required.

From the repository root, create the Django 5.2.5 environment and start the app.

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/run_local.py serve
```

Open [the polls](http://127.0.0.1:8020/polls/). Each start creates a private
database, applies migrations and loads five polls. Stop with Ctrl-C. The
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

## Using docker-compose

### All-in-One vuln_django

The default Docker Compose configuration builds an all-in-one container, including vuln_django, an Nginx front-end, and SQLite.

Build and run in foreground:
```shell script
docker-compose up --build
```

Run as a daemon:
```shell script
docker-compose up -d
```

Build:
```shell script
docker-compose build
```

### Microservice vuln_django

The `docker-micro.yml` Docker Compose configuration builds a microservice version of vuln_django, with separate containers running an Nginx front-end, and PostgreSQL database.

Build, run, and run data migrations:
```shell script
docker-compose -f docker-micro.yml build
docker-compose -f docker-micro.yml up --detach
./scripts/migrations.sh
```

To bring the microservice stack up with migrations, a Django admin user, and seed data, run:
```shell script
./scripts/build-and-run.sh
```

To do that plus run HawkScan against it, run:
```shell script
./scripts/build-and-scan.sh
```

## Using Dockerfile

### Build the docker image
```docker build -t vuln_django .```

### Run the docker container
```docker run -it -p 127.0.0.1:8020:8020 vuln_django:latest```

# Usage

- Browse to the polls with http://127.0.0.1:8020/polls/
- Docker administrator login http://127.0.0.1:8020/admin/
    * admin:adminpassword
