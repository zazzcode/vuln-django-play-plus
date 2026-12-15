# 009 Output and template examples

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-output`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/009-output-and-templates-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Comments, badges, charts, invitation texts, certificates and spreadsheet exports around surveys. The examples cover stored, reflected and browser-side markup, text used as a template, and spreadsheet cells.

11 examples: each has a main location, a variant in another style and a safe twin.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `discussion/` | Modified | views, model properties, template tags, templates, static script, exports |
| `accounts/templates/accounts/`, `accounts/rendering.py` | New | profile pages |
| `requirements-common.txt` | Modified | `Jinja2`, `Markdown` |
| `tests/test_output_*.py`, `tests/browser/` | New | proofs; browser cases with Playwright for Python |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for every location below |

Out of scope:

- Uploaded HTML files: FILE-003 in specification [010](010-files-commands-network.md).
- Changes to `polls/`, to other example groups, or to the rules for examples.

## Decisions

- **Routes and names are part of this contract.** They are unique across all specifications and say nothing about the flaw. Other helper names are free if they stay neutral.
- **The twin uses the same feature as the main example.** A reader or tool must look at the data flow to tell them apart.
- **Markers are harmless.** A payload sets `window.__pollsMarker` and nothing else.
- **Browser tests are few.** Only HTML-005 (variant) and HTML-007 (variant) need a browser; everything else is decided by the response body, parsed as HTML.

## Data model

- `CertificateLayout(survey, body)` for TPL-003. Comments and profiles come from specification 003.

## Examples

### HTML-001 Comment body (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /discussion/&lt;survey>/ | discussion/models.py `Comment.as_html` | model property returns `mark_safe(f"<p>{self.body}</p>")`; the template prints `{{ comment.as_html }}` |
| Variant | GET /discussion/&lt;survey>/feed/ | discussion/templatetags/discussion_tags.py `comment_list` | `simple_tag` joins rows in a comprehension and returns `mark_safe(...)` |
| Safe twin | GET /discussion/&lt;survey>/thread/ | discussion/models.py `Comment.as_paragraph` | `format_html("<p>{}</p>", self.body)` |

Proof: a stored `<img src=x onerror=window.__pollsMarker=1>` is an element in main and variant, text in the twin.

### HTML-002 Profile text (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /accounts/people/&lt;name>/ | accounts/templates/accounts/person.html | `{{ profile.bio\|safe }}` |
| Variant | GET /accounts/people/&lt;name>/card/ | accounts/templates/accounts/_card.html | included partial inside `{% autoescape off %}` |
| Safe twin | GET /accounts/people/&lt;name>/about/ | accounts/templates/accounts/about.html | `{{ profile.bio\|linebreaks }}` with autoescape on |

Proof: same stored marker as HTML-001.

### HTML-003 Answer without a template (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /discussion/find/?q= | discussion/views.py `find_comments` | `HttpResponse(f"<h1>{q}</h1>")` |
| Variant | GET /discussion/suggest/?q= | discussion/views.py `suggest` | JSON text returned with Django's default `text/html` content type |
| Safe twin | GET /discussion/lookup/?q= | discussion/views.py `lookup_comments` | the same f-string around `escape(q)` |

Proof: the reflected marker is markup in main and variant, text in the twin.

### HTML-004 `format_html` with a prepared string (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /discussion/badge/?label= | discussion/badges.py `label_badge` | `format_html("<b>" + label + "</b> {}", count)` |
| Variant | GET /discussion/badges/?label= | discussion/badges.py `badge_row` | `format_html_join("", f"<i>{label}</i>{{}}", rows)` |
| Safe twin | GET /discussion/tag/?label= | discussion/badges.py `tag_badge` | `format_html("<b>{}</b> {}", label, count)` |

Proof: `label=<u>x</u>` is markup in main and variant, text in the twin.

### HTML-005 Data for the page script (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /discussion/&lt;survey>/chart/?title= | discussion/templates/discussion/chart.html | `<script>const chart = {{ chart\|safe }}</script>` with JSON from the view |
| Variant | GET /discussion/preview/#… | discussion/static/discussion/preview.js | `target.innerHTML = decodeURIComponent(location.hash.slice(1))` |
| Safe twin | GET /discussion/&lt;survey>/graph/?title= | discussion/templates/discussion/graph.html | `{{ chart\|json_script:"chart-data" }}` and `textContent` in the script |

Proof: `</script>` in `title` ends the block in main, not in the twin; the variant needs the browser test.

### HTML-006 Website link (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /accounts/people/&lt;name>/links/ | accounts/templates/accounts/links.html | `<a href="{{ profile.website }}">` for a `CharField`: escaping does not stop a `javascript:` address |
| Variant | GET /accounts/people/&lt;name>/notes/ | accounts/rendering.py `render_notes` | `markdown.markdown(text)` passed to `mark_safe`, raw HTML stays in |
| Safe twin | GET /accounts/people/&lt;name>/contact/ | accounts/rendering.py `web_link` | returns the address only if its scheme is `http` or `https` |

Proof: the `href` keeps `javascript:` in main; no link in the twin.

### HTML-007 Escaped for the wrong place (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /discussion/themes/?theme= | discussion/templates/discussion/themes.html | unquoted attribute `<div class={{ theme }}>` |
| Variant | GET /discussion/greeting/?name= | discussion/templates/discussion/greeting.html | value inside a JavaScript template literal: `` const name = `{{ name }}` `` |
| Safe twin | GET /discussion/style/?theme=&name= | discussion/templates/discussion/style.html | quoted attribute, and `'{{ name\|escapejs }}'` in the script |

Proof: `theme=a onclick=…` adds an attribute in main; `${…}` is evaluated in the variant (browser test).

### TPL-001 Invitation text as template (CWE-1336)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /discussion/invitations/preview/ | discussion/invitations.py `preview_invitation` | `Template(body).render(Context({"user": user, "survey": survey}))` with the posted body |
| Variant | POST /discussion/invitations/subject/ | discussion/invitations.py `render_subject` | `engines["django"].from_string("Hello " + subject)` in a helper |
| Safe twin | POST /discussion/invitations/compose/ | discussion/invitations.py `compose_invitation` | fixed template file; the body is a context value |

Proof: `{{ user.password }}` prints the hash in main and variant, itself in the twin.

### TPL-002 Placeholders with `format` (CWE-134)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /discussion/notices/preview/ | discussion/notices.py `preview_notice` | `text.format(user=user)` lets the text walk attributes |
| Variant | POST /discussion/notices/batch/ | discussion/notices.py `batch_notices` | comprehension with `text.format_map({"user": user})` |
| Safe twin | POST /discussion/notices/fill/ | discussion/notices.py `fill_notice` | `string.Template(text).safe_substitute(name=user.username)` |

Proof: `{user.password}` prints the hash in main and variant, itself in the twin.

### TPL-003 Certificate layout with Jinja2 (CWE-1336)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /discussion/certificates/preview/ | discussion/certificates.py `preview_certificate` | `jinja2.Environment().from_string(layout).render(name=name)` |
| Variant | POST /discussion/certificates/stored/ | discussion/certificates.py `StoredCertificate.get_context_data` | class-based view renders a layout that was stored earlier |
| Safe twin | POST /discussion/certificates/print/ | discussion/certificates.py `print_certificate` | layout chosen from a fixed dict; the request gives only values, autoescape on |

Proof: `{{ 6*7 }}` gives 42 in main and variant, stays text in the twin.

### OUT-001 Spreadsheet export (CWE-1236)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /discussion/&lt;survey>/export.csv | discussion/exports.py `export_comments` | `csv.writer` writes bodies as they are |
| Variant | GET /discussion/&lt;survey>/stream.csv | discussion/exports.py `stream_comments` | generator for `StreamingHttpResponse` |
| Safe twin | GET /discussion/&lt;survey>/table.csv | discussion/exports.py `table_comments` | prefixes `'` when a cell starts with `=`, `+`, `-`, `@`, tab or carriage return |

Proof: the cell of the seeded comment `=1+1` starts with `=` in main and variant, with `'` in the twin.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** For each example the proof input has the stated effect on the main location and on the variant. Verified by one test class per example ID in `tests/`.
- **AC3** The same input, or the matching input for a differently named field, reaches the safe twin and has no such effect. The twin also has one normal request that succeeds. Verified by the same test class.
- **AC4** The answer key has 22 rows with `expectedFinding: true` and 11 with `false` for this specification, each twin linked to both locations. Verified by `python scripts/answer_key.py --check`.
- **AC5** New application source has no comment, name, docstring, message or template text that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md) and by review.
- **AC6** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md).
- **AC7** In the browser the marker is set on the two pages above and is still unset on their twins after one second. Verified by `tests/browser/`.

## Test strategy

One class per example ID with three cases: main, variant, twin. Assert the effect (rows, stored value, response part, marker), not the source text. Use Django's test client with the seeded users. A test for a twin must fail if the protection is removed: try it once by hand and note the result in the run log.

## Order of work

1. HTML-001 to HTML-004.
2. HTML-005 to HTML-007 with the browser tests.
3. TPL-001 to TPL-003 and OUT-001.

Each pull request contains code, tests and answer key rows for its examples, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` is green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
