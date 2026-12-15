# 005 SQL and ORM examples

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-sql-orm`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/005-sql-and-orm-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Workspace editors get a reports area: search, rankings, saved views and a member directory. It carries the examples for SQL built from request data and for request data used as ORM keys.

12 examples: each has a main location, a variant in another style and a safe twin.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `reports/` (new app) | New | views, helpers, managers, querysets, signals, decorators, templates and migration named below |
| `api/search.py`, `api/urls.py` | New / Modified | JSON variant of ORM-001 |
| `vuln_django/settings.py`, `vuln_django/urls.py` | Modified | register the app and `/reports/` |
| `tests/test_reports_*.py` | New | proofs |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for every location below |

Out of scope:

- Column aliases from request data: specification [006](006-cve-2025-57833.md).
- Changes to `polls/`, to other example groups, or to the rules for examples.

## Decisions

- **Routes and names are part of this contract.** They are unique across all specifications and say nothing about the flaw. Other helper names are free if they stay neutral.
- **The twin uses the same feature as the main example.** A reader or tool must look at the data flow to tell them apart.
- **SQL is plain `SELECT` unless the example is about writing.** Proof inputs read or change seeded rows inside a test transaction only.
- **Django 5.2.5 has its own flaw in `filter(**data)`** (CVE-2025-64459, fixed in 5.2.8). ORM-001 and ORM-003 must be provable with ordinary lookup keys, so that they are real on both lanes.

## Data model

- `SavedView(owner, name, condition, row_count)` and `Bookmark(owner, name, field, value)` for SQL-007.
- `BallotCode(survey, code, used_at)` for ORM-003.
- The models of specification 003 stay unchanged.

## Examples

### SQL-001 Ballot note search (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/ballots/?note= | reports/views.py `ballot_search` | f-string puts `note` inside `ILIKE '%…%'`, then `cursor.execute(sql)` |
| Variant | GET /reports/activity/?note=&option= | reports/activity.py `build_activity_sql`, called by the class-based view `ActivityView` | a loop appends `column ILIKE '%value%'` parts to a list and joins them with `AND`; the query runs in the view, the string is built in the helper |
| Safe twin | GET /reports/history/?note=&option= | reports/history.py `build_history_sql` | same loop and join, but each part is `column ILIKE %s`, columns come from a dict in the module, values go into the parameter list |

Proof: `note=zz%' OR '1'='1`: main and variant return every ballot, the twin returns none.

### SQL-002 Survey title search with `raw()` (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/surveys/?title= | reports/views.py `survey_titles` | `Survey.objects.raw("… title ILIKE '%%%s%%'" % title)` |
| Variant | GET /reports/surveys/by-author/?author= | reports/managers.py `SurveyReportManager.written_by` | custom manager method formats the username into `self.raw(...)`; the view only calls the manager |
| Safe twin | GET /reports/surveys/lookup/?title= | reports/views.py `survey_lookup` | `raw(sql, [f"%{title}%"])`, f-string only around the parameter value |

Proof: a quote-breaking `OR` returns drafts in main and variant, nothing in the twin.

### SQL-003 Filter with `extra()` (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/open/?word= | reports/views.py `open_surveys` | `extra(where=["title ILIKE '%" + word + "%'"])` |
| Variant | GET /reports/open/weighted/?weight= | reports/querysets.py `SurveyQuerySet.weighted` | chained queryset method, `extra(select={"score": f"… * {weight}"})` |
| Safe twin | GET /reports/open/search/?word= | reports/views.py `open_survey_search` | `extra(where=["title ILIKE %s"], params=[f"%{word}%"])` |

Proof: `weight=0+41+1` returns the score 42 in the variant; the twin treats its input as text.

### SQL-004 Computed column with `RawSQL` (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/popular/?minimum= | reports/views.py `popular_surveys` | `annotate(total=RawSQL(f"(SELECT count(*) … votes > {minimum} …)", []))` |
| Variant | GET /reports/options/?measure= | reports/measures.py `option_measure` | `Func(F("votes"), function=measure)`: the request picks the SQL function name |
| Safe twin | GET /reports/popular/range/?minimum= | reports/views.py `popular_in_range` | `RawSQL("(… votes > %s …)", [int(minimum)])` |

Proof: `minimum=0 OR 1=1` changes the totals in main; the twin answers 400.

### SQL-005 Sort order in a raw query (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/ranking/?sort=&dir= | reports/views.py `ranking` | `cursor.execute(f"… ORDER BY {sort} {direction}")` |
| Variant | GET /reports/ranking/live/?sort= | reports/ranking.py `RankingMixin.get_queryset` | mixin used by a `ListView`: `order_by(RawSQL(self.request.GET["sort"], []))` |
| Safe twin | GET /reports/ranking/board/?sort=&dir= | reports/views.py `ranking_board` | the same f-string, but both parts are looked up in module dicts with a default |

Proof: `sort=(CASE WHEN 1=1 THEN votes ELSE -votes END)` flips the order with `1=2` in main and variant; the twin uses its default order.

### SQL-006 Table and column names (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/tables/?name= | reports/views.py `table_rows` | psycopg `sql.SQL("SELECT * FROM {}").format(sql.SQL(name))`, rendered with `as_string` |
| Variant | GET /reports/columns/?fields= | reports/columns.py `select_columns` | comprehension over `fields.split(",")` joined into the column list |
| Safe twin | GET /reports/tables/view/?name= | reports/views.py `table_view` | name must be a key of a fixed dict, then `sql.Identifier(...)`; `Identifier` alone would still allow every table |

Proof: `name=auth_group` returns rows of another table in main; the twin answers 404. Postgres only.

### SQL-007 Saved view used later (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /reports/saved/ then GET /reports/saved/&lt;id>/run/ | reports/saved.py `run_saved_view` | the condition text is stored with the ORM (safe), then read back and concatenated into SQL in another module |
| Variant | POST /reports/saved/ (on save) | reports/signals.py `refresh_saved_count` | `post_save` receiver runs `cursor.execute("… title = '" + instance.name + "'")` |
| Safe twin | POST /reports/bookmarks/ then GET /reports/bookmarks/&lt;id>/run/ | reports/bookmarks.py `run_bookmark` | stored value passed as a parameter; stored field name checked against a fixed dict when it is read, not only when saved |

Proof: a stored `' OR '1'='1` changes the later result in main and the stored count in the variant.

### SQL-008 Survey settings in JSON (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/settings/?key= | reports/views.py `settings_by_key` | f-string in `settings->>'{key}'` |
| Variant | GET /reports/settings/theme/?theme= | reports/json_filters.py `theme_clause` | builds the containment literal `settings @> '{"theme": "…"}'` with `%` formatting |
| Safe twin | GET /reports/settings/value/?key= | reports/views.py `settings_value` | `settings->>%s` with a parameter |

Proof: a quote in `key` changes the statement in main and variant; the twin returns an empty value. Postgres only.

### SQL-009 Statements that write (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /reports/options/adjust/ (`amount`, `option`) | reports/views.py `adjust_votes` | `UPDATE … SET votes = votes + {amount} WHERE id = {option}` |
| Variant | POST /reports/options/clear/ (`ids`) | reports/maintenance.py `clear_options` | `DELETE … WHERE id IN (" + ",".join(ids) + ")"` |
| Safe twin | POST /reports/options/reset/ (`ids`) | reports/maintenance.py `reset_options` | the same join, but it joins `%s` placeholders and passes the ids as parameters |

Proof: `ids=0) OR (1=1` affects every seeded row in the variant (inside a rolled-back test transaction) and none in the twin.

### ORM-001 Member directory filter (CWE-943)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/members/?… | reports/directory.py `member_directory` | `Profile.objects.filter(**request.GET.dict())` |
| Variant | POST /api/members/search/ (JSON) | api/search.py `MemberSearchView.get_queryset` | loop over the JSON keys: `query &= Q(**{key: value})` |
| Safe twin | GET /reports/members/find/?… | reports/directory.py `member_find` | dict comprehension keeps only keys of a fixed set, then the same `filter(**…)` |

Proof: `user__password__startswith=` works as a yes/no oracle in main and variant; the twin ignores the key. On Django 5.2.5 unfiltered keys can also reach CVE-2025-64459.

### ORM-002 Choose fields and order (CWE-943)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /reports/people/?fields= | reports/directory.py `people_fields` | `.values(*request.GET.getlist("fields"))` |
| Variant | GET /reports/people/sorted/?sort= | reports/directory.py `PeopleSortedView.get_ordering` | `ListView.get_ordering` returns the request value, so `user__password` sorts by the hash |
| Safe twin | GET /reports/people/columns/?fields= | reports/directory.py `people_columns` | intersection with a fixed tuple before `.values(*…)` |

Proof: `fields=user__password` returns the stored hash in main; the twin returns only allowed columns.

### ORM-003 Redeem a ballot code (CWE-943)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /reports/codes/redeem/ (JSON) | reports/codes.py `redeem_code` | `BallotCode.objects.filter(**json.loads(request.body)).first()` decides whether the code is valid |
| Variant | POST /reports/codes/check/ (JSON) | reports/decorators.py `with_code` | decorator resolves the object with `Q(**payload)` before the view runs |
| Safe twin | POST /reports/codes/use/ (JSON) | reports/codes.py `use_code` | `get(code=str(payload.get("code", "")))`: the field name is fixed and the value is text |

Proof: `{"code__startswith": ""}` redeems a seeded code in main and variant; the twin answers 404.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** For each example the proof input has the stated effect on the main location and on the variant. Verified by one test class per example ID in `tests/`.
- **AC3** The same input, or the matching input for a differently named field, reaches the safe twin and has no such effect. The twin also has one normal request that succeeds. Verified by the same test class.
- **AC4** The answer key has 24 rows with `expectedFinding: true` and 12 with `false` for this specification, each twin linked to both locations. Verified by `python scripts/answer_key.py --check`.
- **AC5** New application source has no comment, name, docstring, message or template text that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md) and by review.
- **AC6** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md).
- **AC7** SQL-006 and SQL-008 are skipped on SQLite with a reason; every other proof also runs on the SQLite fallback or its skip is explained. Verified by the test output of both databases.

## Test strategy

One class per example ID with three cases: main, variant, twin. Assert the effect (rows, stored value, response part, marker), not the source text. Use Django's test client with the seeded users. Compare results of two inputs (`1=1` and `1=2`) where a single result could be chance. A test for a twin must fail if the protection is removed: try it once by hand and note the result in the run log.

## Order of work

1. SQL-001 to SQL-004.
2. SQL-005 to SQL-009.
3. ORM-001 to ORM-003.

Each pull request contains code, tests and answer key rows for its examples, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` is green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
