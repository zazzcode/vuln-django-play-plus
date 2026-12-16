# Vulnerabilities answer key

Where the demonstrated weaknesses are in this app. One page per type.
This set is for people comparing scanner reports with the lab. It is not
scanner input. The scored list, with line anchors, is `tests/catalog.json`.
Give a scanner only the [export](scanning.md#export-source-for-a-scanner).

The original polls app is
[kaakaww/vuln_django_play](https://github.com/kaakaww/vuln_django_play),
based on the Django polls tutorial. This fork adds the extension pages
below. Each extension example has a main location, a variant, and a safe
twin unless a page says otherwise. A twin means: do not report this CWE at
that location.

Run the lab only on 127.0.0.1. All accounts and records are synthetic.

| Type | Page |
| --- | --- |
| Django SQL injection CVE | [CVE-2025-57833](vulnerabilities/django-cve.md) |
| SQL built from request data | [SQL-001..009](vulnerabilities/sql.md) |
| ORM lookups from request data | [ORM-001..003](vulnerabilities/orm.md) |
| Access control | [ACC-001..009](vulnerabilities/access.md) |
| Mass assignment | [MASS-001..004](vulnerabilities/mass-assignment.md) |
| Accounts, first three | [AUTH-001..003](vulnerabilities/accounts.md) |
| Original polls app | [ORIG-001..025](vulnerabilities/original-polls.md) |
| Not built yet | [Planned examples](vulnerabilities/not-yet.md) |
