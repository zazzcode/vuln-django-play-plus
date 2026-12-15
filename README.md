# Vulnerable Polls


Polls is a simple Django app to conduct Web-based polls. For each
question, visitors can choose between a fixed number of answers.

Based on the [Django Polls tutorial](https://docs.djangoproject.com/en/3.0/intro/tutorial01/), contains a few XSS/SQLi issues and
turns off the built in protections to prevent that.

# Build and run

## Local setup

Use Python 3.13 and an ordinary user account. Keep the lab on 127.0.0.1 and
use synthetic data only. The Python packages include PostgreSQL 16. You can
run the lab without Docker, Node or a system database installation.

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

### Run another instance or a single command

```bash
python scripts/run_local.py serve --port 8021
python scripts/run_local.py --sqlite serve
python scripts/run_local.py serve --gunicorn
python scripts/run_local.py manage showmigrations polls
python scripts/run_local.py test
python scripts/run_local.py --sqlite test
python scripts/run_local.py test polls.tests.RouteSmokeTests
```

Run one command at a time or choose different ports for simultaneous servers.
The default command is `serve` on port 8020. On macOS and Linux, `--gunicorn`
runs the app with Gunicorn. Use the development server for static assets.
Each `manage` command gets its own migrated, seeded database. The `test`
command forwards its arguments to Django's test runner. The integration tests
exercise both backends even when the outer suite runs on SQLite.

Place global options before the command. `--sqlite` uses a temporary SQLite
file. To keep a SQLite database between runs, use `python manage.py migrate`,
`python manage.py seed_polls` and `python manage.py runserver 127.0.0.1:8020 --insecure`
directly with no database environment overrides. This keeps `db.sqlite3` in
the checkout. Use `--insecure` only for localhost development.

### Storage and cleanup

Use `--data-root DIR` to put each run in its own directory under an existing
parent. For Postgres, choose a simple path with letters, digits, slashes,
periods, underscores or hyphens. Run Postgres without sudo. The launcher
refuses root because the bundled package can change parent directory permissions.

After a power loss or `SIGKILL`, look for `polls-lab-*` under that parent
or the system temporary directory. Find the default parent with
`python -c "import tempfile; print(tempfile.gettempdir())"`. A long path
may also leave a `polls-socket-*` directory under `/tmp` on macOS or Linux. Check that the app
and its Postgres process have stopped before removing any leftover directory.
Keep files from other runs intact.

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
