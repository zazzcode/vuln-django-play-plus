# SQL injection (`SQL-001` to `SQL-009`, CWE-89)

Back to the [vulnerabilities index](../vulnerabilities.md).

These nine examples build SQL statements or fragments from request data. Each example has a main location, a variant, and a safe twin. `SQL-006` and `SQL-008` run on PostgreSQL only; the rest run on both PostgreSQL and SQLite.

## Summary

| ID | Role | Route | File and symbol | Input | Expected finding |
| --- | --- | --- | --- | --- | --- |
| SQL-001 | Main | `GET /reports/ballots/` | `reports/views.py` (`ballot_search`) | `query:note` | Yes |
| SQL-001 | Variant | `GET /reports/activity/` | `reports/activity.py` (`build_activity_sql`) | `query:note` | Yes |
| SQL-001 | Twin | `GET /reports/history/` | `reports/history.py` (`build_history_sql`) | `query:note` | No |
| SQL-002 | Main | `GET /reports/surveys/` | `reports/views.py` (`survey_titles`) | `query:title` | Yes |
| SQL-002 | Variant | `GET /reports/surveys/by-author/` | `reports/managers.py` (`SurveyReportManager.written_by`) | `query:author` | Yes |
| SQL-002 | Twin | `GET /reports/surveys/lookup/` | `reports/views.py` (`survey_lookup`) | `query:title` | No |
| SQL-003 | Main | `GET /reports/open/` | `reports/views.py` (`open_surveys`) | `query:word` | Yes |
| SQL-003 | Variant | `GET /reports/open/weighted/` | `reports/querysets.py` (`SurveyQuerySet.weighted`) | `query:weight` | Yes |
| SQL-003 | Twin | `GET /reports/open/search/` | `reports/views.py` (`open_survey_search`) | `query:word` | No |
| SQL-004 | Main | `GET /reports/popular/` | `reports/views.py` (`popular_surveys`) | `query:minimum` | Yes |
| SQL-004 | Variant | `GET /reports/options/` | `reports/measures.py` (`option_measure`) | `query:measure` | Yes |
| SQL-004 | Twin | `GET /reports/popular/range/` | `reports/views.py` (`popular_in_range`) | `query:minimum` | No |
| SQL-005 | Main | `GET /reports/ranking/` | `reports/views.py` (`ranking`) | `query:sort` | Yes |
| SQL-005 | Variant | `GET /reports/ranking/live/` | `reports/ranking.py` (`RankingMixin.get_queryset`) | `query:sort` | Yes |
| SQL-005 | Twin | `GET /reports/ranking/board/` | `reports/views.py` (`ranking_board`) | `query:sort` | No |
| SQL-006 | Main | `GET /reports/tables/` | `reports/views.py` (`table_rows`) | `query:name` | Yes |
| SQL-006 | Variant | `GET /reports/columns/` | `reports/columns.py` (`select_columns`) | `query:fields` | Yes |
| SQL-006 | Twin | `GET /reports/tables/view/` | `reports/views.py` (`table_view`) | `query:name` | No |
| SQL-007 | Main | `GET /reports/saved/<int:view_id>/run/` | `reports/saved.py` (`run_saved_view`) | `form:condition` | Yes |
| SQL-007 | Variant | `POST /reports/saved/` | `reports/signals.py` (`refresh_saved_count`) | `form:name` | Yes |
| SQL-007 | Twin | `GET /reports/bookmarks/<int:bookmark_id>/run/` | `reports/bookmarks.py` (`run_bookmark`) | `form:value` | No |
| SQL-008 | Main | `GET /reports/settings/` | `reports/views.py` (`settings_by_key`) | `query:key` | Yes |
| SQL-008 | Variant | `GET /reports/settings/theme/` | `reports/json_filters.py` (`theme_clause`) | `query:theme` | Yes |
| SQL-008 | Twin | `GET /reports/settings/value/` | `reports/views.py` (`settings_value`) | `query:key` | No |
| SQL-009 | Main | `POST /reports/options/adjust/` | `reports/views.py` (`adjust_votes`) | `form:option` | Yes |
| SQL-009 | Variant | `POST /reports/options/clear/` | `reports/maintenance.py` (`clear_options`) | `form:ids` | Yes |
| SQL-009 | Twin | `POST /reports/options/reset/` | `reports/maintenance.py` (`reset_options`) | `form:ids` | No |

## Notes by ID

- **SQL-001:** Cursor search with f-string interpolation directly in the view or through a helper. The twin maps column names through a dictionary and passes the search value as a bound parameter.
- **SQL-002:** Model `raw()` query using `%` string formatting in a view and in a custom manager. The twin passes the value in the `raw()` parameter list.
- **SQL-003:** `QuerySet.extra()` using string concatenation in `where` and f-string interpolation in `select` on a custom queryset. The twin binds the filter value via `params`.
- **SQL-004:** `RawSQL` with an f-string in main, and `Func` with an unvalidated `function` name in the variant. The twin casts to `int` and binds the parameter in `RawSQL`.
- **SQL-005:** `ORDER BY` built with an f-string on a cursor or via `RawSQL` in a mixin. The twin selects the column from a fixed dictionary.
- **SQL-006 (PostgreSQL only):** Unchecked table name wrapped in `psycopg.sql.SQL()` and comma-split column names joined into SQL. The twin looks up the table in a fixed dictionary.
- **SQL-007:** Stored second-order SQL concatenation when running a saved view and inside a post-save signal handler. The twin uses a fixed column mapping and a bound parameter.
- **SQL-008 (PostgreSQL only):** JSONB key interpolated into `->>` and theme text formatted into a JSON literal. The twin binds the key with `%s`.
- **SQL-009:** `UPDATE` with f-string interpolation and `DELETE` with joined IDs. The twin builds `%s` placeholders and passes bound parameters.

See also [Django CVE-2025-57833](django-cve.md) and [ORM injection](orm.md).
