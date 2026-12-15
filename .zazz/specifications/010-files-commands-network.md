# 010 File, command, network and data examples

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-files-network`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/010-files-commands-network-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

A library for report files, attachments, saved views and survey imports, plus webhooks and link previews. The examples cover commands, code, paths, uploads, outgoing requests, redirects, unsafe formats and patterns.

13 examples: each has a main location, a variant in another style and a safe twin.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `library/` (new app) | New | modules named below, migration, templates |
| `integrations/` (new app) | New | webhooks, regions, preview receiver, migration |
| `accounts/navigation.py` | New | NAV-001 |
| `requirements-common.txt` | Modified | `requests`, `PyYAML`, `lxml` |
| `vuln_django/settings.py`, `vuln_django/urls.py` | Modified | apps, routes, `REPORT_DIR`, `MEDIA_ROOT` |
| `tests/test_library_*.py`, `tests/test_network.py` | New | proofs |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for every location below |

Out of scope:

- A real external service of any kind.
- Changes to `polls/`, to other example groups, or to the rules for examples.

## Decisions

- **Routes and names are part of this contract.** They are unique across all specifications and say nothing about the flaw. Other helper names are free if they stay neutral.
- **The twin uses the same feature as the main example.** A reader or tool must look at the data flow to tell them apart.
- **Folders come from settings,** so that tests use a temporary folder and nothing outside it is read or written.
- **Network proofs use a server on 127.0.0.1** that the test starts. Host names ending in `.test` are only compared, never contacted.
- **Commands are `tar`, `grep` and `printf`,** present on macOS and in the Docker image. On Windows these tests are skipped.

## Data model

- `Attachment(survey, uploaded_by, file, original_name)` and `StoredView(owner, name, state)`.
- `Webhook(workspace, url)` and `LinkPreview(comment, url, title)`.
- `ShareCode(value)` with the validator of TEXT-001.

## Examples

### CMD-001 Pack report files (CWE-78)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /library/archives/ (`name`) | library/archives.py `pack_archive` | `subprocess.run(f"tar -cf {name}.tar reports", shell=True, cwd=…)` |
| Variant | POST /library/archives/batch/ (`names`) | library/tools.py `run_line` | helper calls `os.system(" ".join(parts))`; the view builds `parts` in a loop |
| Safe twin | POST /library/archives/named/ (`name`) | library/archives.py `pack_named_archive` | argument list without a shell, name checked with `fullmatch(r"[a-z0-9][a-z0-9_-]{0,39}")` |

Proof: `x; printf polls-marker > marker.txt #` creates the marker in the test's temporary folder in main and variant, not in the twin.

### CMD-002 Search in uploaded text (CWE-88)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /library/search/?term= | library/search.py `search_files` | `["grep", "-r", term, directory]`: no shell, but the term can be an option |
| Variant | GET /library/search/options/?options= | library/search.py `search_with_options` | `["grep", *shlex.split(options), directory]` |
| Safe twin | GET /library/search/plain/?term= | library/search.py `search_plain` | `["grep", "-rF", "-e", term, "--", directory]` |

Proof: `term=--help` prints the help text in main and variant, finds nothing in the twin.

### CODE-001 Score formula (CWE-95)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /library/score/?formula= | library/scoring.py `score` | `eval(formula, {"votes": votes})` |
| Variant | GET /library/score/method/?name= | library/scoring.py `score_by_name` | `getattr(importlib.import_module(module), name)()` from the request (CWE-470) |
| Safe twin | GET /library/score/preset/?name= | library/scoring.py `score_preset` | function looked up in a fixed dict |

Proof: `formula=6*7` gives 42 in main; the twin answers 400 for unknown names.

### FILE-001 Download a report (CWE-22)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /library/files/?name= | library/files.py `download_file` | `open(os.path.join(REPORT_DIR, name), "rb")` |
| Variant | GET /library/files/short/?name= | library/files.py `download_short` | `REPORT_DIR / name.replace("../", "")`, which `....//` passes |
| Safe twin | GET /library/files/inside/?name= | library/files.py `download_inside` | `resolve()` and `is_relative_to(REPORT_DIR)` |

Proof: a marker file next to the test's report folder is readable in main and variant; 404 in the twin.

### FILE-002 Write a file (CWE-22)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /library/uploads/named/ (`file`, `name`) | library/uploads.py `save_named` | writes to the posted `name`; the uploaded file's own name would be cleaned by Django |
| Variant | POST /library/uploads/bundle/ (zip) | library/bundles.py `unpack_bundle` | loop opens `directory / member.filename` for every member |
| Safe twin | POST /library/uploads/pack/ (zip) | library/bundles.py `unpack_pack` | the same loop, each resolved target must stay below the folder |

Proof: `../marker.txt` lands outside the folder in main and variant; 400 in the twin.

### FILE-003 Show an attachment (CWE-434)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /library/attachments/ then GET /library/attachments/&lt;id>/ | library/attachments.py `show_attachment` | any type is stored and sent back inline with the guessed type |
| Variant | POST /library/pictures/ | library/forms.py `PictureForm.clean_file` | trusts the client's `content_type` |
| Safe twin | POST /library/documents/ then GET /library/documents/&lt;id>/ | library/attachments.py `send_document` | extension allowlist, server-side name, `as_attachment=True`, `nosniff` |

Proof: an uploaded `note.html` comes back as `text/html` inline in main and variant; refused in the twin.

### NET-001 Test a webhook (CWE-918)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /integrations/webhooks/test/ (`url`) | integrations/webhooks.py `test_webhook` | `requests.get(url, timeout=2)` and the body is shown |
| Variant | POST /integrations/previews/ | integrations/signals.py `fetch_preview` | `post_save` receiver calls `urlopen(instance.url)` |
| Safe twin | POST /integrations/webhooks/check/ (`url`) | integrations/webhooks.py `check_webhook` | scheme `https`, exact host from a fixed set, no redirects |

Proof: a loopback server started by the test receives the request in main and variant, not from the twin.

### NET-002 Regional service address (CWE-918)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /integrations/regions/?region= | integrations/regions.py `region_status` | `requests.get(f"http://{region}.polls.test/status")`: `host/#` in `region` changes the host |
| Variant | GET /integrations/partners/?url= | integrations/regions.py `partner_status` | checks `url.startswith("http://partner.test")`, which `http://partner.test@other` passes |
| Safe twin | GET /integrations/regions/status/?region= | integrations/regions.py `known_region_status` | full address from a fixed dict |

Proof: the loopback server receives the request in main and variant, not from the twin.

### NAV-001 Return address (CWE-601)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /accounts/leave/?next= | accounts/navigation.py `leave` | `redirect(request.GET["next"])` |
| Variant | GET /accounts/back/?next= | accounts/navigation.py `BackView.get_redirect_url` | `RedirectView` that accepts everything starting with `/`, also `//other.test` |
| Safe twin | GET /accounts/return/?next= | accounts/navigation.py `return_to` | `url_has_allowed_host_and_scheme` with a fixed host set |

Proof: `Location` names `other.test` in main and variant, `/` in the twin.

### DATA-001 Import a saved view (CWE-502)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /library/views/import/ (`data`) | library/imports.py `import_view` | `pickle.loads(base64.b64decode(data))` |
| Variant | PATCH /api/views/&lt;id>/ (`state`) | library/fields.py `StateField.from_db_value` | custom model field unpickles a text column that the API lets clients write |
| Safe twin | POST /library/views/load/ (`data`) | library/imports.py `load_view` | `json.loads` and a check of keys and types |

Proof: a pickle whose `__reduce__` calls a test function that sets a marker does so in main and variant; 400 in the twin.

### DATA-002 Import a survey from YAML (CWE-502)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /library/surveys/import/ | library/imports.py `import_survey` | `yaml.load(text, Loader=yaml.UnsafeLoader)` |
| Variant | POST /library/surveys/import/many/ | library/readers.py `READERS` | dict maps the extension to a function, `.yml` to `yaml.unsafe_load` |
| Safe twin | POST /library/surveys/read/ | library/imports.py `read_survey` | `yaml.safe_load` |

Proof: `!!python/tuple [1, 2]` becomes a tuple in main and variant; 400 in the twin.

### DATA-003 Import a survey from XML (CWE-611)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /library/surveys/xml/ | library/xml_imports.py `import_xml` | `lxml` parser with `resolve_entities=True` |
| Variant | POST /library/surveys/xml/stream/ | library/xml_imports.py `stream_xml` | `iterparse(..., load_dtd=True, resolve_entities=True)` |
| Safe twin | POST /library/surveys/xml/read/ | library/xml_imports.py `read_xml` | `XMLParser(resolve_entities=False, no_network=True, load_dtd=False)` |

Proof: an entity that points to a marker file of the test is expanded in main and variant, empty in the twin.

### TEXT-001 Pattern search (CWE-1333)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /library/patterns/?pattern= | library/patterns.py `match_titles` | `re.search(pattern, title)` with the request's pattern |
| Variant | POST /library/codes/ | library/validators.py `code_validator` | `RegexValidator(r"^([a-z]+)+$")` on a model field |
| Safe twin | GET /library/patterns/text/?pattern= | library/patterns.py `match_text` | `re.search(re.escape(pattern), title)` |

Proof: the test runs short inputs in a child process with a time limit and compares the growth.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** For each example the proof input has the stated effect on the main location and on the variant. Verified by one test class per example ID in `tests/`.
- **AC3** The same input, or the matching input for a differently named field, reaches the safe twin and has no such effect. The twin also has one normal request that succeeds. Verified by the same test class.
- **AC4** The answer key has 26 rows with `expectedFinding: true` and 13 with `false` for this specification, each twin linked to both locations. Verified by `python scripts/answer_key.py --check`.
- **AC5** New application source has no comment, name, docstring, message or template text that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md) and by review.
- **AC6** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md).
- **AC7** No test contacts an address outside the machine. Verified by a guard in the test settings that refuses other socket targets.

## Test strategy

One class per example ID with three cases: main, variant, twin. Assert the effect (rows, stored value, response part, marker), not the source text. Use Django's test client with the seeded users. A test for a twin must fail if the protection is removed: try it once by hand and note the result in the run log.

## Order of work

1. CMD-001, CMD-002, CODE-001.
2. FILE-001 to FILE-003.
3. NET-001, NET-002, NAV-001.
4. DATA-001 to DATA-003, TEXT-001.

Each pull request contains code, tests and answer key rows for its examples, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` is green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.
