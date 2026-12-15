# Vulnerable Polls


Polls is a simple Django app to conduct Web-based polls. For each
question, visitors can choose between a fixed number of answers.

Based on the [Django Polls tutorial](https://docs.djangoproject.com/en/3.0/intro/tutorial01/), contains a few XSS/SQLi issues and
turns off the built in protections to prevent that.

# Build and run

## Local setup

Keep this training app on 127.0.0.1 and use synthetic data only. Python 3.13
and SQLite are enough for local development. No database server or compiler is
required. From the repository root, create the default Django 5.2.5 environment.

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_polls
python manage.py test
python manage.py runserver 127.0.0.1:8020 --insecure
```

The `--insecure` flag lets Django serve the polls stylesheet and admin assets
with `DEBUG` off. Use it only for local development on 127.0.0.1.

Open [the polls](http://127.0.0.1:8020/polls/). Stop the server with Ctrl-C.
Running `seed_polls` again keeps the same five sample polls.
For local admin access, run `python manage.py createsuperuser` with synthetic details.

To compare Django 5.2.20, use a separate environment with the same common packages.

```bash
deactivate
python3.13 -m venv .venv-fixed
. .venv-fixed/bin/activate
python -m pip install -r requirements-fixed.txt
python manage.py test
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
