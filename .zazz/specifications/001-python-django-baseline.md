# 001 Python and Django baseline

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | none |
| Branch | `baseline-django-52`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/001-python-django-baseline-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

The app runs and its tests pass on Python 3.13 with Django 5.2, in two lanes: an affected release for the lab and a fixed release for comparison.

## Why first

- Django 3.2 supports Python up to 3.10, and Python 3.10 reached its end of life in October 2026 ([Python versions](https://devguide.python.org/versions/)). Django 3.2 is not supported either ([Django versions](https://www.djangoproject.com/download/)).
- Current psycopg 3, Django REST framework and the embedded Postgres package need newer versions: psycopg 3 works from Django 4.2 on, and Django REST framework 3.18 requires Django 5.2.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `requirements-common.txt` | New | everything except Django |
| `requirements.txt` | Modified | `-r requirements-common.txt` and `Django==5.2.5` |
| `requirements-fixed.txt` | New | `-r requirements-common.txt` and `Django==5.2.20` |
| `vuln_django/settings.py` | Modified | remove `USE_L10N`; set `DEFAULT_AUTO_FIELD = "django.db.models.AutoField"` so that `polls` needs no migration |
| `polls/tests.py` | Modified | `assertQuerysetEqual` was removed in Django 5.1: use `assertQuerySetEqual`, with `transform=repr` where strings are compared |
| `setup.py` | Modified | `long_description=README.md` is an attribute error; use `README`. Update the classifiers |
| `Dockerfile`, `.gitlab-ci.yml` family | Modified | Python 3.13 image; drop the MySQL client packages |
| `static/admin/` | Regenerated | `collectstatic` output of the new admin, in a commit of its own |
| `README.md` | Modified | setup with a virtual environment, two lanes, no MySQL or Postgres installation |

Common requirements: `gunicorn`, `psycopg[binary]` 3.x, `django-request-logging==0.7.5`, `Faker`, `coverage`, `flake8`. Remove `mysqlclient`, `psycopg2`, `pytz`, `martor`, `chardet`, `entrypoints`, `django-seed` and packages that only came with them. `django-seed` had its last release in 2021 and gives random data; specification 003 replaces it. Until then the pull request adds the small command `python manage.py seed_polls`, which creates five fixed polls.

Out of scope: new features, Postgres, any change to the behaviour of the existing views.

## Decisions

- **5.2.5 is the default, 5.2.20 the comparison.** Reason and consequences are in [006](006-cve-2025-57833.md#version-decision).
- **5.2 and not 6.1:** 5.2 is the long-term series, supported until April 2028, and has both an affected and a fixed release for the CVE.
- **Old pins are removed, not kept as examples.** They blocked an installation on a current Python. If the owner wants outdated packages as audit targets, they belong in a separate requirements file that nothing installs.

## Acceptance criteria

- **AC1** In a fresh Python 3.13 environment each of the two requirement files installs without a compiler, and `python manage.py check` and `python manage.py test` pass. Verified by two CI jobs.
- **AC2** `python manage.py makemigrations --check` reports no change.
- **AC3** The existing pages behave as before: the existing tests pass, and a new smoke test requests every existing route once and compares status codes with those on the old version.
- **AC4** `docker-compose up --build` starts the all-in-one image and `/polls/` answers 200.

## Test strategy

Record the status code of every route on the old version first, then change versions. `django-request-logging` has no release for Django 5.2; its middleware looked compatible when its source was read, so the smoke test must run with it.

## Order of work

One pull request, four commits: smoke test, versions and tests, container and CI, regenerated static files.

## Definition of done

- [ ] Both lanes are green in CI (`.github/workflows/tests.yml`, new; Actions may first have to be enabled for a fork).
- [ ] `CLAUDE.md` names the new versions and includes a pointer to `AGENTS.md`.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
