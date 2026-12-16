# ORM injection (`ORM-001` to `ORM-003`, CWE-943)

Back to the [vulnerabilities index](../vulnerabilities.md).

These three examples pass user-controlled field names or lookup keys into Django ORM methods such as `filter()`, `Q()`, `values()`, and `order_by()`. Each example has a main location, a variant, and a safe twin.

## Summary

| ID | Role | Route | File and symbol | Input | Expected finding |
| --- | --- | --- | --- | --- | --- |
| ORM-001 | Main | `GET /reports/members/` | `reports/directory.py` (`member_directory`) | `query:user__password__startswith` | Yes |
| ORM-001 | Variant | `POST /api/members/search/` | `api/search.py` (`MemberSearchView.get_queryset`) | `json:user__password__startswith` | Yes |
| ORM-001 | Twin | `GET /reports/members/find/` | `reports/directory.py` (`member_find`) | `query:user__password__startswith` | No |
| ORM-002 | Main | `GET /reports/people/` | `reports/directory.py` (`people_fields`) | `query:fields` | Yes |
| ORM-002 | Variant | `GET /reports/people/sorted/` | `reports/directory.py` (`PeopleSortedView.get_ordering`) | `query:sort` | Yes |
| ORM-002 | Twin | `GET /reports/people/columns/` | `reports/directory.py` (`people_columns`) | `query:fields` | No |
| ORM-003 | Main | `POST /reports/codes/redeem/` | `reports/codes.py` (`redeem_code`) | `json:code__startswith` | Yes |
| ORM-003 | Variant | `POST /reports/codes/check/` | `reports/decorators.py` (`with_code`) | `json:code__startswith` | Yes |
| ORM-003 | Twin | `POST /reports/codes/use/` | `reports/codes.py` (`use_code`) | `json:code` | No |

## Notes by ID

- **ORM-001:** Unpacks query parameters directly into `filter()` or builds `Q(**{key: value})` objects from a JSON body, allowing relation traversal across model fields. The twin filters keys against `MEMBER_FIELDS`.
- **ORM-002:** Passes user-supplied field names from `fields` into `values()` and `sort` into `get_ordering()`. The twin restricts selected fields to `PEOPLE_FIELDS`.
- **ORM-003:** Unpacks a JSON object directly into `filter(**payload)` in the view or `Q(**payload)` inside a decorator. The twin reads only the fixed `code` field with `payload.get('code', '')`.

See also [SQL injection](sql.md).
