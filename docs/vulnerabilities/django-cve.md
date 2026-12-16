# Django CVE-2025-57833

Back to the [vulnerabilities index](../vulnerabilities.md).

This group covers [CVE-2025-57833](https://nvd.nist.gov/vuln/detail/CVE-2025-57833), SQL injection through a `FilteredRelation` column alias in Django. Affected 5.2 releases are below 5.2.6. The lab compares Django 5.2.5 (vulnerable) against Django 5.2.20 (fixed, which rejects the same request).

Django 5.2.5 also carries later advisories, including CVE-2025-64459. Those are not separate catalogue rows.

## Application rows (`CVE-001`, CWE-89)

| Role | Route | File and symbol | Input | Expected finding |
| --- | --- | --- | --- | --- |
| Main | `GET /reports/groups/` | `reports/groups.py` (`option_groups`) | `query:key` | Yes on Django < 5.2.6 |
| Variant | `POST /api/groups/` | `api/groups.py` (`GroupView.get_queryset`) | `json:key` | Yes on Django < 5.2.6 |
| Twin | `GET /reports/groups/preset/` | `reports/groups.py` (`preset_groups`) | `query:show` | No |

- **Main:** Builds a `FilteredRelation` mapping from the `key` query parameter and passes it to `surveys.annotate(**relations)`.
- **Variant:** Builds a `FilteredRelation` mapping from the JSON `key` field through a helper and passes it to `alias(**relations)`.
- **Twin:** Maps the `show` query parameter through a fixed allowlist before calling `annotate(**relations)`. Safe on both Django 5.2.5 and 5.2.20.

## Dependency rows (`CVE-001-SCA`, CWE-1395)

| Role | File | Package and version | CVE | Expected finding |
| --- | --- | --- | --- | --- |
| Main | `requirements.txt` | `Django` `5.2.5` | CVE-2025-57833 | Yes |
| Twin | `requirements-fixed.txt` | `Django` `5.2.20` | CVE-2025-57833 | No |

Proofs live in `tests/test_option_groups.py`. See [SQL](sql.md) for the application SQL injection rows.
