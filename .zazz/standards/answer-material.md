# Answer material

The owner plans a copy of this repository for scans and repairs, in which the answers must not
appear. That copy gets its own `AGENTS.md` and standards. This page lists, by path, what reveals
answers here and must stay out of it. The rules behind it are in [vulnerable-lab.md](vulnerable-lab.md).

| Path | Why it reveals answers |
| --- | --- |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | The answer key and its generated file (specification [004](../specifications/004-answer-key.md)) |
| `scripts/answer_key.py` | Reads and checks the key |
| `.zazz/` | Specifications, the plan, these standards and the local handoff name every weakness |
| `AGENTS.md` | Its lab rules describe how the weaknesses are built |
| `CLAUDE.md`, `README.md` | Explain the lab and the dependency comparison |
| `docs/` | Includes `docs/user-guide.md` with lab and test context, `docs/scanning.md` (specification [004](../specifications/004-answer-key.md)) and `docs/exploit-lab/`, the walkthrough with the steps to reproduce each example |
| `.agents/skills/pr-review/`, `.agents/skills/pr-feedback-resolution/`, `.agents/skills/qa-testing/` | They refer to planned weaknesses and the key |
| `polls/tests.py` | The baseline smoke cases identify routes and their request fields |
| `tests/test-micro.sh` | Verifies the micro container identity and synthetic admin login |
| `tests/test_data_model.py`, `tests/test_demo_data.py` | Describe the shared data relationships, identities and seed checks |
| `tests/test_workspace_pages.py` | Exercises membership, drafts, comment visibility and session access |
| `tests/test_run_local.py` | Follows the original database link and checks its result on both backends |
| `tests/test_original_examples.py` | Proofs of the original app's key rows (specification 004) |
| `tests/test_answer_key.py` | Verifies the answer key generator, checker and catalogue rows |
| `tests/test_wording.py` | Verifies the scanner source export and checks new apps for forbidden wording |
| `tests/test_option_groups.py` | Proofs of CVE-001 on both Django lanes and its preset safe twin (specification [006](../specifications/006-cve-2025-57833.md)) |
| `tests/test_reports_ballots.py`, `tests/test_reports_surveys.py`, `tests/test_reports_open.py`, `tests/test_reports_popular.py` | Proofs of SQL-001 to SQL-004 and their safe twins (specification [005](../specifications/005-sql-and-orm.md)) |
| `tests/test_reports_ranking.py`, `tests/test_reports_tables.py`, `tests/test_reports_saved.py`, `tests/test_reports_settings.py`, `tests/test_reports_options.py` | Proofs of SQL-005 to SQL-009 and their safe twins (specification [005](../specifications/005-sql-and-orm.md)) |
| `tests/test_reports_members.py`, `tests/test_reports_people.py`, `tests/test_reports_codes.py` | Proofs of ORM-001 to ORM-003 and their safe twins (specification [005](../specifications/005-sql-and-orm.md)) |
| `tests/test_access_ballots.py`, `tests/test_access_comments.py`, `tests/test_access_removal.py` | Proofs of ACC-001 to ACC-003 and their safe twins (specification [007](../specifications/007-access-and-assignment.md)) |
| `tests/test_access_close.py`, `tests/test_access_rename.py`, `tests/test_access_move.py`, `tests/test_access_manage.py`, `tests/test_access_report.py`, `tests/test_access_voting.py` | Proofs of ACC-004 to ACC-009 and their safe twins (specification [007](../specifications/007-access-and-assignment.md)) |
| `tests/test_assignment.py` | Proofs of MASS-001 to MASS-004 and their safe twins (specification [007](../specifications/007-access-and-assignment.md)) |
| `tests/test_accounts_passcodes.py`, `tests/test_accounts_register.py`, `tests/test_accounts_tokens.py` | Proofs of AUTH-001 to AUTH-003 and their safe twins (specification [008](../specifications/008-accounts-and-logging.md)) |
| `tests/test_accounts_kiosk.py`, `tests/test_accounts_recover.py`, `tests/test_accounts_codes.py`, `tests/test_accounts_links.py`, `tests/test_accounts_confirm.py`, `tests/test_accounts_password.py` | Proofs of AUTH-004 to AUTH-009 and their safe twins (specification [008](../specifications/008-accounts-and-logging.md)) |
| `tests/test_output_html.py` | Proofs of HTML-001 to HTML-004 and their safe twins (specification [009](../specifications/009-output-and-templates.md)) |
| `tests/test_output_links.py` | Proofs of HTML-006 and its safe twin (specification [009](../specifications/009-output-and-templates.md)) |
| `tests/browser/test_page_scripts.py` | Proofs of HTML-005 and HTML-007 and their safe twins, including the browser cases (specification [009](../specifications/009-output-and-templates.md)) |
| `tests/test_output_certificates.py` | Proofs of TPL-003 and its safe twin (specification [009](../specifications/009-output-and-templates.md)) |
| `tests/test_output_exports.py` | Proofs of OUT-001 and its safe twin (specification [009](../specifications/009-output-and-templates.md)) |
| `tests/test_output_invitations.py` | Proofs of TPL-001 and its safe twin (specification [009](../specifications/009-output-and-templates.md)) |
| `tests/test_output_notices.py` | Proofs of TPL-002 and its safe twin (specification [009](../specifications/009-output-and-templates.md)) |
| `tests/test_library_archives.py`, `tests/test_library_search.py`, `tests/test_library_scoring.py` | Proofs of CMD-001, CMD-002 and CODE-001 and their safe twins (specification [010](../specifications/010-files-commands-network.md)) |
| `tests/test_library_files.py` | Proofs of FILE-001 to FILE-003 and their safe twins (specification [010](../specifications/010-files-commands-network.md)) |
| `tests/test_network.py` | Proofs of NET-001, NET-002 and NAV-001 and their safe twins (specification [010](../specifications/010-files-commands-network.md)) |
| `tests/test_library_imports.py`, `tests/test_library_patterns.py` | Proofs of DATA-001 to DATA-003 and TEXT-001 and their safe twins (specification [010](../specifications/010-files-commands-network.md)) |
| `tests/test_settings_cookies.py`, `tests/test_settings_hosts.py`, `tests/test_settings_origins.py`, `tests/test_settings_contact.py`, `tests/test_settings_keys.py` | Proofs of CONF-001 to CONF-006 and their safe twins (specification [011](../specifications/011-settings-and-exposure.md)) |
| `tests/test_exposure.py` | Proofs of INFO-001 to INFO-004 and their safe twins (specification [011](../specifications/011-settings-and-exposure.md)) |
| `tests/test_race.py` | Proof of RACE-001 and its safe twin (specification [011](../specifications/011-settings-and-exposure.md)) |
| `tests/test_preview_prices.py`, `tests/test_preview_trace.py` | Proofs of CALL-001 and CALL-002 and their safe twins (specification [013](../specifications/013-shared-callers.md)) |
| `tests/test_desk_service.py`, `tests/test_api_usage.py` | Proofs of CALL-003 to CALL-005 and their safe twins (specification [017](../specifications/017-desk-service.md)) |
| `tests/` | Every test that names or proves a weakness or a safe twin, and the wording test |
| `tests/test_results_mirrors.py` | Proofs of SQL-010, SQL-011, CMD-003, CMD-004, ORM-004 and ORM-005 and their safe twins (specification [012](../specifications/012-branch-examples.md)) |
| `tests/test_results_cases.py` | Proofs of HTML-008, FILE-004, NAV-002, SQL-012 and FILE-006 and their safe twins (specification [012](../specifications/012-branch-examples.md)) |
| `tests/test_results_dispatch.py`, `tests/test_results_joins.py` | Proofs of the branch examples still planned in specification [012](../specifications/012-branch-examples.md) |

Keep `sca/requirements.txt` available for dependency scans. It contains the original pins without expected findings.

The Git history contains the same answers, in earlier versions of these files and in commit and pull
request text. A copy therefore starts with a new history; it is never a fork or a clone of this one.

Each specification that adds a file of this kind also adds its path to this table in the same pull
request.
