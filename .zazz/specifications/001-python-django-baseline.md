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
| `sca/requirements.txt` | New | preserve the original manifest byte for byte for software composition analysis (SCA) |
| `requirements-common.txt` | New | everything except Django |
| `requirements.txt` | Modified | `-r requirements-common.txt` and `Django==5.2.5` |
| `requirements-fixed.txt` | New | `-r requirements-common.txt` and `Django==5.2.20` |
| `vuln_django/settings.py` | Modified | remove `django_seed` and `USE_L10N`; set `DEFAULT_AUTO_FIELD = "django.db.models.AutoField"` so that `polls` needs no migration |
| `polls/tests.py` | Modified | `assertQuerysetEqual` was removed in Django 5.1: use `assertQuerySetEqual`, with `transform=repr` where strings are compared |
| `polls/management/commands/seed_polls.py` and package initializers | New | create five fixed polls until specification 003 |
| `setup.py` | Modified | `long_description=README.md` is an attribute error; use `README`. Update the classifiers |
| `.gitignore`, `.dockerignore` | Modified | exclude the comparison environment from Git and local tooling and inventory files from the Docker build context |
| `start-server.sh` | Modified | connect the all-in-one proxy and app over container loopback |
| `Dockerfile`, `BASE.gitlab-ci.yml` | Modified | use Python 3.13 and drop obsolete build and test dependencies |
| `docker-compose.yml`, `docker-micro.yml` | Modified | publish host ports only on 127.0.0.1 |
| `scripts/build-and-run.sh`, `.travis.yml`, `REMOTE.gitlab-ci.yml` | Modified | replace the retired seed command wherever it runs |
| `.github/workflows/tests.yml` | New | run AC1 in both lanes |
| `static/admin/` | Regenerated | `collectstatic` output of the new admin, in a commit of its own |
| [004](004-answer-key.md), [answer material](../standards/answer-material.md) | Modified | track the preserved pins, source lines and smoke test exclusion until the key exists |
| `README.md`, `CLAUDE.md`, `AGENTS.md` | Modified | setup with a virtual environment, two lanes, no MySQL or Postgres installation |

Common requirements: `gunicorn`, `psycopg[binary]` 3.x, `django-request-logging==0.7.5`, `Faker`, `coverage`, `flake8`. Remove `mysqlclient`, `psycopg2`, `pytz`, `martor`, `chardet`, `entrypoints`, `django-seed` and packages that only came with them. `django-seed` had its last release in 2021 and gives random data; specification 003 replaces it. Until then the pull request adds the small command `python manage.py seed_polls`, which creates five fixed polls.

Out of scope: new features, Postgres, any change to the behaviour of the existing views.

## Decisions

- **5.2.5 is the default, 5.2.20 the comparison.** Reason and consequences are in [006](006-cve-2025-57833.md#version-decision).
- **5.2 and not 6.1:** 5.2 is the long-term series, supported until April 2028, and has both an affected and a fixed release for the CVE.
- **Keep the old pins for SCA only.** The original manifest lets the owner compare vendor detections without blocking installation on Python 3.13. Neither runtime lane, Docker nor CI installs it. Change runtime dependencies only as required for this baseline.

## Acceptance criteria

- **AC1** In a fresh Python 3.13 environment each of the two requirement files installs without a compiler, and `python manage.py check` and `python manage.py test` pass. Verified by two CI jobs.
- **AC2** `python manage.py makemigrations --check` reports no change.
- **AC3** The existing pages behave as before: the existing tests pass, and a new smoke test requests every existing route once and compares status codes with those on the old version.
- **AC4** `docker-compose up --build` starts the all-in-one image and `/polls/` answers 200.

## Test strategy

Before changing dependencies, run `python manage.py test polls` on Django 3.2.25. Record the status codes in the smoke test for the root redirect, admin index and all seven named polls routes. Use a published question, a valid vote and ordinary request data. Run the same cases on both new versions. `django-request-logging` has no release for Django 5.2; its middleware looked compatible when its source was read, so the smoke test must run with it.

Check the inventory with `git show bfbfbaf:requirements.txt | cmp - sca/requirements.txt`. Inspect the two runtime manifests, common requirements, Dockerfile and CI jobs to verify that none installs the inventory.

## Order of work

Keep the baseline in one draft pull request so reviewers can compare the same routes across versions. Use four commits in order.

1. Record the smoke test on the original dependencies.
2. Copy the original manifest into the SCA inventory. Update versions, settings, packaging, tests, seed command and setup instructions.
3. Update the container, scripts and CI.
4. Regenerate the admin static files in a separate commit.

The lead coordinates work in one checkout and keeps the plan and run log current. A contributor may own the tests and Python changes while another handles containers and CI. Serialize shared edits and obtain one independent review under [AGENTS.md](../../AGENTS.md).

## Definition of done

- [ ] Both lanes are green in CI (`.github/workflows/tests.yml`, new; Actions may first have to be enabled for a fork).
- [ ] `CLAUDE.md` names the new versions and includes a pointer to `AGENTS.md`.

## Implementation and review change log

### 2026-12-15 15:19 EST — Confirm the compatibility baseline

**Source.** Owner clarification on issue #1 work and comparison with the existing build scripts.

**Changed sections.** [Scope](#scope), [decisions](#decisions), [test strategy](#test-strategy) and [order of work](#order-of-work).

**Rationale.** The old installation supplies the reference behavior. Removing `django-seed` also affects settings and callers outside the Dockerfile.

**Summary.** Keep the two approved Django pins, limit dependency changes to the baseline, list the affected callers and apply the lab’s localhost rule to published ports.

**Verification impact.** Record AC3 before changing dependencies, repeat it in both lanes and verify AC4 via 127.0.0.1.

### 2026-12-15 15:19 EST — Preserve the SCA inventory

**Source.** Owner request to compare SCA vendors.

**Changed sections.** [Scope](#scope), [decisions](#decisions), [test strategy](#test-strategy) and [order of work](#order-of-work).

**Rationale.** Removing the only copy of the old manifest would lose the dependency sample.

**Summary.** Keep the original requirements in `sca/requirements.txt` for inspection only.

**Verification impact.** Compare the inventory with the original file and check that installation paths stay separate.

### 2026-12-15 15:24 EST — Record build and inventory details

**Source and scope.** During implementation, the comparison environment, local build context,
internal proxy connection and interim inventory needed entries in [scope](#scope).

**Verification impact.** Check Compose port mappings, the all-in-one response and the paths
in the inventory alongside the existing acceptance checks.
