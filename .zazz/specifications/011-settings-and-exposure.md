# 011 Settings, exposure and race examples

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-settings-exposure`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/011-settings-and-exposure-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Integration pages, embedded results, feeds, status pages and credits. The examples cover cookies, deployment settings, cross-origin rules, keys in source, data that should stay inside, and a race.

11 examples: each has a main location, a variant in another style and a safe twin.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `integrations/` | New or Modified | modules named below; the app is created by whichever of 010 and 011 comes first |
| `vuln_django/settings_hosted.py`, `settings_partner.py`, `settings_regional.py` | New | CONF-002 |
| `api/people.py`, `api/exceptions.py`, `api/serializers.py`, `api/authentication.py` | New / Modified | JSON variants |
| `tests/test_settings_*.py`, `tests/test_exposure.py`, `tests/test_race.py` | New | proofs |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for every location below |

Out of scope:

- Changing the default settings of the lab itself; their present state is recorded in specification [004](004-answer-key.md).
- Changes to `polls/`, to other example groups, or to the rules for examples.

## Decisions

- **Routes and names are part of this contract.** They are unique across all specifications and say nothing about the flaw. Other helper names are free if they stay neutral.
- **The twin uses the same feature as the main example.** A reader or tool must look at the data flow to tell them apart.
- **The settings modules import from `vuln_django.settings`** and are never the default, so they cannot weaken a normal run.
- **Status proofs use a synthetic environment variable.** Tests must not print the real environment.

## Data model

- `CreditClaim(user, created_at)` for RACE-001. Credits are on `Profile`.

## Examples

### CONF-001 Cookie attributes (CWE-1004)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /integrations/keys/remember/ | integrations/cookies.py `remember_key` | `set_cookie("integration_key", value)` without `httponly`, `secure` and `samesite` |
| Variant | POST /integrations/keys/keep/ | integrations/cookies.py `keep_key` | safe defaults in a dict that a later `update()` overwrites |
| Safe twin | POST /integrations/keys/store/ | integrations/cookies.py `store_key` | all three attributes; a theme cookie without `httponly` in the same module must not be reported |

Proof: attributes of the response cookie.

### CONF-002 Settings for other hosts (CWE-489)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | no route | vuln_django/settings_hosted.py `DEBUG` | `DEBUG = True` next to `ALLOWED_HOSTS = ["*"]` |
| Variant | no route | vuln_django/settings_partner.py `DEBUG` | `DEBUG = os.environ.get("DEBUG", "1") != "0"`: on when nothing is set |
| Safe twin | no route | vuln_django/settings_regional.py `DEBUG` | `DEBUG = os.environ.get("DEBUG") == "1"`, fixed hosts, secure cookies |

Proof: import each module in a child process with an empty environment and read the values.

### CONF-003 Cross-origin answers (CWE-942)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /integrations/feed/ | integrations/middleware.py `FeedOriginMiddleware` | repeats any `Origin` with `Access-Control-Allow-Credentials: true` |
| Variant | GET /integrations/feed/partners/ | integrations/origins.py `allow_partner` | decorator with the unanchored pattern `https://.*partner.test` |
| Safe twin | GET /integrations/feed/known/ | integrations/origins.py `allow_known` | exact match in a set and `Vary: Origin` |

Proof: `Origin: https://other.test` (variant: `https://x-partner.test.other.test`) is allowed in main and variant, not in the twin.

### CONF-004 Form without CSRF check (CWE-352)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /integrations/contact/ | integrations/contact.py `change_contact` | `@csrf_exempt` on a form that uses the session |
| Variant | POST /api/contact/ | api/authentication.py `PanelSessionAuthentication` | `enforce_csrf` overridden to do nothing |
| Safe twin | POST /integrations/hooks/receive/ | integrations/hooks.py `receive_hook` | `@csrf_exempt` is right here: no session, the body carries an HMAC that is checked |

Proof: a client with `enforce_csrf_checks=True` and no token changes the address in main and variant; the twin refuses a missing or wrong HMAC.

### CONF-005 Key in the source (CWE-798)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | no route | integrations/signing.py `SIGNING_KEY` | literal synthetic key in the module |
| Variant | no route | integrations/partners.py `partner_key` | `os.environ.get("PARTNER_KEY", "<synthetic literal>")` |
| Safe twin | no route | integrations/keys.py `service_key` | `os.environ["SERVICE_KEY"]`; a placeholder in the example environment file must not be reported |

Proof: source only; the test checks that the twin fails without the variable.

### CONF-006 Page in a frame (CWE-1021)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /integrations/contact/form/ | integrations/contact.py `contact_form` | `@xframe_options_exempt` on a form that changes data |
| Variant | GET /integrations/consent/ | integrations/middleware.py `FrameMiddleware` | removes `X-Frame-Options` for a path prefix that contains forms |
| Safe twin | GET /integrations/embed/&lt;survey>/ | integrations/embed.py `embedded_result` | the same decorator on a public page without forms or session data |

Proof: header missing in all three; the difference is what the page can do.

### INFO-001 User data in an answer (CWE-200)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /api/people/&lt;id>/ | api/people.py `person` | `JsonResponse(model_to_dict(user))` |
| Variant | GET /api/surveys/&lt;id>/full/ | api/serializers.py `SurveyFullSerializer` | `depth = 2` pulls in the author with all columns |
| Safe twin | GET /api/people/&lt;id>/card/ | api/serializers.py `PersonCardSerializer` | explicit `fields` |

Proof: the JSON contains the key `password` in main and variant, not in the twin.

### INFO-002 Status page (CWE-497)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /integrations/status/ | integrations/status.py `status` | `JsonResponse(dict(os.environ))` |
| Variant | GET /integrations/status/settings/ | integrations/status.py `settings_dump` | comprehension over `dir(settings)` |
| Safe twin | GET /integrations/status/version/ | integrations/status.py `version` | fixed keys: application and Python version |

Proof: a synthetic variable set by the test appears in main, `SECRET_KEY` in the variant, neither in the twin.

### INFO-003 Error details (CWE-209)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /integrations/report/?id= | integrations/errors.py `report` | `except Exception: return HttpResponse(traceback.format_exc())` |
| Variant | any DRF error below /api/ | api/exceptions.py `detailed_handler` | exception handler returns `str(exc)` and the last query |
| Safe twin | GET /integrations/summary/?id= | integrations/errors.py `summary` | logs the exception, returns a short text with a reference number |

Proof: the body names a source file in main and contains SQL in the variant, neither in the twin.

### INFO-004 Cached personal data (CWE-488)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /integrations/my-votes/ | integrations/caching.py `my_votes` | `cache.get_or_set("my-votes", …)` with no user in the key |
| Variant | GET /integrations/my-surveys/ | integrations/caching.py `surveys_for_request` | module-level dict that keeps the first user's rows |
| Safe twin | GET /integrations/own-votes/ | integrations/caching.py `own_votes` | the user id is part of the key |

Proof: `ben` sees the rows of `ada` after her request in main and variant, his own in the twin.

### RACE-001 Spend a credit (CWE-362)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /integrations/credits/spend/ | integrations/credits.py `spend_credit` | reads `credits`, subtracts in Python, saves |
| Variant | POST /integrations/credits/claim/ | integrations/credits.py `claim_bonus` | `exists()` and then `create()` without a constraint |
| Safe twin | POST /integrations/credits/use/ | integrations/credits.py `use_credit` | `filter(pk=…, credits__gt=0).update(credits=F("credits") - 1)` and a check of the row count |

Proof: two threads with a barrier spend one credit twice in main and variant, once in the twin. Postgres only.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** For each example the proof input has the stated effect on the main location and on the variant. Verified by one test class per example ID in `tests/`.
- **AC3** The same input, or the matching input for a differently named field, reaches the safe twin and has no such effect. The twin also has one normal request that succeeds. Verified by the same test class.
- **AC4** The answer key has 22 rows with `expectedFinding: true` and 11 with `false` for this specification, each twin linked to both locations. Verified by `python scripts/answer_key.py --check`.
- **AC5** New application source has no comment, name, docstring, message or template text that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md) and by review.
- **AC6** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md).
- **AC7** Child processes in tests start with an explicit, minimal environment. Verified by review of the helper.

## Test strategy

One class per example ID with three cases: main, variant, twin. Assert the effect (rows, stored value, response part, marker), not the source text. Use Django's test client with the seeded users. A test for a twin must fail if the protection is removed: try it once by hand and note the result in the run log.

## Order of work

1. CONF-001 to CONF-006.
2. INFO-001 to INFO-004.
3. RACE-001.

Each pull request contains code, tests and answer key rows for its examples, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` is green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
