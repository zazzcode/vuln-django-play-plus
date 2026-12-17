# Original polls app (`ORIG-001` to `ORIG-025`)

Back to the [vulnerabilities index](../vulnerabilities.md).

These rows come from the upstream [kaakaww/vuln_django_play](https://github.com/kaakaww/vuln_django_play) application, based on the Django polls tutorial. All rows have `origin: upstream` and `expectedFinding: true`. They do not have safe twins.

## Polls routes

### `GET /polls/`

| ID | CWE | Class | File and symbol | Input |
| --- | --- | --- | --- | --- |
| ORIG-007 | CWE-79 | `stored-xss` | `polls/templates/polls/index.html` | `model:Question.questions_text` |

### `GET /polls/sql/` and `POST /polls/sql/`

| ID | CWE | Class | Method | File and symbol | Input |
| --- | --- | --- | --- | --- | --- |
| ORIG-001 | CWE-89 | `sql-injection` | `GET` | `polls/views.py` (`sql_injector`) | `query:sql` |
| ORIG-006 | CWE-79 | `reflected-xss` | `GET` | `polls/templates/polls/sequeleye.html` | `query:sql` |
| ORIG-010 | CWE-352 | `csrf` | `POST` | `polls/views.py` (`sql_injector`) | `query:sql` |

### `GET /polls/<str:injector_str>/`

| ID | CWE | Class | File and symbol | Input |
| --- | --- | --- | --- | --- |
| ORIG-002 | CWE-79 | `reflected-xss` | `polls/views.py` (`inject`) | `path:injector_str` |
| ORIG-003 | CWE-79 | `reflected-xss` | `polls/templates/polls/injector.html` | `path:injector_str` |

### `POST /polls/search/`

| ID | CWE | Class | File and symbol | Input |
| --- | --- | --- | --- | --- |
| ORIG-004 | CWE-79 | `reflected-xss` | `polls/views.py` (`search`) | `form:search_string` |
| ORIG-005 | CWE-79 | `reflected-xss` | `polls/templates/polls/search_detail.html` | `form:search_string` |

### `POST /polls/<str:question_id>/vote/`

| ID | CWE | Class | File and symbol | Input |
| --- | --- | --- | --- | --- |
| ORIG-008 | CWE-352 | `csrf` | `polls/views.py` (`vote`) | `form:choice` |
| ORIG-009 | CWE-352 | `csrf` | `polls/templates/polls/detail.html` | `form:choice` |
| ORIG-011 | CWE-862 | `missing-authorization` | `polls/views.py` (`vote`) | `path:question_id` |
| ORIG-012 | CWE-362 | `race-condition` | `polls/views.py` (`vote`) | `form:choice` |

## Settings, middleware, credentials, container, and SCA

These rows have no HTTP route.

### `vuln_django/settings.py`

| ID | CWE | Class | Subject |
| --- | --- | --- | --- |
| ORIG-013 | CWE-798 | `hardcoded-secret` | Hardcoded default `SECRET_KEY` |
| ORIG-019 | CWE-1188 | `insecure-default-settings` | `DEBUG` parsed with `bool(os.environ.get(...))` |
| ORIG-020 | CWE-1188 | `insecure-default-settings` | Wildcard default `ALLOWED_HOSTS` |
| ORIG-021 | CWE-614 | `insecure-cookie` | Missing secure cookie settings |
| ORIG-022 | CWE-532 | `sensitive-data-in-logs` | Request logging middleware enabled |

### `accounts/middleware.py`

| ID | CWE | Class | Symbol |
| --- | --- | --- | --- |
| ORIG-023 | CWE-532 | `sensitive-data-in-logs` | `RequestLoggingMiddleware.__call__` |

### `workspaces/management/commands/load_demo.py`

| ID | CWE | Class | Symbol |
| --- | --- | --- | --- |
| ORIG-017 | CWE-798 | `hardcoded-credentials` | `Command._administrator` |
| ORIG-018 | CWE-798 | `hardcoded-credentials` | `Command._member` |

### `Dockerfile`, `docker-micro.yml`, and `stackhawk.yml`

| ID | CWE | Class | File |
| --- | --- | --- | --- |
| ORIG-014 | CWE-798 | `hardcoded-credentials` | `Dockerfile` |
| ORIG-024 | CWE-250 | `container-root-user` | `Dockerfile` |
| ORIG-015 | CWE-798 | `hardcoded-credentials` | `docker-micro.yml` |
| ORIG-016 | CWE-798 | `hardcoded-credentials` | `stackhawk.yml` |

### `sca/requirements.txt` (SCA)

| ID | CWE | Class | Package and version | CVE |
| --- | --- | --- | --- | --- |
| ORIG-025 | CWE-1395 | `vulnerable-dependency` | `urllib3` `1.26.14` | CVE-2023-43804 |
