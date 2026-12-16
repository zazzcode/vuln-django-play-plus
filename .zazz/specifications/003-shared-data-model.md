# 003 Shared data model and seed data

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [002](002-postgres-without-docker.md) |
| Branch | `shared-data-model-1`, then `shared-data-model-2` under the [stack rules](../standards/pr-process.md#dependent-drafts) |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/003-shared-data-model-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Members sign in and browse their workspaces, surveys, results and comments. Fixed demo data includes votes and comments. This foundation adds no intended flaws.

## Scope

| Step | Paths | Work |
| --- | --- | --- |
| 1 | `accounts/`, `workspaces/`, `discussion/`, `vuln_django/settings.py` | Register apps, models, admin, migrations and `workspaces/management/commands/load_demo.py` |
| 1 | `scripts/run_local.py`, `tests/test_run_local.py`, `tests/test_data_model.py`, `tests/test_demo_data.py` | Integrate and prove demo loading |
| 2 | The three apps, `templates/`, `vuln_django/urls.py`, `vuln_django/settings.py`, `api/`, `requirements-common.txt`, `tests/` | Pages, authentication, API root and access tests |
| Both | `Dockerfile`, `.github/workflows/tests.yml`, `tests/test-micro.sh`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `docs/user-guide.md` | Copy installed apps into both images, cover changed files in CI and keep startup instructions current |

Keep `polls/`, its routes and the home redirect unchanged. No new voting, commenting, editing or resource API endpoints. Reserve `/manage/` without registering routes.

## Decisions

- Keep Django’s `User` for existing logins and store extra fields in `Profile`.
- Use a separate `Survey` because the original pages list every `Question`.
- Use fixed records so tests and documentation can identify the same data on either backend.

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

Enforce both uniqueness rules in the database. A ballot’s option must belong to its survey even after bulk writes or moving options through a related manager. Use timezone-aware dates and a callable default for survey settings.

## Seed data

Run `python manage.py load_demo` in one transaction. With `DEBUG` off, fail before writes unless given `--force`. This flag only permits the demo load. Preserve existing passwords, privileges and unrelated records. Reject conflicting identities, including an ordinary account occupying the administrator name. Repeating a successful load must leave all rows unchanged. Record the members and workspaces created by the loader in a private identity table. A matching slug, email or profile alone cannot establish that a row belongs to the demo.

- Create five users with profiles. The default superuser is `admin` with password `adminpassword`. Ordinary users are `ada`, `ben`, `cleo` and `dan`. Each synthetic password is the username followed by `password`. List them in the README.
- In `north`, Ada owns the workspace, Cleo edits and Ben votes. In `south`, Ben owns the workspace and Dan votes.
- Create three surveys per workspace, including a draft in each. Give each survey three ordered options with distinct historical vote totals. Include a ballot each for Ada and Ben on published surveys in their workspaces. These sample ballots represent only part of the totals.
- Create four comments, one hidden and one with body `=1+1`. Use fixed timestamps. Call the existing `seed_polls` command for five polls and ten choices.

The launcher migrates and runs `load_demo --force` for `serve` and `manage` on its private database. Leave `test` unseeded. In both Docker setups create the configured superuser before loading the demo. Reuse that account as the demo administrator, including when its username differs from `admin`. Never create a second privileged account. Keep the existing micro startup option and synthetic login working.

## Pages and API

Use Django’s login view at `/accounts/login/` and POST logout at `/accounts/logout/`. Set `LOGIN_URL`, send successful logins to the workspace list by default and return signed-out users to login even when logout receives a different `next` value. Use CSRF tokens and autoescape. Extend `public/base.html` through a shared template under `templates/` with workspace and account navigation. Add a workspace link on a home page only if one exists outside `polls/`.

| Route | Access |
| --- | --- |
| `/workspaces/` | List only the signed-in user’s memberships |
| `/workspaces/<slug>/` | Members see published surveys. Owners and editors also see drafts |
| `/workspaces/<slug>/surveys/<pk>/` and its `results/` child | Require the same visibility and a matching workspace |
| `/discussion/<survey_id>/comments/` | Apply the same survey visibility and omit hidden comments |
| `/api/` | Django REST framework 3.18.3 router root with session authentication and default `IsAuthenticated` |

Protected HTML pages redirect anonymous users to login with `next`. Return 404 for inaccessible objects. Keep private profile details, passcodes and membership notes out of these pages. Exclude only these four new route groups from the request-body logger. Preserve its behavior on the original routes.

## Acceptance criteria

- **AC1** Migrate and load twice on Postgres and SQLite. `tests/test_data_model.py` and `tests/test_demo_data.py` verify relationships, exact fixtures, unchanged rows, the debug guard and conflict rollback. Launcher and container checks verify the same demo and single configured administrator.
- **AC2** Table-driven page tests verify login redirects, member access, non-member and mismatched-object 404s, draft visibility, hidden comments, sign-in and POST sign-out. Verify that rejected sign-ins and denied page requests omit passwords and cookies from logs.
- **AC3** Request `/api/` anonymously and with a signed-in session. Expect 403 and 200 respectively.
- **AC4** Review new code, URLs and model text against the [neutral naming rules](../standards/lab-examples.md#code) in both drafts.

## Test strategy

Run `python manage.py makemigrations --check --dry-run`, `python scripts/run_local.py test` and `python scripts/run_local.py --sqlite test` in both Django environments. Compare full seed snapshots including IDs and password hashes. Check a custom administrator and the default login. Run `bash tests/test-micro.sh` and smoke-test the all-in-one image. Check rendered list contents as well as response codes.

## Order of work

1. Deliver AC1 and AC4. Write failing model and loader tests first. Assign apps, settings, migrations, loader and their tests to one contributor. Integrate the launcher, Docker, CI and docs separately.
2. After step 1 passes checks and independent review with findings resolved, deliver AC2–4. Start with the access tests, then add pages and the API root. Integrate dependencies, images and documentation. Repeat AC1.

Follow [AGENTS.md](../../AGENTS.md) and the [specification workflow](README.md#how-to-implement-one). The lead coordinates one checkout, serializes shared edits and maintains the plan and run log. Obtain one independent review per draft. The owner merges in order.

## Definition of done

- [x] Both Django lanes pass on both databases and both container setups work.
- [x] The README lists demo users, passwords and commands. The guide explains reset and access.
- [x] Each draft links its verification evidence and review resolution.

## Implementation and review change log

### 2026-12-15 16:11 EST — Align the two drafts with the launcher

**Source.** Pre-implementation review of 002 and the owner’s stack workflow.

**Changed sections.** [Scope](#scope), [seed data](#seed-data), [pages and API](#pages-and-api), [acceptance criteria](#acceptance-criteria) and [order of work](#order-of-work).

**Rationale and summary.** The launcher starts with debug off and the images already create an administrator. Specify the load order, identity handling and visibility rules while retaining the original polls pages.

**Verification impact.** Verify repeat loads and configured administrators before checking page and API access in the second draft.

### 2026-12-15 16:28 EST — Cover identity collisions and related writes

**Source.** [Independent review of #7](https://github.com/zazzcode/vuln-django-play-plus/pull/7#issuecomment-7750409430).

**Changed sections.** [Data model](#data-model) and [seed data](#seed-data).

**Rationale and summary.** The loader needs to distinguish its own records from unrelated accounts and workspaces. A related manager can move options without calling model validation.

**Verification impact.** AC1 compares full snapshots after identity conflicts and checks ballot consistency after related and bulk writes on both databases.

### 2026-12-15 16:39 EST — Keep new sign-in data out of request logs

**Source.** The first step 2 access tests showed a password on a rejected login and cookies on a denied request.

**Changed sections.** [Pages and API](#pages-and-api) and [acceptance criteria](#acceptance-criteria).

**Rationale and summary.** The four new route groups carry session data. The original routes retain their documented logging behavior.

**Verification impact.** A regression test uses synthetic markers on both new and original routes.

### 2026-12-15 16:46 EST — Verify return destinations and survey results

**Source.** [Independent review of #8](https://github.com/zazzcode/vuln-django-play-plus/pull/8#issuecomment-7750873321).

**Changed sections.** [Pages and API](#pages-and-api).

**Rationale and summary.** Sign-in honors the permitted destination from the rendered form. Sign-out always returns to login.

**Verification impact.** AC2 covers query and form destinations on logout, the hidden field on login and distinct results for different surveys.
