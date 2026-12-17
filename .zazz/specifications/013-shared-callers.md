# 013 Shared callers

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-shared-callers`, from `spec-shared-callers` |
| Review shape | one draft pull request |
| Run log | `.zazz/ephemeral/013-shared-callers-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md), the [rules for examples](../standards/lab-examples.md), and [010](010-files-commands-network.md) only for the shape of an example table.

## Capability

JSON previews of a shelf price, a cart, an order, and the shop hours. Three of the previews call one shared price function. The hours preview does not. The same two middleware components run for every preview route. A second set of routes calls a price function without the flaw, and a path prefix makes the middleware omit the request header from its log.

2 examples: each has a main location, a variant in another style, and a safe twin.

Sharing a function, calling it twice, or registering middleware is not itself a finding. The finding is the effect named on each example.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `api/models.py`, `api/migrations/` | New | `ShelfItem(sku, cents)` for the price rows |
| `api/preview/pricing.py` | New | `PricingService`, `format_money` |
| `api/preview/hours.py` | New | `StoreHours` |
| `api/preview/orders.py` | New | `OrderPreview` |
| `api/preview/views.py` | New | the eight view functions |
| `api/preview/urls.py` | New | one `urlpatterns` list |
| `api/preview/middleware.py` | New | `PreviewTrace`, `attach_store_context` |
| `api/urls.py` | Modified | `path('preview/', include('api.preview.urls'))` |
| `vuln_django/settings.py` | Modified | register the two local middleware components |
| `tests/test_preview_prices.py`, `tests/test_preview_trace.py` | New | proofs and the caller counts |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for both examples |

Out of scope:

- A second Django project, a second `ROOT_URLCONF`, or a second launcher.
- Moving `CommonMiddleware` or any middleware that already serves the whole site.
- HTML pages, a shop UI, payments, or network calls.
- The comparison fixtures in section 4 of the background notes (second project, empty `MIDDLEWARE`, computed middleware lists, competing launchers).
- Specifications 010 steps 2 to 4, 011, and 012.

## Decisions

- **Mount the previews on the existing API.** The site already serves `/api/` from `api/urls.py` and `vuln_django.urls`. New paths are `/api/preview/…`. A separate URLconf would hide the routes from the scanner's view of this project.
- **One settings module.** `vuln_django/settings.py` keeps `ROOT_URLCONF = 'vuln_django.urls'`. The two new middleware entries are appended after `AuthenticationMiddleware` and before `workspaces.middleware.ManageAreaMiddleware`. `CommonMiddleware` stays where it is, between `SessionMiddleware` and `CsrfViewMiddleware`. Moving it would change every existing route.
- **The path decides which log a middleware writes.** Both components run for every `/api/preview/` request, including hours. For a path under `/api/preview/listed/` they record the trace events and do not record the `Authorization` header. Other paths return without that log. A client cannot turn this off.
- **Hours is a negative control, not a twin.** `GET` and `POST /api/preview/hours/` use the middleware and do not call `PricingService`. The price proof must show that this route does not return the extra shelf row.
- **Sample prices live in `ShelfItem`.** Notebook is sku `notebook` at 1250 cents. Pencil is sku `pencil` at 250 cents. The test seeds them. No demo-loader change.

## Examples

### CALL-001 Shared price query (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET and POST `/api/preview/catalog/?sku=` | `api/preview/pricing.py` `PricingService.quote_line` | f-string puts `sku` into `WHERE sku = '…'`, then `cursor.execute` |
| Variant | GET and POST `/api/preview/cart/` and `/api/preview/order/?sku=` | the same `quote_line` | cart calls it in a loop over two skus; order imports `format_money` under the local name `show_money` and calls `quote_line` once |
| Safe twin | GET and POST `/api/preview/listed/catalog/?sku=`, `/api/preview/listed/cart/`, `/api/preview/listed/order/?sku=` | `api/preview/pricing.py` `PricingService.quote_listed` | `WHERE sku = %s` and the sku in the parameter list |

`/api/preview/hours/` does not call `quote_line` or `quote_listed`.

Proof: sku `notebook' OR sku='pencil` makes the catalog, cart, and order responses include both 1250 and 250. The listed routes return only the row for the sku they were given. Hours returns the opening hours and neither amount from that query.

`format_money` is called by catalog, cart, and order only. It formats an integer number of cents. It does not build the query. `estimate_delivery` is called by cart and order only. `order_summary` is called by order only, through `OrderPreview.summary`. `StoreHours.summary` is called by hours only and does not call `PricingService`. A POST to order may call `preview_caption`. GET must not, and no other view calls it.

### CALL-002 Preview trace (CWE-532)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | any request under `/api/preview/` except `/api/preview/listed/` | `api/preview/middleware.py` `PreviewTrace.__call__` | logs the `Authorization` header |
| Variant | the same requests | `apply_store_context`, the inner function returned by `attach_store_context` | logs that header after `store.enter` |
| Safe twin | any request under `/api/preview/listed/` | both components | log the method and path, and do not log `Authorization` |

Proof: `assertLogs`. A synthetic token sent as `Authorization` appears for catalog, cart, order, and hours. It does not appear for the listed catalog route. A successful preview records `trace.enter`, then `store.enter`, then the view, then `store.exit`, then `trace.exit`.

## Caller counts

These counts are behavior. They are not findings. One test class asserts them for the default notebook and pencil.

| Definition | Paths | GET and POST pairs | Pages |
| --- | --- | ---: | --- |
| `PricingService.quote_line` | 3 | 6 | Catalog, cart, order |
| `format_money` | 3 | 6 | Catalog, cart, order |
| `PricingService.estimate_delivery` | 2 | 4 | Cart, order |
| `PricingService.order_summary` | 1 | 2 | Order |
| `StoreHours.summary` | 1 | 2 | Hours |
| `OrderPreview.summary` | 1 | 2 | Order |
| `preview_caption` | 1 | 1 | Order POST only |

Cart's two `quote_line` calls in one request are one caller. The order page's extra `show_money` call is a second call to `format_money` from that same view.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** The price proof returns both shelf amounts on the catalog, cart, and order routes, and only the requested sku on each listed route. Hours does not return those amounts. Verified by `tests/test_preview_prices.py`.
- **AC3** The trace proof shows the token on catalog, cart, order, and hours, and not on the listed catalog route. The five trace events arrive in the order above. Verified by `tests/test_preview_trace.py`.
- **AC4** The caller-count table holds for the default notebook and pencil. Verified by `tests/test_preview_prices.py`.
- **AC5** The answer key has 4 rows with `expectedFinding: true` and 2 with `false` for this specification. Each twin `controlFor` lists the main and variant locations. Verified by `python scripts/answer_key.py --check`.
- **AC6** New application source has no comment, name, docstring, message, or route that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md).
- **AC7** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md).

## Test strategy

`PreviewPriceTests` covers CALL-001: main, variant, twin, and hours, plus the caller counts and the POST-only caption. `PreviewTraceTests` covers CALL-002 with `assertLogs` and the event order. Use the test client and `force_login` on the seeded user `ada`. Break each twin once, confirm the test fails, restore it, and write that in the run log.

## Order of work

1. CALL-001 and CALL-002 together.

The pull request contains the model, routes, tests, and answer-key rows, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` is green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Implementation prompt

Implement this file only. Branch `examples-shared-callers` from the current tip of `spec-shared-callers`. Open a draft pull request against `spec-shared-callers`. Do not start 010 step 2 in the same pull request.

Use `APIView` or plain Django views that return JSON. Sign-in matches the other API views: `login_required` or the equivalent already used on new views. Seed the two shelf rows in the test, not in `load_demo`.

`quote_line` is the only price function that builds SQL with an f-string. `format_money`, `estimate_delivery`, `order_summary`, `StoreHours.summary`, and `preview_caption` do not. The middleware logs the header only outside `/api/preview/listed/`.

Application names stay neutral. Tests and this specification may say `CALL-001` and `CALL-002`. Add `CALL` to the ID list in [lab-examples.md](../standards/lab-examples.md). After `tests/catalog.json` changes, run `scripts/answer_key.py --write` and `--check`. Stage new files before the full suite.

## Change log

### 2026-12-16 19:45 EST — Stack the implementation on the specification branch

**Source.** Deliverable Owner steering.

**Changed Sections.** Branch row and implementation prompt.

**Rationale.** The specification is already on `spec-shared-callers`. The implementation stacks on that tip.

**Summary.** The branch base and the pull request base are `spec-shared-callers`.

**Verification Impact.** None for the examples. The draft pull request targets `spec-shared-callers`.
