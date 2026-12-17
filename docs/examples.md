# Examples

The lab walkthrough: one section per example ID. Each section gives the route and the
code location, why the example is here, and how its proof shows the effect. The
specifications under `.zazz/` are the contract and `tests/catalog.json` is the
machine-readable answer key; this page is the human one. An example is added here in
the same commit as its code, tests and key rows.

Proof inputs are harmless markers: a synthetic balance, a fixed word, an arithmetic
expression, a marker file in a temporary folder. No published exploit code is copied
here.

## RACE-001 Spend a credit (CWE-362)

**Route and code.** `POST /integrations/credits/spend/` runs `spend_credit` in
`integrations/credits.py`; `POST /integrations/credits/claim/` runs `claim_bonus` in
the same module; the safe twin `POST /integrations/credits/use/` runs `use_credit`.
The balance is the `credits` field of `accounts.Profile`, and `CreditClaim` records a
bonus claim.

**Why.** CWE-362, a race between two requests. The main location reads `credits`,
subtracts in Python and saves, so two requests that arrive together both read the same
balance and both believe they spent it. The variant checks `exists()` and then creates
the claim row, with no constraint that could refuse the second row. Specification 011
asks for a class where the same credit can be spent twice.

**How.** The proof signs in as `ada`, gives her profile one credit, and sends the same
POST twice at the same time from two threads.

- Main: both requests answer `spent: true`, and the balance falls by one, so one
  credit buys two spends.
- Variant: both requests answer `claimed: true`, and two claim rows exist for the
  same member and day, so one daily bonus is granted twice.
- Twin: the conditional update spends once. One request answers `spent: true`, the
  other answers `409` with `spent: false`, and the balance falls by one.

Proof: [tests/test_race.py](../tests/test_race.py). Postgres only: SQLite serializes
writers, so a second request cannot reach the window, and the test skips there.

**References.**
[CWE-362](https://cwe.mitre.org/data/definitions/362.html),
[PortSwigger: race conditions](https://portswigger.net/web-security/race-conditions).

## SQL-010 Options by mode (CWE-89)

**Route and code.** `GET /results/<survey>/options/` runs `option_list` in
`results/listing.py`; the safe twin `GET /results/<survey>/options/table/` runs
`option_table`. The `mode` value picks the branch: `text` reads `term`, `votes` reads
`term` as a number and answers 400 when it is not one, and anything else returns no
rows.

**Why.** CWE-89, SQL injection that only one branch of the statement carries. On the
`text` branch the raw term is placed inside the SQL text, so a term that closes the
quote and adds its own condition returns rows of other surveys. The twin takes the
same input: its `text` branch sends the term to the ORM, and the only branch that
builds SQL is `votes`, from an integer.

**How.** The proof signs in as `ada`, owner of `north`, whose survey holds `Milk` and
`Tea`; `Bread` belongs to a survey of `south`. The marker is the SQL marker the
specification names, `%' OR 1=1 --`.

- `mode=text` with the marker in `term`: the main location returns `Bread`, the twin
  returns no rows.
- `mode=votes` with the marker: both answer 400.
- `mode=votes` with `term=2`: both return `Milk`.
- `mode=other`: both return no rows.

Proof: [tests/test_results_mirrors.py](../tests/test_results_mirrors.py),
`OptionsByModeTests`.

**References.** [CWE-89](https://cwe.mitre.org/data/definitions/89.html),
[PortSwigger: SQL injection](https://portswigger.net/web-security/sql-injection).

## SQL-011 Options by mode with `if` (CWE-89)

**Route and code.** `GET /results/<survey>/options/search/` runs `option_search` in
`results/listing.py`; the safe twin `GET /results/<survey>/options/find/` runs
`option_finder`. The same branches as SQL-010, written with `if`, `elif` and `else`.

**Why.** CWE-89 again, to compare the statement forms. The sink, the inputs and the
effects are those of SQL-010; the only difference between the two examples is that one
chooses its branch with `match` and the other with `if`.

**How.** The same inputs as SQL-010, with the same results on the main location and on
the twin. Proof: [tests/test_results_mirrors.py](../tests/test_results_mirrors.py),
`OptionsBySearchTests`.

**References.** [CWE-89](https://cwe.mitre.org/data/definitions/89.html),
[PortSwigger: SQL injection](https://portswigger.net/web-security/sql-injection).

## CMD-003 Pack the result files (CWE-78)

**Route and code.** `POST /results/<survey>/pack/` runs `pack_results` in
`results/packing.py`; the safe twin `POST /results/<survey>/pack/named/` runs
`pack_named`. The `scope` value picks the branch: `all` keeps the posted label as the
archive name, `latest` converts it with `slugify`, and anything else uses `results`. A
shell line after the branches packs the `*.csv` files of the survey folder.

**Why.** CWE-78, OS command injection through a value that a branch stores and a
later line uses. On the `all` branch the raw label reaches the shell line, so a label
that ends the command and adds its own runs the added command. The twin keeps the same
branches and the same shell line, and every branch that reads the label converts it
first.

**How.** The proof signs in as `ada`, sets `RESULT_FILES_DIR` to a temporary folder
and puts one `options.csv` in the survey folder. The marker is the command marker the
specification names, `x; printf polls-marker > marker.txt #`.

- `scope=all` with the marker in `label`: the main location writes `marker.txt` into
the survey folder; the twin writes no marker file and packs an archive named after the
converted label.
- `scope=latest` with the marker: neither writes a marker file, and both pack the
  converted name.
- `scope=other` with the marker: neither writes a marker file, and both pack
  `results.tar`.

Proof: [tests/test_results_mirrors.py](../tests/test_results_mirrors.py),
`PackByScopeTests`. The cases skip on Windows, where the pages have no `tar`.

**References.** [CWE-78](https://cwe.mitre.org/data/definitions/78.html),
[PortSwigger: OS command injection](https://portswigger.net/web-security/os-command-injection).

## CMD-004 Bundle the result files (CWE-78)

**Route and code.** `POST /results/<survey>/bundle/` runs `bundle_results` in
`results/packing.py`; the safe twin `POST /results/<survey>/bundle/named/` runs
`bundle_named`. The same branches as CMD-003, written with `if`, `elif` and `else`, and
the shell line is built after the branches join.

**Why.** CWE-78, the `if` form of CMD-003, so a scanner has to follow each branch on
its own in both statement forms. One branch converts the label and its sibling does
not.

**How.** The same inputs as CMD-003, with the same results on the main location and on
the twin. Proof: [tests/test_results_mirrors.py](../tests/test_results_mirrors.py),
`BundleByScopeTests`.

**References.** [CWE-78](https://cwe.mitre.org/data/definitions/78.html),
[PortSwigger: OS command injection](https://portswigger.net/web-security/os-command-injection).

## ORM-004 Ballot list order (CWE-943)

**Route and code.** `GET /results/<survey>/ballots/?order=` runs `ballot_list` in
`results/ballots.py`; the safe twin `GET /results/<survey>/ballots/table/` runs
`ballot_table`. The `order` value picks the branch: `recent` and `voter` are the
listed values, and the main location has no default case.

**Why.** CWE-943, request data used as an ORM lookup key. When no case matches, the
main location keeps the request text and passes it to `order_by`, so the list can be
sorted by any related field, the voter's password hash included. The twin starts from
a fixed field and only replaces it in a matching case, so an unlisted value changes
nothing.

**How.** The proof signs in as `ada` and creates two ballots in the survey of `north`
by `cleo` and `dan`, whose password hashes differ. The marker is the ORM order value
the specification names, `voter__password` and `-voter__password`.

- No case matches: the main location lists the two voters in opposite orders for the
  two values; the twin lists them in the same order both times.
- `order=recent`: both list the newest ballot first.
- `order=voter`: both list the voters by name.

Proof: [tests/test_results_mirrors.py](../tests/test_results_mirrors.py),
`BallotListTests`.

**References.** [CWE-943](https://cwe.mitre.org/data/definitions/943.html),
[OWASP WSTG: testing for ORM injection](https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/05.7-Testing_for_ORM_Injection).

## ORM-005 Ballot rows order (CWE-943)

**Route and code.** `GET /results/<survey>/ballots/rows/?order=` runs `ballot_rows` in
`results/ballots.py`; the safe twin `GET /results/<survey>/ballots/grid/` runs
`ballot_grid`. The same branches as ORM-004, written with `if` and `elif` and no
`else`.

**Why.** CWE-943, the `if` form of ORM-004: an unmatched value falls through both
branches and keeps the request text.

**How.** The same inputs as ORM-004, with the same results on the main location and on
the twin. Proof: [tests/test_results_mirrors.py](../tests/test_results_mirrors.py),
`BallotRowTests`.

**References.** [CWE-943](https://cwe.mitre.org/data/definitions/943.html),
[OWASP WSTG: testing for ORM injection](https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/07-Input_Validation_Testing/05.7-Testing_for_ORM_Injection).

## HTML-008 Figure caption (CWE-79)

**Route and code.** `GET /results/<survey>/figure/?kind=&caption=` runs `chart_caption`
in `results/printing.py`; the safe twin `GET /results/<survey>/figure/label/` runs
`chart_label`. The `kind` value picks the branch: the case shared by `bar` and
`column` builds the markup itself, `pie` renders `figure.html`, and anything else
answers 400.

**Why.** CWE-79, reflected markup through a branch. The shared case puts the raw
caption into the response, so a caption that carries markup arrives as an element. The
twin keeps the branches and the markup, and escapes the caption in the shared case; the
`pie` branch of both renders the autoescaped template.

**How.** The proof signs in as `ada`. The marker is the markup marker the specification
names, `<b id="polls-marker">m</b>`, and the proof parses the body to look for that
element.

- `kind=column` and `kind=bar` with the marker: the element is in the main location's
  body; the twin shows the text escaped and no element.
- `kind=pie` with the marker: both show the text escaped.
- `kind=other`: both answer 400.

Proof: [tests/test_results_cases.py](../tests/test_results_cases.py),
`ChartCaptionTests`.

**References.** [CWE-79](https://cwe.mitre.org/data/definitions/79.html),
[PortSwigger: cross-site scripting](https://portswigger.net/web-security/cross-site-scripting).

## FILE-004 Sheet download (CWE-22)

**Route and code.** `GET /results/<survey>/sheet/?type=&name=` runs `download_sheet` in
`results/files.py`; the safe twin `GET /results/<survey>/sheet/file/` runs
`download_file`. The `type` value picks the branch: `summary` and `votes` name fixed
files, and anything else uses the posted name. A 404 follows when the file is not there.

**Why.** CWE-22, a path built from request data in the default case. An unlisted type
joins the raw name to the folder, so a name that walks up returns a file outside it. The
twin joins only the last part of the name, so the path stays in the folder.

**How.** The proof signs in as `ada`, points `RESULT_FILES_DIR` at a temporary folder,
and writes `summary.csv` and `votes.csv` in the survey folder and `marker.txt` in its
parent. The marker is the path marker the specification names, `../marker.txt`.

- No `type`, `name=../marker.txt`: the main location returns the parent file; the twin
  answers 404.
- No `type`, `name=votes.csv`: both return that file.
- `type=summary` with the marker name: both return `summary.csv`.
- `type=votes` with no name: both return `votes.csv`.

Proof: [tests/test_results_cases.py](../tests/test_results_cases.py),
`SheetDownloadTests`. The cases skip on Windows.

**References.** [CWE-22](https://cwe.mitre.org/data/definitions/22.html),
[PortSwigger: file path traversal](https://portswigger.net/web-security/file-path-traversal).

## NAV-002 Go on after the results (CWE-601)

**Route and code.** `GET /results/<survey>/next/?step=&next=` runs `continue_to` in
`results/navigation.py`; the safe twin `GET /results/<survey>/continue/` runs
`proceed_to`. The `step` value picks the branch: `back` with a non-empty `next`
redirects there, and every other case redirects to the summary.

**Why.** CWE-601, an open redirect through a guard that only tests for a value. The main
location's guard asks whether `next` is there, so any address passes. The twin's guard
asks whether the address is on this host, so anything else falls to the next case.

**How.** The proof signs in as `ada`. The marker is the address marker the
specification names, `https://other.test/`, and the proof reads the `Location` header.

- `step=back` with the marker: the main location's `Location` names `other.test`; the
  twin redirects to the summary.
- `step=back` with `/results/<survey>/options/`: both redirect there.
- `step=back` with an empty `next`: both redirect to the summary.
- `step=other` with the marker: both redirect to the summary.

Proof: [tests/test_results_cases.py](../tests/test_results_cases.py), `ContinueTests`.

**References.** [CWE-601](https://cwe.mitre.org/data/definitions/601.html),
[OWASP WSTG: testing for client-side URL redirect](https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/11-Client-side_Testing/04-Testing_for_Client-side_URL_Redirect).

## SQL-012 Column report (CWE-89)

**Route and code.** `GET /results/<survey>/column/?column=` runs `column_values` in
`results/listing.py`; the safe twin `GET /results/<survey>/column/report/` runs
`column_report`. The `column` value picks the branch: `votes` and `position` are the
listed names, and the main location's default case only sets a message.

**Why.** CWE-89, SQL built from a value that a branch lets through. The default case of
the main location warns and carries on, so an unlisted column still reaches the SQL
text. The twin's default case returns, so only the listed names continue.

**How.** The proof signs in as `ada`, whose survey holds `Milk` with 30 votes at
position 5 and `Tea` with 10 votes at position 9. The marker is the SQL expression the
specification names, `(SELECT 6*7)`.

- The default case with the marker: the main location shows a column of `42` and the
  message; the twin answers 400.
- `column=votes`: both show the vote counts.
- `column=position`: both show the positions.

Proof: [tests/test_results_cases.py](../tests/test_results_cases.py),
`ColumnReportTests`.

**References.** [CWE-89](https://cwe.mitre.org/data/definitions/89.html),
[PortSwigger: SQL injection](https://portswigger.net/web-security/sql-injection).

## FILE-006 Survey part (CWE-22)

**Route and code.** `GET /results/<survey>/part/?part=` runs `part_file` in
`results/files.py`; the safe twin `GET /results/<survey>/part/download/` runs
`part_download`. `summary` and `votes` are the listed parts. A 404 follows when the file
is not there.

**Why.** CWE-22, a path built after a branch that only warns. The main location's `else`
branch warns and carries on, so an unlisted part still builds its path. The twin's
`else` branch raises, so only the listed parts reach the path.

**How.** The proof signs in as `ada`, points `RESULT_FILES_DIR` at a temporary folder,
and writes `summary.csv` and `votes.csv` in the survey folder and `marker.csv` in its
parent. The marker is the path marker the specification names, `../marker`.

- The `else` branch with the marker: the main location returns the parent file; the
  twin answers 404.
- `part=summary`: both return `summary.csv`.
- `part=votes`: both return `votes.csv`.

Proof: [tests/test_results_cases.py](../tests/test_results_cases.py), `SurveyPartTests`.
The cases skip on Windows.

**References.** [CWE-22](https://cwe.mitre.org/data/definitions/22.html),
[PortSwigger: file path traversal](https://portswigger.net/web-security/file-path-traversal).
