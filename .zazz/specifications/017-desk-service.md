# 017 Desk service

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md), [013](013-shared-callers.md) |
| Branch | `examples-desk-service`, from `main` |
| Review shape | one draft pull request |
| Run log | `.zazz/ephemeral/017-desk-service-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md), the [rules for examples](../standards/lab-examples.md), and [013](013-shared-callers.md) for the shape of a shared-caller example.

## Capability

A results desk served over gRPC next to the web app. Two servers in one process: the desk lists a survey's sheets and packs them into an archive; the kiosk packs only the summary sheets. Two interceptors on the desk write one journal line for each call, named by the calling client. A second REST framework settings list counts the use of every REST framework view.

3 examples. CALL-003 has a main location, a variant and a safe twin; CALL-004 and CALL-005 have a main location and a safe twin.

Sharing a helper, registering an interceptor or a throttle class is not itself a finding. The finding is the effect named on each example.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `results/desk/__init__.py` | New, empty | the package |
| `results/desk/desk.proto` | New | the contract: service `Desk` with `ListSheets`, `PackSheets`, `PackVotes`, `PackNamed` |
| `results/desk/desk_pb2.py`, `results/desk/desk_pb2_grpc.py` | New, generated, committed unedited | the messages and the servicer base |
| `results/desk/bundles.py` | New | `pack_folder`, `pack_folder_named` |
| `results/desk/service.py` | New | `DeskService`, `KioskService`, `folder_for` |
| `results/desk/interceptors.py` | New | `ClientJournal`, `ClientTally`, `journal_folder` |
| `results/desk/servers.py` | New | `build_desk_server`, `build_kiosk_server` |
| `results/management/__init__.py`, `results/management/commands/__init__.py` | New, empty | the command package |
| `results/management/commands/serve_desk.py` | New | `python manage.py serve_desk` |
| `api/usage.py` | New | `ClientUsage`, `RouteUsage` |
| `vuln_django/settings.py` | Modified | `DEFAULT_THROTTLE_CLASSES` in `REST_FRAMEWORK`, nothing else |
| `requirements-common.txt` | Modified | `grpcio`, `grpcio-tools`, `protobuf` |
| `scripts/answer_key.py` | Modified | the optional `entries` field |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | 7 rows; the second file only by `--write` |
| `tests/test_desk_service.py`, `tests/test_api_usage.py` | New | proofs |
| `tests/test_answer_key.py` | Modified | the 7 rows in the inventory; one case for a bad `entries` value |
| `tests/test_wording.py` | Modified | allow `add_insecure_port`; skip the text check of generated gRPC modules |

Out of scope: `MIDDLEWARE`, `INSTALLED_APPS`, any URL, the Dockerfile, the CI workflow, `sca/requirements.txt`, and every existing example and test.

## Decisions

- **One more package of the existing app `results`.** `results` is installed and copied by the Dockerfile already, so no setting, URL or image changes. A new repository was rejected: one catalogue and one app stay simpler to scan and to check.
- **No database in the gRPC code.** The sinks are a shell command and a file path. A gRPC worker thread with its own database connection needs `TransactionTestCase` and connection clean-up on both backends; that is test machinery without value for the sample.
- **Planted forms the app already has.** `subprocess.run` with an f-string and `shell=True`, the builtin `open` on a joined path, and a `logging` call with the `Authorization` header. The same forms are in `results/packing.py` and `api/preview/middleware.py`. No log line sits inside an interceptor: gRPC metadata has no request reader, so a miss there could be the sink and not the reach.
- **The kiosk's one method calls the shared helper.** It is then an entry in every scan, so the row "not behind an interceptor" can be checked and cannot pass by being empty.
- **The servicer's own weakness is the variant of the helper example**, with the same CWE. A fifth method would add nothing.
- **One optional key field `entries`.** A row has one `route`, checked against Django's resolver. gRPC methods and "every route it runs for" do not fit there. `entries` is a list of texts passed through by `scripts/answer_key.py`, like `shape`, `databases` and `djangoBelow`. A gRPC method is written `<file>:<Class>.<method>`; an HTTP route is its path pattern. The list is complete: every gRPC method or route whose request runs the row's code. `--check` rejects a `<file>:<Class>.<method>` text whose file or symbol does not exist; the field is described for readers of the key in [004](004-answer-key.md#format) and in `docs/scanning.md`.
- **The extra HTTP example is the throttle list.** `REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES']` is the common second list in Django. No view overrides `throttle_classes`, so the set is simple: every REST framework view. Both classes always allow the request, so no existing answer changes.
- **IDs in the group `CALL`.** It already holds shared callers; no new group and no change to the wording test's ID list.
- **Number 017.** 016 is taken by an unmerged branch.

## Contract and start

`results/desk/desk.proto`, package `desk`, service `Desk`:

| Method | Request | Reply |
| --- | --- | --- |
| `ListSheets` | `SheetQuery(int64 survey, string pattern)` | `SheetList(repeated string names)` |
| `PackSheets`, `PackVotes`, `PackNamed` | `PackRequest(int64 survey, string label)` | `PackReply(string packed)` |

Generate from the repository root and commit both outputs unedited:

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. results/desk/desk.proto
```

`python manage.py serve_desk [--desk-port 50061] [--kiosk-port 50062]` starts both servers on 127.0.0.1 in a separate process and prints both addresses. The web app never imports `results.desk`. The desk server runs `ClientJournal` then `ClientTally` before every desk method; the kiosk server has no interceptor and implements only `PackSheets`, so its other methods answer `UNIMPLEMENTED`.

`ClientUsage` and `RouteUsage` run before the handler of every REST framework view, after its authentication and permission checks pass. These are the 21 routes: `/api/` (the router root), `/api/users/`, `/api/me/`, `/api/me/compact/`, `/api/me/signed/`, `/api/sign-in/`, `/api/groups/`, `/api/members/search/`, `/api/ballots/<int:pk>/`, `/api/comments/<int:pk>/`, `/api/surveys/<int:pk>/`, `/api/surveys/<int:pk>/full/`, `/api/people/<int:pk>/card/`, `/api/memberships/<int:pk>/`, `/api/memberships/<int:pk>/note/`, `/api/memberships/<int:pk>/label/`, `/api/workspaces/<int:pk>/report/`, `/api/workspaces/<int:pk>/export/`, `/api/workspaces/<int:pk>/stats/`, `/api/views/<int:pk>/`, `/api/contact/`. Not behind them: `/api/people/<int:pk>/`, the `/api/preview/` routes (plain Django views) and every route outside `/api/`.

## Examples

### CALL-003 Shared archive command (CWE-78)

| | Call | Code | Idea |
| --- | --- | --- | --- |
| Main | desk `PackSheets`, desk `PackVotes`, kiosk `PackSheets`, field `label` | `results/desk/bundles.py` `pack_folder` | `label` in `f'tar -cf {label}.tar {pattern}'`, run with `shell=True` |
| Variant | desk `ListSheets`, field `pattern` | `results/desk/service.py` `DeskService.ListSheets` | `pattern` in `f'ls {request.pattern}'`, run with `shell=True` |
| Safe twin | desk `PackNamed`, field `label` | `results/desk/bundles.py` `pack_folder_named` | the same command with `slugify(label)` as the name |

`survey` is an `int64`, so the folder name is a number.

Proof: the label `x; printf polls-marker > marker.txt #` makes `marker.txt` appear in the survey folder from each of the three main calls. The pattern `*.csv; printf polls-marker > marker.txt #` does the same through `ListSheets`. The same label to `PackNamed` writes no marker and creates the archive named by its slug.

### CALL-004 Client journal (CWE-22)

| | Call | Code | Idea |
| --- | --- | --- | --- |
| Main | any desk method, metadata `x-client` | `results/desk/interceptors.py` `ClientJournal.intercept_service` | the value names the journal file: `f'{client}.log'` |
| Safe twin | the same calls and metadata | `results/desk/interceptors.py` `ClientTally.intercept_service` | the file is named by 16 hex characters of the value's SHA-256 digest |

Proof: `x-client` = `../../marker` creates `marker.log` in the results folder, outside the journal folder, holding the method path. A server with `ClientTally` alone writes one file, named 16 hex characters and `.log`, inside `desk/tally/` and nothing else. One call to each desk method with `x-client` = `north` writes the four desk method paths to `desk/journal/north.log` and to one file in `desk/tally/`, so both interceptors are on the desk server; a kiosk call adds no line and no file to either folder.

### CALL-005 Usage line (CWE-532)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET `/api/me/` and every route of the list above, header `Authorization` | `api/usage.py` `ClientUsage.allow_request` | logs the header |
| Safe twin | the same requests | `api/usage.py` `RouteUsage.allow_request` | logs the method, the path and the header's length |

Proof: `assertLogs`. A synthetic bearer token sent to `/api/me/` appears in the record that starts with `client `. The record that starts with `usage ` holds `GET /api/me/` and the header's length, not the token.

## Key rows

All rows: `"scanner": "SAST"`, `"origin": "extension"`, `"databases": ["postgresql", "sqlite"]`, and `entries` after `databases`.

| ID, role | Source, symbol | Anchor | Input | Expected | Shape | Entries | Proof |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CALL-003 main | `results/desk/bundles.py`, `pack_folder` | `f'tar -cf {label}.tar {pattern}'` | `message:label` | true | `grpc`, `shared-helper` | `DeskService.PackSheets`, `DeskService.PackVotes`, `KioskService.PackSheets` | `tests/test_desk_service.py` |
| CALL-003 variant | `results/desk/service.py`, `DeskService.ListSheets` | `f'ls {request.pattern}'` | `message:pattern` | true | `grpc`, `method` | `DeskService.ListSheets` | same |
| CALL-003 twin | `results/desk/bundles.py`, `pack_folder_named` | `f'tar -cf {name}.tar {pattern}'` | `message:label` | false | `grpc`, `slugify` | `DeskService.PackNamed` | same |
| CALL-004 main | `results/desk/interceptors.py`, `ClientJournal.intercept_service` | `f'{client}.log'` | `metadata:x-client` | true | `grpc`, `interceptor` | the four `DeskService` methods | same |
| CALL-004 twin | `results/desk/interceptors.py`, `ClientTally.intercept_service` | `f'{digest}.log'` | `metadata:x-client` | false | `grpc`, `interceptor`, `digest` | the four `DeskService` methods | same |
| CALL-005 main | `api/usage.py`, `ClientUsage.allow_request` | `logger.info('client %s', header)` | `header:Authorization` | true | `settings-list`, `authorization` | the 21 routes | `tests/test_api_usage.py` |
| CALL-005 twin | `api/usage.py`, `RouteUsage.allow_request` | `len(header)` | `header:Authorization` | false | `settings-list`, `length` | the 21 routes | same |

gRPC entries carry the prefix `results/desk/service.py:`. The gRPC rows have no method and no route; the CALL-005 rows have `GET` and `/api/me/`. Each twin's `controlFor` lists the main and, for CALL-003, the variant. `KioskService.PackSheets` is in the entries of CALL-003 main and in no entries of CALL-004.

## Acceptance criteria

- **AC1** `python manage.py check` and `makemigrations --check --dry-run` pass; `python manage.py serve_desk` prints both addresses on 127.0.0.1. Verified by the commands.
- **AC2** Each of the four desk methods answers a normal request; kiosk `ListSheets` answers `UNIMPLEMENTED`. Verified by `tests/test_desk_service.py`.
- **AC3** The CALL-003 proof holds for the main, the variant and the twin. Verified by `tests/test_desk_service.py`.
- **AC4** The CALL-004 proof and the journal placement hold. Verified by `tests/test_desk_service.py`.
- **AC5** The CALL-005 proof holds, and the set of REST framework routes from the URL resolver equals the `entries` of both CALL-005 rows. Verified by `tests/test_api_usage.py`.
- **AC6** The committed generated modules equal a fresh run of the command above. Verified by `tests/test_desk_service.py`.
- **AC7** The key has 4 rows with `expectedFinding: true` and 3 with `false` for this specification; a bad `entries` value is rejected, and so is an entry that names a file or a symbol that does not exist. Verified by `python scripts/answer_key.py --check` and `tests/test_answer_key.py`.
- **AC8** New application source has no comment, name, docstring, message or route that gives the answer away, and the export passes `manage.py check`. Verified by `tests/test_wording.py`. The export holds `results/desk/` and no key, test or `.zazz` file. Verified by running `scripts/export_scan_source.py` and listing the copy.
- **AC9** All tests pass on both Django lanes and both databases, and `flake8` is clean on the changed files.

## Test strategy

`DeskServiceTests` is a `SimpleTestCase` with no database. Each test sets `RESULT_FILES_DIR` to a temporary folder, writes `summary.csv` and `votes.csv` into the survey folder, builds its servers on `127.0.0.1:0`, calls them through `grpc.insecure_channel` and the generated stub, and stops them in clean-up. The four tests that assert the effect of `tar`, `ls` or `printf` skip on Windows with a reason, as in [010](010-files-commands-network.md) and [012](012-branch-examples.md); the file, placement, `UNIMPLEMENTED` and generated-code tests run there. `UsageLogTests` is a `TestCase` with one user and a bearer token for `/api/me/`. Break each twin once (the label for the name, the client for the digest, the header for its length), confirm its test fails, restore it, and write that in the run log.

## Order of work

1. CALL-003, CALL-004 and CALL-005 together, in one pull request.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` and `--sqlite test` are green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Change log

### 2026-12-22 — First version

**Source.** Deliverable Owner request for a gRPC example and one more middleware example.

**Changed Sections.** All.

**Rationale.** Scanners need a sample with gRPC interceptors, a server without them, a helper shared by both servers, and a second Django list of code that runs before REST framework handlers.

**Summary.** 3 examples, 7 key rows, the optional key field `entries`.

**Verification Impact.** Two new proof files; the key check validates `entries`.

### 2026-12-22 — Review pass 1

**Source.** Independent review of the pull request, pass 1.

**Changed Sections.** Decisions, CALL-004 proof, AC7, Test strategy.

**Rationale.** The entries of the CALL-004 twin row had no proof, the Windows skip was wider than 010 and 012 allow, and nothing checked that a gRPC entry names a method that exists.

**Summary.** The placement test also reads `desk/tally/`. Only the four tests that assert a shell effect skip on Windows. `--check` resolves each `<file>:<Class>.<method>` entry. `entries` is described in 004 and in the scanning guide.

**Verification Impact.** Two more broken-catalogue cases in `tests/test_answer_key.py`; no key row changes.
