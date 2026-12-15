# Python and Django code style

How Python and Django code is written here, taken from the app as it is. It applies to `polls/`,
`vuln_django/`, `manage.py` and any app or script a specification adds. The lab rules in
[vulnerable-lab.md](vulnerable-lab.md) come first: neutral names, no hints in code.

## Style

- PEP 8 with 4-space indents. `flake8` with its default settings is the only linter; it is in
  `requirements.txt`. Run it on the files you changed: `flake8 <files>`. Do not add another formatter or
  linter unless a specification adds it.
- Single quotes for strings, as in the existing modules. Two blank lines between top-level classes and
  functions.
- Imports at the top of the module: standard library, then Django and other packages, then local
  imports (`from .models import Question`). Import names, not `*`.
- Write code a competent developer would write in a hurry: plain, idiomatic, without dead code. A
  weakness sits inside a real feature (see [lab-examples.md](lab-examples.md)).

## Django layout

- One Django app per area, with `models.py`, `views.py`, `urls.py`, `admin.py` and `tests.py` or a
  `tests/` package, like `polls/`. A new app is registered in `vuln_django/settings.py`.
- URL modules set `app_name` and name every route; code and templates use `reverse()` and `{% url %}`
  instead of literal paths.
- Templates live in `<app>/templates/<app>/`. Shared templates live in `templates/`.
- Settings are read from environment variables with safe local defaults, as `vuln_django/settings.py`
  does. Never commit real secrets; synthetic values only.
- Every model change has a migration. `python manage.py makemigrations --check` must report no change.
- Class-based views, function views, managers, signals, middleware and decorators are all welcome: the
  plan uses them on purpose. Follow the style of the specification you implement.

## Versions

The Python and Django versions are those that `requirements.txt` pins. Specification
[001](../specifications/001-python-django-baseline.md) changes them; until it lands, do not raise a pin.
Never raise a pin to silence an audit.
