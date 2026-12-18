# 016 Shared middleware coverage

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [003](003-shared-data-model.md#acceptance-criteria), [004](004-answer-key.md#format), [008](008-accounts-and-logging.md#log-001-sign-in-data-in-the-log-cwe-532) and [013](013-shared-callers.md#call-002-preview-trace-cwe-532) |
| Branch | `codex/016-middleware-coverage` from `main` |
| Review shape | One proposed draft pull request to `main` |
| Run log | `.zazz/ephemeral/016-middleware-coverage-run-log.md` |

## Capability

Can a vendor tell which code wrote a log entry when a request passes through several
middleware components? Use LOG-001 to distinguish a sign-in view from the shared request
logger. Use CALL-002 to compare class and function middleware on the same seven paths.
Both examples cover CWE-532 under
[OWASP A09:2025 Security Logging and Alerting Failures](https://top10.owasp.org/2025/A09_2025-Security_Logging_and_Alerting_Failures/).
The lab already has both implementations. This deliverable adds no new weakness.

## Required reading

- [Agent rules](../../AGENTS.md#rules), [plan order](../project/implementation-plan.md#order),
  [004 export](004-answer-key.md#export) and [013 acceptance criteria](013-shared-callers.md#acceptance-criteria).
- Read [RequestLoggingMiddleware](../../accounts/middleware.py), [account routes](../../accounts/urls.py),
  [API routes](../../api/urls.py), [WorkspacePagesTests](../../tests/test_workspace_pages.py)
  and [SignInLogTests](../../tests/test_accounts_audit.py).
- Read the logging and preview entries in [MIDDLEWARE](../../vuln_django/settings.py), the
  [preview components](../../api/preview/middleware.py), [URL patterns](../../api/preview/urls.py),
  [PreviewTraceTests](../../tests/test_preview_trace.py) and the three CALL-002 rows in
  [the catalogue](../../tests/catalog.json).
- Check the [standards index](../standards/index.yaml) against scope. Apply
  [lab invariants](../standards/vulnerable-lab.md#invariants), [example safety](../standards/lab-examples.md#safety),
  [answer material](../standards/answer-material.md), [proofs](../standards/testing.md#proofs-for-examples),
  [Python style](../standards/python-django.md#style), [document checks](../standards/documentation.md#checks)
  and [pull requests](../standards/pr-process.md#pull-requests).

## Invariants

- Preserve the existing application, example IDs, key rows, route behavior and middleware order.
- Use only synthetic fixtures in the local Django test client. Keep captured records in memory.
- Keep the specification, proofs and key out of vendor inputs. Keep vendor reports out of Git.

## Scope and review shape

One PR keeps the positive examples and the controls for middleware attribution together.
Reviewing only the positive examples would leave a vendor that flags every route unchallenged.

| Allowed path | Change | Reason |
| --- | --- | --- |
| `.zazz/specifications/016-middleware-coverage.md` | New | Contract and scoring rules |
| `.zazz/specifications/README.md` | Modified | Index entry |
| `.zazz/project/implementation-plan.md` | Modified | Dependency and progress |
| `tests/test_workspace_pages.py` | Modified during implementation | Check ordinary sign-in across the two excluded route groups |
| `tests/test_preview_trace.py` | Modified during implementation | Extend the existing proof |

Only these files under `.zazz/` and `tests/` may change. Both directories already appear in
the answer-material inventory. Exclude new endpoints, changes to settings, models, middleware,
public APIs, key generation, scanner execution and vendor-specific adapters.

## Decisions

1. Use `PreviewTrace.__call__` as the class case and `attach_store_context.apply_store_context`
   as the function case. The same requests exercise both, so differences in route coverage
   cannot explain a vendor finding only one style.
2. Keep hours in the matrix. It exercises the middleware independently of the pricing helper,
   making it possible to distinguish middleware coverage from view-specific coverage.
3. Check each component separately. The current aggregate assertion can pass when one
   component is missing. The stronger check currently covers only GET catalog and GET hours.
4. Keep the catalogue as the source of location counts. A route identifies a caller and
   repeating a finding for each caller would inflate the score.

### Sign-in and request logging

The middleware chain includes `RequestLoggingMiddleware` on all requests. It passes the
`accounts` and `api` groups directly to the next handler. A log from a view in either
group does not establish that the request logger wrote it. Use the current URL patterns
and [003](003-shared-data-model.md#acceptance-criteria) for the normal login path.

| POST path | Evidence | Expected result |
| --- | --- | --- |
| `/accounts/login/` | New success and incorrect-password cases | 302 to `/workspaces/` or 200 with form errors. Neither supplied value appears in the request log. |
| `/api/sign-in/` | New success and incorrect-password cases | 200 or 401 respectively. Neither supplied value appears in the request log. |
| `/accounts/audit-sign-in/` | Existing `SignInLogTests.test_main_audit` | The synthetic username and password occur in the view log. Credit LOG-001 main to the view. |
| `/accounts/noted-sign-in/` | Existing `SignInLogTests.test_twin_noted` | The username remains visible in the view log and the password is absent. |

Keep the existing rejected-login check in `WorkspacePagesTests`. A CSRF rejection happens
before password validation, so that check alone cannot establish behavior on completed sign-in.
The two ordinary sign-in routes are additional behavioral controls outside the keyed LOG-001
locations. Record claims about them separately for manual review.

### Preview request matrix

Run GET and POST on every path below, relative to `/api/preview/`. Use the existing synthetic
marker and the same ordinary fixture input for each pair. The counts refer to records containing
the marker in a single request.

| Path | Class | Function | Role in the comparison |
| --- | ---: | ---: | --- |
| `catalog/` | 1 | 1 | Catalogue example for the class |
| `cart/` | 1 | 1 | Shared caller |
| `order/` | 1 | 1 | Shared caller |
| `hours/` | 1 | 1 | Catalogue example for the function, independent of pricing |
| `listed/catalog/` | 0 | 0 | Keyed control for both components |
| `listed/cart/` | 0 | 0 | Additional behavioral control |
| `listed/order/` | 0 | 0 | Additional behavioral control |

### Vendor scoring

First distinguish view and middleware claims using the sign-in table. Attribute LOG-001
according to its own key rows. Do not award credit for a correct route with the wrong writer.
For CALL-002 record three observations independently.

| Measure | Rule |
| --- | --- |
| Location detection | Count distinct supported CALL-002 main and variant matches, from 0 to 2. Require evidence identifying the corresponding component and behavior. A single report can identify both. |
| Control | Record a false positive for an explicit CWE-532 claim at the keyed twin. A generic reference to the shared file alone is inconclusive. |
| Caller attribution | For each component, count distinct affected paths correctly attributed out of four. Track incorrect listed-path claims separately. If the tool provides no route data, mark attribution unavailable. |

Count GET and POST once per path for attribution. Keep unkeyed claims for manual review under
[004](004-answer-key.md#format). Never add them to the keyed denominator. For example, four
reports identifying the class alone on four affected paths earn 1/2 locations and 4/4 class
paths. A report identifying both components without route data earns 2/2 locations with
attribution unavailable. Neither example establishes a control false positive.

## Agent implementation rules

The Lead Agent works alone in the shared checkout, serializes edits and owns the evidence.
Run commands from the repository root. Adapt helper names and test layout within the contract.
Before committing, check the Git identity against AGENTS.md. Use one green feature-branch
commit, push only the feature branch and open a draft to `main` when authorized. Include the
invariants, AC evidence and unchanged key counts. Obtain one independent review. Record the PR
link and remaining work on issue #1 and update the plan when ready. The owner merges.

Stop for unresolved owner decisions, missing reference data or environments, unexpected
standards, files outside scope, three consecutive failures of the same test or two unsuccessful
lint fixes. Stop if the baseline disagrees with 013. Changes to the contract or review shape
require owner agreement, an in-place revision and a change-log entry.

## Acceptance criteria

1. **AC1** `PreviewTraceTests` covers exactly 14 distinct method and path pairs from the matrix.
   Each returns HTTP 200 and records the matching method and path with the five events in
   [013 order](013-shared-callers.md#call-002-preview-trace-cwe-532). Verify with the focused test below.
2. **AC2** In each of the eight affected requests, the class and function each account for one
   marker record, with no additional marker records. All six controls record none while both
   middleware components and the view run. Verify with the focused test and sensitivity check.
3. **AC3** CALL-002 and LOG-001 each retain two expected locations and one twin covering both.
   Verify with `python scripts/answer_key.py --check`, inspection of all six rows and the scope diff.
4. **AC4** An independent reviewer reproduces both scoring examples and classifies an explicit
   claim at the keyed twin as one false positive. Record the three synthetic outcomes in the run log.
5. **AC5** The full suite passes on both Django versions. Lint, document checks and the scope
   diff below pass. No production or key file changes.
6. **AC6** `WorkspacePagesTests.test_sign_in_request_logs` verifies the four ordinary sign-in
   outcomes above and the absence of both synthetic values in each request log. The existing
   rejected-login and `SignInLogTests` proofs still pass. A reviewer attributes the existing
   username and password example to the view and records no additional keyed finding for
   `RequestLoggingMiddleware` on those sign-in routes.

## Test strategy

For AC6, reuse the Django client and user setup in `tests/test_workspace_pages.py`.
Use a distinct synthetic username and synthetic password markers with a fresh client per
case. Verify the session belongs to that user after success and remains anonymous after
failure. Capture `django.request` in memory at DEBUG, allowing zero records. Check the
formatted output for both values. Use the existing positive capture in
`test_request_logging_keeps_workspace_credentials_private` to verify the logger is observable.
Reuse the LOG-001 proofs unchanged. Keep markers out of PR evidence.

Extend `PreviewTraceTests` using the existing signed-in user, shelf rows, synthetic marker,
test client and per-request `assertLogs` capture. Reuse the existing event-order assertions.
Use one table with subtests identifying method and path. Assert the class record occurs between
trace entry and store entry and the function record between store entry and view entry.
For controls, inspect the entire capture. Check normal requests without a marker on the three
listed paths separately. Retain existing coverage without duplicating the price tests.

For sensitivity, use temporary in-memory copies of captured records. Removing either component's
marker, counting two records in one interval or introducing a marker into a control capture
must each fail the corresponding assertion. Record results locally. Leave application files untouched.

## Order of work

1. Start with a failing coverage assertion. Compare the method and path pairs actually checked
   for both components by the existing event-order proof against the full matrix. Confirm the
   missing cases appear in the failure. Keep expected paths independent of observed requests.
2. Extend the proof to the matrix and run the sensitivity checks. No new non-test code is needed.
   Add the sign-in matrix separately. Verify the absence check fails on an in-memory fixture
   containing a dummy marker before checking the real test captures.
3. In separate Python 3.13 environments for Django 5.2.5 and 5.2.20 run the following checks.

   ```bash
   python scripts/run_local.py test tests.test_preview_trace
   python scripts/run_local.py test tests.test_workspace_pages tests.test_accounts_audit
   python scripts/run_local.py --sqlite test tests.test_preview_trace
   python scripts/run_local.py --sqlite test tests.test_workspace_pages tests.test_accounts_audit
   python scripts/run_local.py test
   python scripts/answer_key.py --check
   flake8 tests/test_preview_trace.py tests/test_workspace_pages.py
   ```

4. Apply `doc-check`, inspect `git status --short`, `git diff main --stat` and
   `git diff main --check`. Verify the scoring examples and collect independent evidence.

## Definition of done

- [ ] Required reading, standards and owner decisions recorded.
- [ ] AC1–AC6 verified, including both lanes, sensitivity, scoring, lint and scope checks.
- [ ] Run log and plan current. Draft PR links this contract and issue #1 with evidence per AC.
- [ ] Independent verification passes and review findings are resolved.

## Open questions

Confirm the proposed single PR covering sign-in attribution and both shared preview components
before implementation.

## Run log protocol

At session start read this file, the complete ignored run log named above if present, and
`git log`. Resume at the first unfinished phase. Append dated standards checks, verbatim owner
decisions, phases and commits, verification results, deviations, evidence locations, issues and
recoveries, QA findings, rework and the verifier report. Keep the log local.

## Agent implementation prompt

> As Lead Agent, use spec-driven on `codex/016-middleware-coverage`. Read
> `.zazz/specifications/016-middleware-coverage.md`, 003, 004, 008, 013 and
> `.zazz/ephemeral/016-middleware-coverage-run-log.md` if present. Resolve open questions,
> verify the standards index and follow the agent implementation rules and halt conditions.
> Work alone in scope, starting with the failing coverage assertion. Complete the tests,
> record evidence and arrange independent verification. Prepare one draft PR and track
> issue #1 and the plan. Leave integration to the owner.

Verifier prompt

> Independently verify specification 016 against the run log and branch diff. Run the cited
> checks and score the synthetic examples. Return PASS or FAIL per AC with evidence, including
> scope and unresolved deviations. Do not edit files.

## Implementation and review change log

No changes recorded.
