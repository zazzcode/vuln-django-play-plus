# 003 Shared data model and seed data

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [002](002-postgres-without-docker.md) |
| Branch | `shared-data-model`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/003-shared-data-model-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Polls get workspaces: members with roles own surveys, vote and comment. This gives every later example real owners, roles and relations. It contains no intended flaw.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `accounts/`, `workspaces/`, `discussion/` | New | apps with models, admin, migration, safe list and detail pages |
| `api/` | New | Django REST framework: router, session authentication, `IsAuthenticated` as default |
| `workspaces/management/commands/load_demo.py` | New | seed data, replaces `seed_polls` |
| `vuln_django/settings.py`, `vuln_django/urls.py` | Modified | apps, `LOGIN_URL`, prefixes `/accounts/`, `/workspaces/`, `/discussion/`, `/manage/`, `/api/` |
| `requirements-common.txt` | Modified | `djangorestframework` 3.18 |
| `scripts/run_local.py` | Modified | calls `load_demo` |
| `tests/test_data_model.py`, `tests/test_demo_data.py` | New | proofs |

Out of scope: `polls/` stays untouched. Its last route takes any single path part, so nothing new may be placed under `/polls/`.

## Decisions

- **`Survey` is a new model instead of new columns on `Question`.** The existing pages list every `Question`, so private surveys there would add flaws that nobody planned.
- **Django's `User` stays.** Extra data is in `Profile`.
- **Seed data is fixed,** so that tests and documentation can name rows.

## Data model

| Model | Fields |
| --- | --- |
| `accounts.Profile` | `user` (one to one), `display_name`, `bio` (text), `website` (`CharField`, not `URLField`), `theme`, `phone`, `is_moderator`, `credits` |
| `workspaces.Workspace` | `name`, `slug` (unique), `description` |
| `workspaces.Membership` | `workspace`, `user`, `role` (`owner`, `editor`, `voter`), `note`; unique per workspace and user |
| `workspaces.Survey` | `workspace`, `author`, `title`, `details`, `is_draft`, `opens_at`, `closed_at` (null), `archived_at` (null), `settings` (`JSONField`), `passcode` |
| `workspaces.Option` | `survey` (no `related_name`), `text`, `votes`, `position` |
| `workspaces.Ballot` | `survey`, `option`, `voter`, `note`, `cast_at`; unique per survey and voter |
| `discussion.Comment` | `survey`, `author`, `body`, `is_hidden`, `created_at` |

## Seed data

- Users `admin` (superuser), `ada`, `ben`, `cleo`, `dan`. Passwords are synthetic, follow one pattern and are listed in the README.
- Workspace `north`: `ada` owner, `cleo` editor, `ben` voter. Workspace `south`: `ben` owner, `dan` voter.
- Six surveys, at least one draft per workspace, three options each with different votes. Ballots of `ada` and `ben`. Four comments, one hidden, one with the body `=1+1`.
- The five fixed polls of `seed_polls`.

`load_demo` may run twice without duplicates. It refuses to run when `DEBUG` is off unless `--force` is given.

## Pages

Safe and tested: sign-in and sign-out with Django's views, workspace list and detail for members, survey detail and result, comment list. They share `public/base.html` and get entries in the navigation.

## Acceptance criteria

- **AC1** `migrate` and `load_demo` work on Postgres and SQLite, and a second `load_demo` changes nothing. Verified by `tests/test_demo_data.py`.
- **AC2** A non-member gets 404 for workspace, survey and comments; an anonymous user is sent to sign-in. Verified for every new page by a table-driven test.
- **AC3** The API root needs a signed-in user.
- **AC4** Model text and code have neutral names, per the [rules for examples](../standards/lab-examples.md).

## Test strategy

One table with page, user and expected status covers access. One test counts seeded rows. No tests for Django itself.

## Order of work

1. Apps, models, migrations, `load_demo`.
2. Pages and API root.

## Definition of done

- [ ] Both lanes and both databases are green.
- [ ] README lists users and commands.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
