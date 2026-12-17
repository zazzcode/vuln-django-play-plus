# Intentionally defective dependency pins

This page lists dependency pins the lab keeps so a software composition
scanner has something real to report. The pins are synthetic lab choices.
They are not a recommendation for any other project.

The original polls app is
[kaakaww/vuln_django_play](https://github.com/kaakaww/vuln_django_play).
Its historical manifest is preserved unchanged in `sca/requirements.txt`.
This fork adds two runtime lanes on top of that file. Credit for the
original application and that manifest belongs to the upstream project.

Scanners should read these files from the
[exported copy](scanning.md#export-source-for-a-scanner). Do not treat this
page as scanner input. The rows a report is scored against are in
`tests/catalog.json`.

## Runtime lanes

Both lanes install `requirements-common.txt` and then one Django pin.
`requirements-common.txt` is current on purpose. It is not part of the
defective set.

| File | Package | Pin | Role |
| --- | --- | --- | --- |
| `requirements.txt` | Django | 5.2.5 | Default lab. Last 5.2 release affected by CVE-2025-57833 |
| `requirements-fixed.txt` | Django | 5.2.20 | Comparison lane. Same feature, that CVE fixed |

Catalogue id `CVE-001-SCA`:

| Role | File | Expected finding |
| --- | --- | --- |
| main | `requirements.txt` | Report CWE-1395 / CVE-2025-57833 for Django 5.2.5 |
| twin | `requirements-fixed.txt` | Do not report CVE-2025-57833 for Django 5.2.20 |

CVE-2025-57833 is SQL injection through a `FilteredRelation` column alias.
Django fixed it in 5.2.6. The application example is `CVE-001`, on
`/reports/groups/` and the API variant. The preset-alias twin of that page
is safe on both pins.

Django 5.2.5 also has later advisories that this lab does not give their
own catalogue rows. The ones named in the version decision are
CVE-2025-64459 (`QuerySet.filter()`, fixed in 5.2.8) and CVE-2025-59681
(aliases on MySQL and MariaDB, fixed in 5.2.7). A scanner may report them.
They are not scored until a row is added. The lab stays on 127.0.0.1.

## Historical inventory

`sca/requirements.txt` is the original project's pin set, kept byte for byte
for inventory scans. The lab does not install it. The runtime uses the two
lanes above.

The catalogue asserts one finding in that file:

| ID | Package | Pin | CVE | Expected |
| --- | --- | --- | --- | --- |
| ORIG-025 | urllib3 | 1.26.14 | CVE-2023-43804 | Report it |

The other lines in that file are the original manifest. Notable old pins a
scanner will also see, and that this fork did not refresh:

| Package | Pin |
| --- | --- |
| Django | 3.2.25 |
| requests | 2.28.2 |
| certifi | 2022.12.7 |
| gunicorn | 20.1.0 |
| psycopg2 | 2.9.5 |
| flake8 | 4.0.1 |
| Faker | 15.3.4 |
| django-request-logging | 0.7.5 |

Findings on those lines are outside the scored catalogue until someone adds
a row. Do not "fix" the file to silence a scanner. A copy for repair work
starts from the export, not by editing this inventory.
