# 008 Account and logging examples

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-accounts`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/008-accounts-and-logging-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Registration, kiosk sign-in, recovery by mail, PINs, tokens and sign-in logs, next to Django's own safe sign-in page. The examples cover stored secrets, recovery, sessions and log content.

14 examples: each has a main location, a variant in another style and a safe twin.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `accounts/` | Modified | modules named below, templates, migration |
| `api/authentication.py`, `api/sessions.py`, `api/serializers.py` | New / Modified | token classes, sign-in view, user creation |
| `vuln_django/settings.py` | Modified | `PUBLIC_BASE_URL`, in-memory mail backend, middleware entry |
| `tests/test_accounts_*.py` | New | proofs |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for every location below |

Out of scope:

- The request logging package that the app already uses; it is an existing row in specification [004](004-answer-key.md).
- Changes to `polls/`, to other example groups, or to the rules for examples.

## Decisions

- **Routes and names are part of this contract.** They are unique across all specifications and say nothing about the flaw. Other helper names are free if they stay neutral.
- **The twin uses the same feature as the main example.** A reader or tool must look at the data flow to tell them apart.
- **Normal users sign in with Django's `LoginView` at `/accounts/sign-in/`.** The examples are extra entry points, so the rest of the app stays usable.
- **Mail never leaves the process.** The mail backend is `locmem` or `console`.
- **All passwords, codes and tokens are synthetic.**

## Data model

- `RecoveryRequest(user, code, code_digest, created_at, used_at)`.
- `AccessToken(user, name, value, digest)`.
- `Pin(user, digest)`.

## Examples

### AUTH-001 Survey passcode digest (CWE-916)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/passcodes/ (`survey`, `passcode`) | accounts/passcodes.py `store_passcode` | `hashlib.md5(passcode.encode()).hexdigest()` |
| Variant | POST /accounts/passcodes/kiosk/ | accounts/passcodes.py `store_kiosk_passcode` | `hashlib.pbkdf2_hmac("sha256", …, b"polls", 10)`: right function, ten rounds and one shared salt |
| Safe twin | POST /accounts/passcodes/desk/ | accounts/passcodes.py `store_desk_passcode` | `make_password`; the same module uses MD5 with `usedforsecurity=False` for a cache key, which must not be reported |

Proof: two surveys with the same passcode get the same stored value in main and variant, different ones in the twin.

### AUTH-002 Password stored as text (CWE-256)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/register/ | accounts/views.py `register` | `User(username=…, password=form.cleaned_data["password"]).save()` |
| Variant | POST /api/users/ | api/serializers.py `UserCreateSerializer` | `ModelSerializer` without `create()`, so `password` is saved as sent |
| Safe twin | POST /accounts/join/ | accounts/views.py `join` | `User.objects.create_user(...)` |

Proof: the stored column equals the input in main and variant; in the twin it starts with the hasher name.

### AUTH-003 Compare a secret (CWE-208)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/tokens/check/ | accounts/tokens.py `token_matches` | `stored == supplied` |
| Variant | POST /accounts/tokens/device/ | accounts/tokens.py `digest_matches` | loop over character pairs that returns at the first difference |
| Safe twin | POST /accounts/tokens/verify/ | accounts/tokens.py `token_verified` | `constant_time_compare(stored, supplied)` |

Proof: checked by source only; the test asserts equal accept/reject results, not timing.

### AUTH-004 Sign-in messages (CWE-204)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/kiosk/ | accounts/kiosk.py `kiosk_sign_in` | different text for an unknown name and a wrong password |
| Variant | POST /api/sign-in/ | api/sessions.py `SignInView` | 404 for an unknown name, 401 for a wrong password |
| Safe twin | POST /accounts/desk/ | accounts/kiosk.py `desk_sign_in` | `authenticate()` and one message and status for both cases |

Proof: compare status and body for `ada` and `nobody`: different in main and variant, equal in the twin.

### AUTH-005 Recovery and sign-up answers (CWE-204)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/recover/ | accounts/recovery.py `request_recovery` | `No account uses this address` |
| Variant | GET /accounts/names/?name= | accounts/views.py `name_available` | public endpoint returns the matching address together with `taken` |
| Safe twin | POST /accounts/recover/start/ | accounts/recovery.py `start_recovery` | same answer for known and unknown addresses; the message is queued only for known ones |

Proof: responses differ in main and variant, are equal in the twin.

### AUTH-006 Recovery code (CWE-330)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/recover/code/ | accounts/codes.py `new_code` | six digits from `random.randint` |
| Variant | POST /accounts/recover/link/ | accounts/codes.py `link_code` | `sha1(email + date.today().isoformat())` |
| Safe twin | POST /accounts/recover/letter/ | accounts/codes.py `fresh_code` | `secrets.token_urlsafe(32)`, stored as a digest |

Proof: the test repeats the value with a fixed seed (main) or the known formula (variant); the twin gives a new value each time.

### AUTH-007 Link in the recovery mail (CWE-640)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/recover/mail/ | accounts/recovery.py `mail_link` | link built with `request.build_absolute_uri()`, while any host is allowed |
| Variant | POST /accounts/recover/mail/proxy/ | accounts/links.py `public_origin` | helper prefers `X-Forwarded-Host` |
| Safe twin | POST /accounts/recover/mail/fixed/ | accounts/links.py `site_link` | origin from the setting `PUBLIC_BASE_URL` |

Proof: a request with `Host: other.test` changes the link in Django's local mail outbox in main and variant, not in the twin.

### AUTH-008 Lifetime of the code (CWE-613)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/recover/confirm/ | accounts/recovery.py `confirm_recovery` | `created_at` is never compared |
| Variant | POST /accounts/recover/finish/ | accounts/recovery.py `finish_recovery` | checks the age but never sets `used_at`, so the code works again |
| Safe twin | POST /accounts/recover/complete/ | accounts/recovery.py `complete_recovery` | one conditional `update()` on unused and recent rows; continues only if one row changed |

Proof: an old code (main) and a second use (variant) succeed; both fail in the twin.

### AUTH-009 Whose password changes (CWE-640)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/recover/password/ (`code`, `user`) | accounts/recovery.py `set_password_for` | the code is valid, but the account comes from the form |
| Variant | POST /accounts/recover/step-two/ | accounts/recovery.py `step_two` | uses `session["recover_user"]`, which step one sets before the code is checked |
| Safe twin | POST /accounts/recover/new-password/ (`code`) | accounts/recovery.py `set_own_password` | account taken from the recovery row that belongs to the code |

Proof: the code of `ben` changes the password of `ada` in main; the twin changes only `ben`.

### AUTH-010 Session after sign-in (CWE-384)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/guest/ | accounts/guest.py `guest_sign_in` | writes `request.session["member"]` and keeps the session key |
| Variant | GET /accounts/continue/?s= | accounts/guest.py `continue_session` | loads `SessionStore(session_key=request.GET["s"])` and sets it as the cookie |
| Safe twin | POST /accounts/visitor/ | accounts/guest.py `visitor_sign_in` | the same custom session value after `request.session.cycle_key()` |

Proof: the session key is the same before and after sign-in in main, new in the twin.

### AUTH-011 Attempts (CWE-307)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/pin/ | accounts/pins.py `pin_sign_in` | four-digit PIN without a limit |
| Variant | POST /accounts/pin/counted/ | accounts/pins.py `counted_sign_in` | the counter key contains `X-Forwarded-For`, so the client chooses it |
| Safe twin | POST /accounts/pin/limited/ | accounts/pins.py `limited_sign_in` | counter in the cache per account, five attempts in fifteen minutes |

Proof: the tenth attempt is still checked in main and variant; 429 in the twin.

### AUTH-012 Access token (CWE-345)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /api/me/ (`Authorization`) | api/authentication.py `PlainTokenAuthentication` | base64 JSON with a user id and no signature |
| Variant | GET /api/me/compact/ | api/authentication.py `CompactTokenAuthentication` | checks the signature only if the token has one |
| Safe twin | GET /api/me/signed/ | api/authentication.py `SignedTokenAuthentication` | `signing.loads(token, salt=…, max_age=3600)` |

Proof: a token written by the test for `ada` is accepted in main and variant; 401 in the twin.

### LOG-001 Sign-in data in the log (CWE-532)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/audit-sign-in/ (`password`, `token`) | accounts/audit.py `audited_sign_in` | `logger.info("sign-in %s", request.POST.dict())` writes the password and the API token |
| Variant | any request below /accounts/trace/ | accounts/middleware.py `TraceMiddleware` | logs headers, including `Authorization` and `Cookie` |
| Safe twin | POST /accounts/noted-sign-in/ | accounts/audit.py `noted_sign_in` | logs a comprehension without the keys `password`, `code`, `token`, and `authorization` |

Proof: `assertLogs`. The test password and the posted API token appear in the main log. The `Authorization` value appears in the variant. None of those values appear in the twin. A normal sign-in still logs.

### LOG-002 Line breaks in the log (CWE-117)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /accounts/search/?q= | accounts/audit.py `logged_search` | f-string with `q` in a one-line text log |
| Variant | POST /accounts/feedback/ | accounts/audit.py `append_feedback` | writes `user;text\n` to a text file |
| Safe twin | GET /accounts/find/?q= | accounts/audit.py `logged_find` | logs `%r` of the value |

Proof: `a%0Asecond` gives two lines in main and variant, one in the twin.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** For each example the proof input has the stated effect on the main location and on the variant. Verified by one test class per example ID in `tests/`.
- **AC3** The same input, or the matching input for a differently named field, reaches the safe twin and has no such effect. The twin also has one normal request that succeeds. Verified by the same test class.
- **AC4** The answer key has 28 rows with `expectedFinding: true` and 14 with `false` for this specification, each twin linked to both locations. Verified by `python scripts/answer_key.py --check`.
- **AC5** New application source has no comment, name, docstring, message or template text that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md) and by review.
- **AC6** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md).
- **AC7** `AUTH-003` has no timing test; the key row says `proof: source`. Verified by the key check.

## Test strategy

One class per example ID with three cases: main, variant, twin. Assert the effect (rows, stored value, response part, marker), not the source text. Use Django's test client with the seeded users. A test for a twin must fail if the protection is removed: try it once by hand and note the result in the run log.

## Order of work

1. AUTH-001 to AUTH-003.
2. AUTH-004 to AUTH-009.
3. AUTH-010 to AUTH-012, LOG-001 and LOG-002.

Each pull request contains code, tests and answer key rows for its examples, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` is green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Change log

### 2026-12-16 15:05 EST — Log an API token

**Source.** Owner. Sensitive logging should show an API token, not only a password.

**Changed sections.** LOG-001.

**Rationale.** The example has to be the value a scanner is measured on. An API token in the body and in `Authorization` is that value.

**Summary.** The main log includes the posted `token`. The variant log includes `Authorization`. The twin omits `token` and `authorization`.

**Verification impact.** The LOG-001 proof asserts the synthetic token.

### 2026-12-16 15:10 EST — Also log the password

**Source.** Owner. The same example should log a password as well as an API token.

**Changed sections.** LOG-001.

**Rationale.** A sign-in body carries the password. A trace of headers carries the API token in `Authorization`. Both are the values a scanner is measured on.

**Summary.** The main log includes `password` and `token`. The variant log includes `Authorization`. The twin omits `password`, `token`, and `authorization`.

**Verification impact.** The LOG-001 proof asserts the test password in the main log and the synthetic token in both the main log and the variant.
