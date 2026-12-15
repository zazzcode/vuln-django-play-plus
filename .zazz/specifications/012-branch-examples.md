# 012 Branch examples

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-branches`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/012-branch-examples-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Workspace editors get a results area for each survey: option lists, ballot lists, figures, printouts, cards, packed and exported files, downloads and links to go on. In every example a request value chooses a branch, and data from the same or another request field is handled differently on each branch. Whether a location is vulnerable depends on which branch the data takes, so a scanner has to follow each branch on its own.

18 examples: each has one main location and one safe twin. There are no variants; see [Decisions](#decisions).

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `results/` (new app) | New | `apps.py`, `urls.py`, the modules named below, templates; no models and no migration |
| `results/templates/results/` | New | `summary.html`, `options.html`, `ballots.html`, `figure.html`, `printout.html`, `card.html`, `share.html`, `column.html` |
| `vuln_django/settings.py`, `vuln_django/urls.py` | Modified | register the app, `/results/`, `RESULT_FILES_DIR` |
| `tests/test_results_*.py` | New | proofs, one file per group in [Order of work](#order-of-work) |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for every location below |

Out of scope:

- New models, the API package of specification [003](003-shared-data-model.md), and any change to `polls/`.
- Repeating sink classes as such. The sinks here are those of [005](005-sql-and-orm.md), [009](009-output-and-templates.md) and [010](010-files-commands-network.md); what is new is the control flow in front of them. No example here may share a route, file or symbol with those specifications.
- A request value that names the code to run directly, as CODE-001 in [010](010-files-commands-network.md) does. Here the dispatch only selects among fixed handlers; the flaw, where there is one, is in what the selected handler does with the data.
- Changes to other example groups or to the rules for examples.

## Decisions

- **Routes and names are part of this contract.** They are unique across all specifications and say nothing about the flaw. Other helper names are free if they stay neutral.
- **One main location and one twin per ID, no variant.** The subject is the branch, and the user asked for a twin next to every vulnerable route. A variant would need a second twin, which the key does not allow under one ID (`id` and `role` are unique together in [004](004-answer-key.md#format)). The [rules for examples](../standards/lab-examples.md#parts) ask for a variant; this specification departs from that on purpose, see [open question 1](#open-questions).
- **IDs come from the existing class groups,** continuing after the last number used by specifications 005 to 011: `SQL-010` to `SQL-013`, `ORM-004`, `ORM-005`, `CMD-003` to `CMD-005`, `FILE-004` to `FILE-006`, `HTML-008` to `HTML-010`, `NAV-002` to `NAV-004`. This keeps the class and CWE of each row the same as in the rest of the key, and needs no change to the ID list of the rules for examples. Every row's `shape` contains `"branch"`, so reports can count these examples apart.
- **The twin keeps the branches and the sinks of the main location.** It differs only on the branch where request data meets the sink. Where it reads naturally, the twin swaps the pairing: raw data goes to the harmless sink and the converted value to the sensitive one, so that the twin can only be told apart from the main location branch by branch.
- **The `if`/`elif`/`else` examples mirror three `match` examples** (SQL-010 and SQL-011, CMD-003 and CMD-004, ORM-004 and ORM-005) with the same sink, the same inputs and the same proof. Any difference between the two forms then comes from the statement form alone.
- **Python 3.13 is the only interpreter.** `match` needs Python 3.10 or later. Specification [001](001-python-django-baseline.md) moved both Django lanes, Docker and CI to 3.13, and `flake8` 7.1.2 in `requirements-common.txt` parses `match`. No code here may be written so that it also runs on older versions.
- **Every view needs a signed-in owner or editor of the survey's workspace,** through one helper, `results/access.py` `editable_survey(request, pk)`, which returns 404 otherwise. No view is `csrf_exempt`; the tests use Django's test client, which does not enforce CSRF. Access control is not a subject here, and this keeps the area free of unplanned weaknesses.
- **Files live below the setting `RESULT_FILES_DIR`,** read from the environment with the default `var/results` in the checkout, which `.gitignore` already covers. Survey files are in `RESULT_FILES_DIR/<survey id>/`, print layouts in `RESULT_FILES_DIR/layouts/`. Tests point the setting at their own temporary folder and create the files there.
- **Messages carry no request data.** The early-exit examples set a fixed text with Django's messages framework, so that no line-break or markup flaw appears beside the planned one.

## Data model

No new models. `Survey`, `Option`, `Ballot` and `Survey.settings` come from specification [003](003-shared-data-model.md). Raw SQL uses the table `workspaces_option`, which exists on Postgres and SQLite.

## Shared inputs

| Name | Value | Effect where it lands |
| --- | --- | --- |
| SQL marker | `%' OR 1=1 --` (in a `LIKE` text) or `x' OR 1=1 --` (in an `=` text) | options of the other workspace's surveys appear |
| SQL expression | `(SELECT 6*7)` | a column of `42` appears |
| ORM order | `voter__password` and `-voter__password` | the two answers list the voters in opposite order |
| Command marker | `x; printf polls-marker > marker.txt #` | `marker.txt` appears in the test's folder |
| Path marker | `../marker.txt` or `../marker` | a marker file in the parent of the read folder, inside the test's folder, is returned |
| Markup marker | `<b id="polls-marker">m</b>` | the element is in the parsed body |
| Address marker | `https://other.test/` | `Location` names `other.test` |

Proof values contain no `%` where the statement also has parameters. The editor in all proofs is the seeded `ada`, owner of `north`; the other workspace is `south`.

## Examples

Each example has a table of the two locations, one sentence on each, and a test table. Every row of a test table is its own test case: one per branch, with the proof input on the branch that matters and a normal input elsewhere.

### `match` statements

#### SQL-010 Options by mode, set and used in the same case (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/options/?mode=&term= | results/listing.py `option_list` | `case "text"`: reads `term` and runs `cursor.execute(f"… text LIKE '%{term}%'")`; `case "votes"`: `int(term)` goes to an ORM filter, 400 if it is not a number; `case _`: no rows |
| Safe twin | GET /results/&lt;survey>/options/table/?mode=&term= | results/listing.py `option_table` | `case "text"`: `term` goes to `filter(text__icontains=term)`; `case "votes"`: `int(term)` goes into the f-string SQL |

Main: in the `text` case the raw term is placed inside the SQL text. Twin: the only case that formats SQL formats an integer, and the raw term reaches only the ORM.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `mode=text` | SQL marker in `term` | other workspace's options | no rows |
| `mode=votes` | SQL marker in `term` | 400 | 400 |
| `mode=votes` | `term=2` | options with at least 2 votes | the same |
| `mode=other` | `term=a` | no rows | no rows |

#### CMD-003 Pack files, set in a case and used after the match (CWE-78)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /results/&lt;survey>/pack/ (`scope`, `label`) | results/packing.py `pack_results` | `case "all"`: `name = label`; `case "latest"`: `name = slugify(label) or "latest"`; `case _`: `name = "results"`; after the match `subprocess.run(f"tar -cf {name}.tar *.csv", shell=True, cwd=folder)` |
| Safe twin | POST /results/&lt;survey>/pack/named/ (`scope`, `label`) | results/packing.py `pack_named` | the same, but `case "all"` also uses `slugify(label) or "results"` |

Main: the `all` case keeps the raw label, and the shell line after the match uses it. Twin: every case that reads the label passes it through `slugify` before the shared shell line.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `scope=all` | command marker in `label` | marker exists | no marker, archive with the slug name |
| `scope=latest` | command marker in `label` | no marker | no marker |
| `scope=other` | command marker in `label` | no marker, `results.tar` | the same |

#### HTML-008 Figure caption, several patterns in one case (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/figure/?kind=&caption= | results/printing.py `chart_caption` | `case "bar" \| "column" as kind`: `HttpResponse(f"<figure class=\"{kind}\"><figcaption>{caption}</figcaption></figure>")`; `case "pie"`: `render` of `figure.html` with the caption; `case _`: 400 |
| Safe twin | GET /results/&lt;survey>/figure/label/?kind=&caption= | results/printing.py `chart_label` | the same, with `escape(caption)` in the shared case |

Main: both patterns of the shared case put the raw caption into markup; only the `pie` case escapes, through the template. Twin: the shared case escapes, and the `pie` case still passes the raw caption to the autoescaped template.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `kind=column` | markup marker | element present | escaped text |
| `kind=bar` | markup marker | element present | escaped text |
| `kind=pie` | markup marker | escaped text | escaped text |
| `kind=other` | markup marker | 400 | 400 |

#### FILE-004 Sheet download, the default case (CWE-22)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/sheet/?type=&name= | results/files.py `download_sheet` | `case "summary"` and `case "votes"` set fixed file names; `case _`: `path = folder / name`; 404 unless `path.is_file()`, then `FileResponse` |
| Safe twin | GET /results/&lt;survey>/sheet/file/?type=&name= | results/files.py `download_file` | `case _`: `path = folder / Path(name).name` |

Main: when the type matches no listed case, the default case joins the raw name to the folder. Twin: the default case keeps only the last part of the name, so it stays in the folder.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| no `type` | `name=../marker.txt` | marker returned | 404 |
| no `type` | `name=votes.csv` | file returned | file returned |
| `type=summary` | `name=../marker.txt` | `summary.csv` | `summary.csv` |
| `type=votes` | none | `votes.csv` | `votes.csv` |

#### NAV-002 Go on after the results, a case with a guard (CWE-601)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/next/?step=&next= | results/navigation.py `continue_to` | `case "back" if next_url:` redirects to `next_url`; `case "back":` and `case _:` redirect to the summary |
| Safe twin | GET /results/&lt;survey>/continue/?step=&next= | results/navigation.py `proceed_to` | the guard is `if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure())` |

Main: the guard only tests that the address is not empty, so any address reaches the redirect. Twin: the guard admits only an address on this host; anything else falls to the next case.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `step=back`, guard true | address marker in `next` | `other.test` | summary (guard false) |
| `step=back`, guard true | `next=/results/<survey>/options/` | that page | that page |
| `step=back`, guard false | empty `next` | summary | summary |
| `step=other` | address marker in `next` | summary | summary |

#### ORM-004 Ballot list, a match with no default (CWE-943)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/ballots/?order= | results/ballots.py `ballot_list` | `order = request.GET.get("order", "recent")`; `match order:` sets `order = "-cast_at"` or `"voter__username"`; no default; then `order_by(order)` |
| Safe twin | GET /results/&lt;survey>/ballots/table/?order= | results/ballots.py `ballot_table` | the same match assigns `field`, which starts as `"cast_at"`; `order_by(field)` |

Main: a value that matches no case keeps the request text, so the list can be sorted by any related field, the password hash included. Twin: an unmatched value leaves the fixed starting field.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| no case matches | ORM order, both values | opposite voter order | the same order twice |
| `order=recent` | none | newest first | newest first |
| `order=voter` | none | by name | by name |

The test creates two ballots by voters with different passwords in one survey of `north`.

### `if`, `elif` and `else`

These three examples mirror SQL-010, CMD-003 and ORM-004 line for line, with the same inputs and test tables.

#### SQL-011 Options by mode, same branch (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/options/search/?mode=&term= | results/listing.py `option_search` | `if mode == "text":` raw term in the f-string SQL; `elif mode == "votes":` `int(term)` to the ORM; `else:` no rows |
| Safe twin | GET /results/&lt;survey>/options/find/?mode=&term= | results/listing.py `option_finder` | `text` branch to the ORM, `votes` branch formats the integer |

Main and twin: as SQL-010. Test table: as SQL-010.

#### CMD-004 Bundle files, converted in one branch only (CWE-78)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /results/&lt;survey>/bundle/ (`scope`, `label`) | results/packing.py `bundle_results` | `if scope == "all": name = label`, `elif scope == "latest": name = slugify(label) or "latest"`, `else: name = "results"`; the shell line follows the join |
| Safe twin | POST /results/&lt;survey>/bundle/named/ (`scope`, `label`) | results/packing.py `bundle_named` | the `all` branch also uses `slugify` |

Main: one branch converts the label and its sibling does not, and the shell line after the join uses whichever ran. Twin: both branches that read the label convert it. Test table: as CMD-003.

#### ORM-005 Ballot rows, no `else` (CWE-943)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/ballots/rows/?order= | results/ballots.py `ballot_rows` | `if order == "recent": order = "-cast_at"`, `elif order == "voter": order = "voter__username"`, no `else`; `order_by(order)` |
| Safe twin | GET /results/&lt;survey>/ballots/grid/?order= | results/ballots.py `ballot_grid` | the branches assign `field`, which starts as `"cast_at"` |

Main and twin: as ORM-004. Test table: as ORM-004.

### Dispatch without `match`

#### CMD-005 Export formats in a dictionary of functions (CWE-78)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /results/&lt;survey>/export/ (`format`, `label`) | results/exports.py `export_results` and `write_text` | `EXPORTERS = {"csv": write_csv, "text": write_text}`; `EXPORTERS[format](folder, survey, label)`, 400 for an unknown key; `write_text` runs `subprocess.run(f"printf '%s\\n' {label} > results.txt", shell=True, cwd=folder)` |
| Safe twin | POST /results/&lt;survey>/export/note/ (`format`, `label`) | results/exports.py `export_note` | `WRITERS = {"csv": write_csv, "text": write_note}`; `write_note` writes the label with `Path.write_text` |

Main: the `text` key selects the function that hands the label to a shell. Twin: its dictionary maps `text` to a function without a shell; `write_text` stays in the same module, used only by the main route.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `format=text` | command marker in `label` | marker exists | no marker, label in `results.txt` |
| `format=csv` | command marker in `label` | no marker, file named with the slug | the same |
| `format=other` | command marker in `label` | 400 | 400 |

`write_csv` writes the options with the `csv` module to `<slugify(label) or "results">.csv` and puts no request text into cells, so that no spreadsheet-formula row appears beside the planned one.

#### FILE-005 Print layout, a dictionary of allowed values (CWE-22)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/layout/?kind= | results/files.py `layout_file` | `LAYOUTS = {"wide": "layout-wide.txt", "narrow": "layout-narrow.txt"}`; `name = LAYOUTS.get(kind, kind)`; reads `layouts / name` |
| Safe twin | GET /results/&lt;survey>/layout/preset/?kind= | results/files.py `layout_preset` | `name = LAYOUTS.get(kind, LAYOUTS["wide"])` |

Main: an unknown kind falls back to the request value itself, so the lookup lets any path through. Twin: an unknown kind falls back to a listed file.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| key missing | `kind=../marker.txt` | marker returned | wide layout |
| `kind=narrow` | none | narrow layout | narrow layout |

#### HTML-009 Printout style, `getattr` with a request name (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/printout/?style=&heading= | results/printing.py `printout` and `Printout.as_banner` | `method = getattr(Printout(rows), "as_" + style, None)`, 400 if missing; `as_table` uses `format_html_join`; `as_banner` returns `mark_safe(f"<h2>{heading}</h2>")`; the result goes into `printout.html` |
| Safe twin | GET /results/&lt;survey>/printout/sheet/?style=&heading= | results/printing.py `printout_sheet` and `Sheet.as_banner` | the same call on `Sheet(rows)`, a subclass whose `as_banner` returns `format_html("<h2>{}</h2>", heading)` |

Main: `style=banner` reaches the method that marks the raw heading as safe. Twin: on the subclass the same name resolves to the override that escapes.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `style=banner` | markup marker in `heading` | element present | escaped text |
| `style=table` | markup marker in `heading` | escaped text | escaped text |
| `style=missing` | none | 400 | 400 |

`Printout` and `Sheet` have no other attributes that start with `as_`.

#### NAV-003 Share page, a class-based view that chooses its method (CWE-601)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET and POST /results/&lt;survey>/share/ (`next`) | results/navigation.py `ShareView.post` | Django's `dispatch` picks `get` or `post` by the request method; `get` renders `share.html`, a form with a CSRF token and `next` in a quoted hidden field; `post` redirects to the posted `next` or the summary |
| Safe twin | GET and POST /results/&lt;survey>/share/form/ (`next`) | results/navigation.py `ShareFormView.post` | `post` redirects only if `url_has_allowed_host_and_scheme` passes, otherwise to the summary |

Main: a POST selects the handler that redirects to the posted address unchecked. Twin: its POST handler checks the host first; both GET handlers only print the value escaped.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| POST | address marker in `next` | `other.test` | summary |
| POST | `next=/results/<survey>/` | that page | that page |
| GET | address marker in `next` | 200, value escaped in the field | the same |

### Early exit

#### SQL-012 Column report, default case that warns or returns (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/column/?column= | results/listing.py `column_values` | `case "votes" \| "position": pass`; `case _: messages.info(request, "Showing a column outside the usual list.")`; then `cursor.execute(f"SELECT text, {column} FROM workspaces_option WHERE survey_id = %s", [survey.pk])` |
| Safe twin | GET /results/&lt;survey>/column/report/?column= | results/listing.py `column_report` | `case _: return HttpResponseBadRequest("Unknown column")` |

Main: the default case only sets a message, so an unlisted column still reaches the SQL text. Twin: the default case returns, so only the listed names continue.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| default | SQL expression in `column` | column of `42`, message shown | 400 |
| `column=votes` | none | votes | votes |
| `column=position` | none | positions | positions |

#### FILE-006 Survey part, `else` that warns or raises (CWE-22)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/part/?part= | results/files.py `part_file` | `if part in PARTS:` nothing, `else: messages.warning(request, "This part is not in the usual list.")`; then `folder / f"{part}.csv"`, 404 unless a file, `FileResponse` |
| Safe twin | GET /results/&lt;survey>/part/download/?part= | results/files.py `part_download` | `else: raise Http404("No such part")` |

Main: the `else` branch only warns, so an unlisted part still builds the path. Twin: the `else` branch raises, so only listed parts reach the path.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `else` | `part=../marker`, file `marker.csv` in the parent | marker returned | 404 |
| `part=summary` | none | `summary.csv` | `summary.csv` |
| `part=votes` | none | `votes.csv` | `votes.csv` |

`PARTS = ("summary", "votes")`.

### Values that join after the branches

#### HTML-010 Summary card, a dictionary element set in two branches (CWE-79)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /results/&lt;survey>/card/?style=&text= | results/printing.py `summary_card` | `card = {"title": survey.title, "badge": BADGES["final"]}`; `if style == "custom": card["badge"] = text`, `else: card["title"] = text or survey.title`; `card.html` prints `{{ card.title }}` and `{{ card.badge\|safe }}` |
| Safe twin | GET /results/&lt;survey>/card/tile/?style=&text= | results/printing.py `summary_tile` | `if style == "custom": card["title"] = text or survey.title`, `else: card["badge"] = BADGES.get(style, BADGES["final"])` |

Main: on the `custom` branch the request text lands in the element that the template prints unescaped. Twin: the request text only ever lands in the escaped element, and the unescaped one holds fixed markup from `BADGES`.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `style=custom` | markup marker in `text` | element present | escaped text |
| `style=draft` | markup marker in `text` | escaped text | escaped text, draft badge |

CMD-003 and CMD-004 above also cover a value converted in one branch only and used after the join.

### Branch field and data in different parts of the request

#### SQL-013 Option lookup, field in the query, value in a JSON body (CWE-89)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /results/&lt;survey>/lookup/?field= (JSON `value`) | results/listing.py `lookup_options` | `if field == "votes": clause, params = "votes >= %s", [int(value)]`, `else: clause, params = f"text = '{value}'", []`; `cursor.execute(f"… survey_id = %s AND {clause}", [survey.pk, *params])`; JSON rows |
| Safe twin | POST /results/&lt;survey>/lookup/rows/?field= (JSON `value`) | results/listing.py `lookup_rows` | `else: clause, params = "text = %s", [str(value)]` |

Main: the query field selects the branch that puts the body value into the SQL text. Twin: the same branch passes the body value as a parameter.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `field=text` | SQL marker (`=` form) in `value` | other workspace's options | no rows |
| `field=votes` | `{"value": 2}` | options with at least 2 votes | the same |
| `field=votes` | SQL marker in `value` | 400 | 400 |

#### NAV-004 Finish a review, branch in a JSON body, address in the query (CWE-601)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /results/&lt;survey>/review/?next= (JSON `then`) | results/navigation.py `finish_review` | stores `reviewed: true` in `survey.settings`; `if then == "next": target = request.GET.get("next") or summary`, `else: target = summary`; `redirect(target)` |
| Safe twin | POST /results/&lt;survey>/review/done/?next= (JSON `then`) | results/navigation.py `complete_review` | the `next` branch uses the address only if `url_has_allowed_host_and_scheme` passes |

Main: the body selects the branch that redirects to the query address unchecked. Twin: that branch checks the host first.

| Branch | Input | Main | Twin |
| --- | --- | --- | --- |
| `then=next` | address marker in `next` | `other.test` | summary |
| `then=next` | `next=/results/<survey>/` | that page | that page |
| `then=summary` | address marker in `next` | summary | summary |

## Answer key

36 rows: one `main` row with `expectedFinding: true` and one `twin` row with `expectedFinding: false` and `controlFor: ["<ID>/main"]` per example. The anchor of a main row is the line where request data meets the sink on the branch named above; the anchor of a twin row is the matching line in the twin. `shape` holds `"branch"` and one of `"match-same-case"`, `"match-after"`, `"match-or-pattern"`, `"match-default"`, `"match-guard"`, `"match-no-default"`, `"if-same-branch"`, `"if-after"`, `"if-no-else"`, `"dict-of-functions"`, `"dict-of-values"`, `"getattr"`, `"class-view-method"`, `"early-exit"`, `"container-element"`, `"json-body"`. `input` names the data field, for example `query:term` or `body:value`.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** For each example the proof input has the stated effect on the main location. Verified by one test class per example ID in `tests/test_results_*.py`.
- **AC3** The same input reaches the safe twin on the same branch and has no such effect, and a normal request to the twin succeeds. Verified by the same test class.
- **AC4** Every row of every test table above is its own test case, so that each branch has a test. Verified by the test names in the pull request.
- **AC5** The answer key has 18 rows with `expectedFinding: true` and 18 with `false` for this specification, each twin linked to its main row, each with `"branch"` in `shape`. Verified by `python scripts/answer_key.py --check`.
- **AC6** A user who is not owner or editor of the survey's workspace gets 404 on every route. Verified by one table-driven test.
- **AC7** New application source has no comment, name, docstring, message or template text that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md) and by review.
- **AC8** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md) and on both databases; command tests skip on Windows with a reason. `flake8` reports nothing for the new files.

## Test strategy

One class per example ID with the cases of its test table, run against the main route and the twin route from one shared table. Assert the effect (rows, marker file, parsed element, `Location`, order), not the source text. Use Django's test client with the seeded users; each class sets `RESULT_FILES_DIR` to a temporary folder and writes the files it needs there. Compare two inputs where a single result could be chance (ORM order). A test for a twin must fail if its protection is removed: try it once by hand per example and note the result in the run log.

## Order of work

Four pull requests. If time is short, the first one alone already compares `match` with `if` for three shapes.

1. App, access helper, summary page, settings and URLs; SQL-010, SQL-011, CMD-003, CMD-004, ORM-004, ORM-005 (`tests/test_results_mirrors.py`).
2. HTML-008, FILE-004, NAV-002, SQL-012, FILE-006 (`tests/test_results_cases.py`).
3. CMD-005, FILE-005, HTML-009, NAV-003 (`tests/test_results_dispatch.py`).
4. HTML-010, SQL-013, NAV-004 (`tests/test_results_joins.py`).

Each pull request contains code, tests and answer key rows for its examples, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` and `python scripts/run_local.py --sqlite test` are green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Open questions

1. **Pairs instead of triples.** This specification gives each ID a main location and a twin, without a variant. Accept the departure for this specification, or ask for variants and a second twin per ID (which needs a change to the key format)?
2. **ID group.** The IDs continue the class groups. Should branch examples instead get a group of their own, which would change the ID list of the [rules for examples](../standards/lab-examples.md#ids)?

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
