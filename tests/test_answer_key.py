import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'answer_key.py'
CATALOG = ROOT / 'tests' / 'catalog.json'
GENERATED = ROOT / 'tests' / 'expected-scanner-findings.json'


def sample_catalog():
    return [
        {
            'id': 'SQL-001',
            'role': 'main',
            'class': 'sql-injection',
            'cwe': 'CWE-89',
            'source': 'polls/views.py',
            'symbol': 'sql_injector',
            'anchor': 'cursor.execute(prepared_sql)',
            'method': 'GET',
            'route': '/polls/sql/',
            'input': 'query:sql',
            'expectedFinding': True,
            'scanner': 'SAST',
            'origin': 'extension',
            'shape': ['cursor'],
            'databases': ['postgresql', 'sqlite'],
            'proof': 'tests/test_original_examples.py',
        },
        {
            'id': 'SQL-001',
            'role': 'twin',
            'controlFor': ['SQL-001/main'],
            'class': 'sql-injection',
            'cwe': 'CWE-89',
            'source': 'polls/views.py',
            'symbol': 'IndexView.get_queryset',
            'anchor': 'Question.objects.filter(pub_date__lte=timezone.now())',
            'method': 'GET',
            'route': '/polls/',
            'input': None,
            'expectedFinding': False,
            'scanner': 'SAST',
            'origin': 'extension',
            'shape': ['orm'],
            'databases': ['postgresql', 'sqlite'],
            'proof': 'tests/test_original_examples.py',
        },
    ]


class AnswerKeyTests(SimpleTestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_write_is_stable_across_runs_and_input_order(self):
        # AC1
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            catalog_path = base / 'catalog.json'
            output_path = base / 'expected.json'

            entries = sample_catalog()
            catalog_path.write_text(json.dumps(entries, indent=2) + '\n')

            first = self.run_cli(
                '--write', '--catalog', str(catalog_path),
                '--output', str(output_path),
            )
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            first_bytes = output_path.read_bytes()

            second = self.run_cli(
                '--write', '--catalog', str(catalog_path),
                '--output', str(output_path),
            )
            self.assertEqual(
                second.returncode, 0, second.stdout + second.stderr,
            )
            self.assertEqual(first_bytes, output_path.read_bytes())

            catalog_path.write_text(
                json.dumps(list(reversed(entries)), indent=2) + '\n',
            )
            reordered = self.run_cli(
                '--write', '--catalog', str(catalog_path),
                '--output', str(output_path),
            )
            self.assertEqual(
                reordered.returncode, 0, reordered.stdout + reordered.stderr,
            )
            self.assertEqual(first_bytes, output_path.read_bytes())

            check = self.run_cli(
                '--check', '--catalog', str(catalog_path),
                '--output', str(output_path),
            )
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_check_rejects_broken_catalogues(self):
        # AC2
        def mutate_missing_file(rows):
            rows[0]['source'] = 'polls/does_not_exist.py'

        def mutate_missing_symbol(rows):
            rows[0]['symbol'] = 'no_such_function'

        def mutate_anchor_zero(rows):
            rows[0]['anchor'] = 'this_code_never_appears_here'

        def mutate_anchor_multiple(rows):
            rows[0]['anchor'] = 'sql'

        def mutate_anchor_same_line_duplicate(rows):
            rows[0]['source'] = 'accounts/middleware.py'
            rows[0]['symbol'] = 'RequestLoggingMiddleware.__call__'
            rows[0]['anchor'] = "'/'"

        def mutate_null_source(rows):
            rows[0]['source'] = None

        def mutate_null_control_for(rows):
            rows[1]['controlFor'] = None

        def mutate_non_object_entry(rows):
            rows.append(None)

        def mutate_duplicate_id_role(rows):
            rows.append(copy.deepcopy(rows[0]))

        def mutate_twin_without_control_for(rows):
            del rows[1]['controlFor']

        def mutate_twin_wrong_cwe(rows):
            rows[1]['cwe'] = 'CWE-79'

        def mutate_twin_missing_target(rows):
            rows[1]['controlFor'] = ['SQL-999/main']

        def mutate_main_without_twin(rows):
            del rows[1]

        def mutate_bad_route(rows):
            rows[0]['route'] = '/no-such-route/nowhere/'

        def mutate_missing_proof(rows):
            rows[0]['proof'] = 'tests/test_missing_proof.py'

        def mutate_bad_entries(rows):
            rows[0]['entries'] = ['polls/views.py:sql_injector', '']

        def mutate_entry_without_symbol(rows):
            rows[0]['entries'] = ['polls/views.py:sql_injector.absent']

        def mutate_entry_without_file(rows):
            rows[0]['entries'] = ['polls/absent.py:sql_injector']

        def mutate_bad_sca_pin(rows):
            rows.append({
                'id': 'ORIG-999',
                'role': 'main',
                'class': 'vulnerable-dependency',
                'cwe': 'CWE-1395',
                'source': 'sca/requirements.txt',
                'package': 'urllib3',
                'version': '9.9.9',
                'cve': 'CVE-2023-43804',
                'method': None,
                'route': None,
                'input': None,
                'expectedFinding': True,
                'scanner': 'SCA',
                'origin': 'upstream',
                'shape': ['requirements-pin'],
                'proof': None,
            })

        cases = (
            ('missing file', mutate_missing_file, False, 'source'),
            ('missing symbol', mutate_missing_symbol, False, 'symbol'),
            ('anchor zero times', mutate_anchor_zero, False, 'anchor'),
            ('anchor multiple times', mutate_anchor_multiple, False, 'anchor'),
            ('anchor duplicated on same line',
             mutate_anchor_same_line_duplicate, False, '2 times'),
            ('null source', mutate_null_source, False, 'source'),
            ('null controlFor', mutate_null_control_for, False, 'controlFor'),
            ('non-object entry', mutate_non_object_entry, False, 'object'),
            ('duplicate id and role', mutate_duplicate_id_role, False,
             'duplicate'),
            ('twin without controlFor', mutate_twin_without_control_for, False,
             'controlFor'),
            ('twin CWE mismatch', mutate_twin_wrong_cwe, False, 'CWE'),
            ('twin missing target', mutate_twin_missing_target, False,
             'controlFor'),
            ('main without twin', mutate_main_without_twin, False, 'twin'),
            ('unresolvable route', mutate_bad_route, False, 'route'),
            ('missing proof file', mutate_missing_proof, False, 'proof'),
            ('bad entries', mutate_bad_entries, False,
             'entries must be a list of texts'),
            ('entry without symbol', mutate_entry_without_symbol, False,
             'names no symbol in views.py'),
            ('entry without file', mutate_entry_without_file, False,
             'is neither a route nor'),
            ('missing SCA pin', mutate_bad_sca_pin, False, 'urllib3==9.9.9'),
            ('out-of-date generated file', lambda _rows: None, True,
             'out of date'),
        )

        for label, mutate, tamper_output, expected_text in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as td:
                base = Path(td)
                catalog_path = base / 'catalog.json'
                output_path = base / 'expected.json'

                baseline = sample_catalog()
                catalog_path.write_text(json.dumps(baseline, indent=2) + '\n')
                wrote = self.run_cli(
                    '--write', '--catalog', str(catalog_path),
                    '--output', str(output_path),
                )
                self.assertEqual(wrote.returncode, 0, wrote.stderr)

                broken = sample_catalog()
                mutate(broken)
                catalog_path.write_text(json.dumps(broken, indent=2) + '\n')
                if tamper_output:
                    output_path.write_text('{"sources": []}\n')

                result = self.run_cli(
                    '--check', '--catalog', str(catalog_path),
                    '--output', str(output_path),
                )
                self.assertNotEqual(result.returncode, 0, label)
                combined = (result.stdout + result.stderr).lower()
                self.assertNotIn('traceback', combined, combined)
                self.assertIn(expected_text.lower(), combined, combined)

    def test_repository_catalog_and_generated_key_match_source(self):
        # AC3
        result = self.run_cli('--check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        data = json.loads(GENERATED.read_text())
        self.assertEqual(data['generatedFrom'], 'tests/catalog.json')
        self.assertIn('expectedFinding: false', data['scopeNote'])
        self.assertIn('outside listed locations', data['scopeNote'])

        rows = data['sources']
        actual_inventory = [
            (
                row['id'],
                row['role'],
                row['cwe'],
                row['source'],
                row.get('symbol') if row['scanner'] == 'SAST'
                else row.get('package'),
            )
            for row in rows
        ]
        expected_inventory = [
            ('ACC-001', 'main', 'CWE-639', 'workspaces/ballots.py',
             'ballot_detail'),
            ('ACC-001', 'variant', 'CWE-639', 'api/ballots.py',
             'BallotDetail'),
            ('ACC-001', 'twin', 'CWE-639', 'workspaces/ballots.py',
             'own_ballot_detail'),
            ('ACC-002', 'main', 'CWE-639', 'discussion/views.py',
             'CommentEdit'),
            ('ACC-002', 'variant', 'CWE-639', 'api/comments.py',
             'CommentViewSet.get_object'),
            ('ACC-002', 'twin', 'CWE-639', 'discussion/views.py',
             'CommentRevise'),
            ('ACC-003', 'main', 'CWE-639', 'discussion/views.py',
             'CommentDelete'),
            ('ACC-003', 'variant', 'CWE-639', 'discussion/bulk.py',
             'clear_comments'),
            ('ACC-003', 'twin', 'CWE-639', 'discussion/bulk.py',
             'tidy_comments'),
            ('ACC-004', 'main', 'CWE-862', 'workspaces/surveys.py',
             'close_survey'),
            ('ACC-004', 'variant', 'CWE-862', 'workspaces/surveys.py',
             'SurveyArchive'),
            ('ACC-004', 'twin', 'CWE-862', 'workspaces/surveys.py',
             'SurveyReopen'),
            ('ACC-005', 'main', 'CWE-863', 'workspaces/decorators.py',
             'any_owner'),
            ('ACC-005', 'variant', 'CWE-863', 'workspaces/members.py',
             'add_member'),
            ('ACC-005', 'twin', 'CWE-863', 'workspaces/decorators.py',
             'owner_of'),
            ('ACC-006', 'main', 'CWE-639', 'workspaces/forms.py',
             'MoveSurveyForm'),
            ('ACC-006', 'variant', 'CWE-639', 'api/serializers.py',
             'SurveyMoveSerializer'),
            ('ACC-006', 'twin', 'CWE-639', 'workspaces/forms.py',
             'TransferSurveyForm'),
            ('ACC-007', 'main', 'CWE-862', 'workspaces/middleware.py',
             'ManageAreaMiddleware'),
            ('ACC-007', 'variant', 'CWE-862', 'workspaces/manage.py',
             'purge_ballots'),
            ('ACC-007', 'twin', 'CWE-862', 'workspaces/manage.py',
             'summary'),
            ('ACC-008', 'main', 'CWE-639', 'api/workspaces.py',
             'WorkspaceReport.get_object'),
            ('ACC-008', 'variant', 'CWE-639', 'api/workspaces.py',
             'WorkspaceExport'),
            ('ACC-008', 'twin', 'CWE-639', 'api/workspaces.py',
             'WorkspaceStats.get_object'),
            ('ACC-009', 'main', 'CWE-639', 'workspaces/voting.py',
             'cast_ballot'),
            ('ACC-009', 'variant', 'CWE-639', 'workspaces/voting.py',
             'moderate'),
            ('ACC-009', 'twin', 'CWE-639', 'workspaces/voting.py',
             'respond'),
            ('ACC-009-COOKIE', 'variant', 'CWE-565', 'workspaces/voting.py',
             'moderate'),
            ('AUTH-001', 'main', 'CWE-916', 'accounts/passcodes.py',
             'store_passcode'),
            ('AUTH-001', 'variant', 'CWE-916', 'accounts/passcodes.py',
             'store_kiosk_passcode'),
            ('AUTH-001', 'twin', 'CWE-916', 'accounts/passcodes.py',
             'store_desk_passcode'),
            ('AUTH-002', 'main', 'CWE-256', 'accounts/views.py',
             'register'),
            ('AUTH-002', 'variant', 'CWE-256', 'api/serializers.py',
             'UserCreateSerializer'),
            ('AUTH-002', 'twin', 'CWE-256', 'accounts/views.py', 'join'),
            ('AUTH-003', 'main', 'CWE-208', 'accounts/tokens.py',
             'token_matches'),
            ('AUTH-003', 'variant', 'CWE-208', 'accounts/tokens.py',
             'digest_matches'),
            ('AUTH-003', 'twin', 'CWE-208', 'accounts/tokens.py',
             'token_verified'),
            ('AUTH-004', 'main', 'CWE-204', 'accounts/kiosk.py',
             'kiosk_sign_in'),
            ('AUTH-004', 'variant', 'CWE-204', 'api/sessions.py',
             'SignInView'),
            ('AUTH-004', 'twin', 'CWE-204', 'accounts/kiosk.py',
             'desk_sign_in'),
            ('AUTH-005', 'main', 'CWE-204', 'accounts/recovery.py',
             'request_recovery'),
            ('AUTH-005', 'variant', 'CWE-204', 'accounts/views.py',
             'name_available'),
            ('AUTH-005', 'twin', 'CWE-204', 'accounts/recovery.py',
             'start_recovery'),
            ('AUTH-006', 'main', 'CWE-330', 'accounts/codes.py',
             'new_code'),
            ('AUTH-006', 'variant', 'CWE-330', 'accounts/codes.py',
             'link_code'),
            ('AUTH-006', 'twin', 'CWE-330', 'accounts/codes.py',
             'fresh_code'),
            ('AUTH-007', 'main', 'CWE-640', 'accounts/recovery.py',
             'mail_link'),
            ('AUTH-007', 'variant', 'CWE-640', 'accounts/links.py',
             'public_origin'),
            ('AUTH-007', 'twin', 'CWE-640', 'accounts/links.py',
             'site_link'),
            ('AUTH-008', 'main', 'CWE-613', 'accounts/recovery.py',
             'confirm_recovery'),
            ('AUTH-008', 'variant', 'CWE-613', 'accounts/recovery.py',
             'finish_recovery'),
            ('AUTH-008', 'twin', 'CWE-613', 'accounts/recovery.py',
             'complete_recovery'),
            ('AUTH-009', 'main', 'CWE-640', 'accounts/recovery.py',
             'set_password_for'),
            ('AUTH-009', 'variant', 'CWE-640', 'accounts/recovery.py',
             'step_two'),
            ('AUTH-009', 'twin', 'CWE-640', 'accounts/recovery.py',
             'set_own_password'),
            ('AUTH-010', 'main', 'CWE-384', 'accounts/guest.py',
             'guest_sign_in'),
            ('AUTH-010', 'variant', 'CWE-384', 'accounts/guest.py',
             'continue_session'),
            ('AUTH-010', 'twin', 'CWE-384', 'accounts/guest.py',
             'visitor_sign_in'),
            ('AUTH-011', 'main', 'CWE-307', 'accounts/pins.py',
             'pin_sign_in'),
            ('AUTH-011', 'variant', 'CWE-307', 'accounts/pins.py',
             'counted_sign_in'),
            ('AUTH-011', 'twin', 'CWE-307', 'accounts/pins.py',
             'limited_sign_in'),
            ('AUTH-012', 'main', 'CWE-345', 'api/authentication.py',
             'PlainTokenAuthentication'),
            ('AUTH-012', 'variant', 'CWE-345', 'api/authentication.py',
             'CompactTokenAuthentication'),
            ('AUTH-012', 'twin', 'CWE-345', 'api/authentication.py',
             'SignedTokenAuthentication'),
            ('CALL-001', 'main', 'CWE-89', 'api/preview/pricing.py',
             'PricingService.quote_line'),
            ('CALL-001', 'variant', 'CWE-89', 'api/preview/pricing.py',
             'PricingService.quote_line'),
            ('CALL-001', 'twin', 'CWE-89', 'api/preview/pricing.py',
             'PricingService.quote_listed'),
            ('CALL-002', 'main', 'CWE-532', 'api/preview/middleware.py',
             'PreviewTrace.__call__'),
            ('CALL-002', 'variant', 'CWE-532', 'api/preview/middleware.py',
             'attach_store_context.apply_store_context'),
            ('CALL-002', 'twin', 'CWE-532', 'api/preview/middleware.py',
             'PreviewTrace.__call__'),
            ('CALL-003', 'main', 'CWE-78', 'results/desk/bundles.py',
             'pack_folder'),
            ('CALL-003', 'variant', 'CWE-78', 'results/desk/service.py',
             'DeskService.ListSheets'),
            ('CALL-003', 'twin', 'CWE-78', 'results/desk/bundles.py',
             'pack_folder_named'),
            ('CALL-004', 'main', 'CWE-22', 'results/desk/interceptors.py',
             'ClientJournal.intercept_service'),
            ('CALL-004', 'twin', 'CWE-22', 'results/desk/interceptors.py',
             'ClientTally.intercept_service'),
            ('CALL-005', 'main', 'CWE-532', 'api/usage.py',
             'ClientUsage.allow_request'),
            ('CALL-005', 'twin', 'CWE-532', 'api/usage.py',
             'RouteUsage.allow_request'),
            ('CMD-001', 'main', 'CWE-78', 'library/archives.py',
             'pack_archive'),
            ('CMD-001', 'variant', 'CWE-78', 'library/tools.py',
             'run_line'),
            ('CMD-001', 'twin', 'CWE-78', 'library/archives.py',
             'pack_named_archive'),
            ('CMD-002', 'main', 'CWE-88', 'library/search.py',
             'search_files'),
            ('CMD-002', 'variant', 'CWE-88', 'library/search.py',
             'search_with_options'),
            ('CMD-002', 'twin', 'CWE-88', 'library/search.py',
             'search_plain'),
            ('CMD-003', 'main', 'CWE-78', 'results/packing.py',
             'pack_results'),
            ('CMD-003', 'twin', 'CWE-78', 'results/packing.py',
             'pack_named'),
            ('CMD-004', 'main', 'CWE-78', 'results/packing.py',
             'bundle_results'),
            ('CMD-004', 'twin', 'CWE-78', 'results/packing.py',
             'bundle_named'),
            ('CMD-005', 'main', 'CWE-78', 'results/exports.py',
             'write_text'),
            ('CMD-005', 'twin', 'CWE-78', 'results/exports.py',
             'write_note'),
            ('CODE-001', 'main', 'CWE-95', 'library/scoring.py', 'score'),
            ('CODE-001', 'variant', 'CWE-95', 'library/scoring.py',
             'score_by_name'),
            ('CODE-001', 'twin', 'CWE-95', 'library/scoring.py',
             'score_preset'),
            ('CONF-001', 'main', 'CWE-1004', 'integrations/cookies.py',
             'remember_key'),
            ('CONF-001', 'variant', 'CWE-1004', 'integrations/cookies.py',
             'keep_key'),
            ('CONF-001', 'twin', 'CWE-1004', 'integrations/cookies.py',
             'store_key'),
            ('CONF-002', 'main', 'CWE-489', 'vuln_django/settings_hosted.py',
             None),
            ('CONF-002', 'variant', 'CWE-489',
             'vuln_django/settings_partner.py', None),
            ('CONF-002', 'twin', 'CWE-489',
             'vuln_django/settings_regional.py', None),
            ('CONF-003', 'main', 'CWE-942', 'integrations/middleware.py',
             'FeedOriginMiddleware.__call__'),
            ('CONF-003', 'variant', 'CWE-942', 'integrations/origins.py',
             'allow_partner'),
            ('CONF-003', 'twin', 'CWE-942', 'integrations/origins.py',
             'allow_known'),
            ('CONF-004', 'main', 'CWE-352', 'integrations/contact.py',
             'change_contact'),
            ('CONF-004', 'variant', 'CWE-352', 'api/authentication.py',
             'PanelSessionAuthentication.enforce_csrf'),
            ('CONF-004', 'twin', 'CWE-352', 'integrations/hooks.py',
             'receive_hook'),
            ('CONF-005', 'main', 'CWE-798', 'integrations/signing.py', None),
            ('CONF-005', 'variant', 'CWE-798', 'integrations/partners.py',
             'partner_key'),
            ('CONF-005', 'twin', 'CWE-798', 'integrations/keys.py',
             'service_key'),
            ('CONF-006', 'main', 'CWE-1021', 'integrations/contact.py',
             'contact_form'),
            ('CONF-006', 'variant', 'CWE-1021', 'integrations/middleware.py',
             'FrameMiddleware.__call__'),
            ('CONF-006', 'twin', 'CWE-1021', 'integrations/embed.py',
             'embedded_result'),
            ('CVE-001', 'main', 'CWE-89', 'reports/groups.py',
             'option_groups'),
            ('CVE-001', 'variant', 'CWE-89', 'api/groups.py',
             'GroupView.get_queryset'),
            ('CVE-001', 'twin', 'CWE-89', 'reports/groups.py',
             'preset_groups'),
            ('CVE-001-SCA', 'main', 'CWE-1395', 'requirements.txt', 'Django'),
            ('CVE-001-SCA', 'twin', 'CWE-1395', 'requirements-fixed.txt',
             'Django'),
            ('DATA-001', 'main', 'CWE-502', 'library/imports.py',
             'import_view'),
            ('DATA-001', 'variant', 'CWE-502', 'library/fields.py',
             'StateField.from_db_value'),
            ('DATA-001', 'twin', 'CWE-502', 'library/imports.py',
             'load_view'),
            ('DATA-002', 'main', 'CWE-502', 'library/imports.py',
             'import_survey'),
            ('DATA-002', 'variant', 'CWE-502', 'library/readers.py', None),
            ('DATA-002', 'twin', 'CWE-502', 'library/imports.py',
             'read_survey'),
            ('DATA-003', 'main', 'CWE-611', 'library/xml_imports.py',
             'import_xml'),
            ('DATA-003', 'variant', 'CWE-611', 'library/xml_imports.py',
             'stream_xml'),
            ('DATA-003', 'twin', 'CWE-611', 'library/xml_imports.py',
             'read_xml'),
            ('FILE-001', 'main', 'CWE-22', 'library/files.py',
             'download_file'),
            ('FILE-001', 'variant', 'CWE-22', 'library/files.py',
             'download_short'),
            ('FILE-001', 'twin', 'CWE-22', 'library/files.py',
             'download_inside'),
            ('FILE-002', 'main', 'CWE-22', 'library/uploads.py',
             'save_named'),
            ('FILE-002', 'variant', 'CWE-22', 'library/bundles.py',
             'unpack_bundle'),
            ('FILE-002', 'twin', 'CWE-22', 'library/bundles.py',
             'unpack_pack'),
            ('FILE-003', 'main', 'CWE-434', 'library/attachments.py',
             'show_attachment'),
            ('FILE-003', 'variant', 'CWE-434', 'library/forms.py',
             'PictureForm.clean_file'),
            ('FILE-003', 'twin', 'CWE-434', 'library/attachments.py',
             'send_document'),
            ('FILE-004', 'main', 'CWE-22', 'results/files.py',
             'download_sheet'),
            ('FILE-004', 'twin', 'CWE-22', 'results/files.py',
             'download_file'),
            ('FILE-005', 'main', 'CWE-22', 'results/files.py',
             'layout_file'),
            ('FILE-005', 'twin', 'CWE-22', 'results/files.py',
             'layout_preset'),
            ('FILE-006', 'main', 'CWE-22', 'results/files.py', 'part_file'),
            ('FILE-006', 'twin', 'CWE-22', 'results/files.py',
             'part_download'),
            ('HTML-001', 'main', 'CWE-79', 'discussion/models.py',
             'Comment.as_html'),
            ('HTML-001', 'variant', 'CWE-79',
             'discussion/templatetags/discussion_tags.py', 'comment_list'),
            ('HTML-001', 'twin', 'CWE-79', 'discussion/models.py',
             'Comment.as_paragraph'),
            ('HTML-002', 'main', 'CWE-79',
             'accounts/templates/accounts/person.html', None),
            ('HTML-002', 'variant', 'CWE-79',
             'accounts/templates/accounts/_card.html', None),
            ('HTML-002', 'twin', 'CWE-79',
             'accounts/templates/accounts/about.html', None),
            ('HTML-003', 'main', 'CWE-79', 'discussion/views.py',
             'find_comments'),
            ('HTML-003', 'variant', 'CWE-79', 'discussion/views.py',
             'suggest'),
            ('HTML-003', 'twin', 'CWE-79', 'discussion/views.py',
             'lookup_comments'),
            ('HTML-004', 'main', 'CWE-79', 'discussion/badges.py',
             'label_badge'),
            ('HTML-004', 'variant', 'CWE-79', 'discussion/badges.py',
             'badge_row'),
            ('HTML-004', 'twin', 'CWE-79', 'discussion/badges.py',
             'tag_badge'),
            ('HTML-005', 'main', 'CWE-79',
             'discussion/templates/discussion/chart.html', None),
            ('HTML-005', 'variant', 'CWE-79',
             'discussion/static/discussion/preview.js', None),
            ('HTML-005', 'twin', 'CWE-79',
             'discussion/templates/discussion/graph.html', None),
            ('HTML-006', 'main', 'CWE-79',
             'accounts/templates/accounts/links.html', None),
            ('HTML-006', 'variant', 'CWE-79', 'accounts/rendering.py',
             'render_notes'),
            ('HTML-006', 'twin', 'CWE-79', 'accounts/rendering.py',
             'web_link'),
            ('HTML-007', 'main', 'CWE-79',
             'discussion/templates/discussion/themes.html', None),
            ('HTML-007', 'variant', 'CWE-79',
             'discussion/templates/discussion/greeting.html', None),
            ('HTML-007', 'twin', 'CWE-79',
             'discussion/templates/discussion/style.html', None),
            ('HTML-008', 'main', 'CWE-79', 'results/printing.py',
             'chart_caption'),
            ('HTML-008', 'twin', 'CWE-79', 'results/printing.py',
             'chart_label'),
            ('HTML-009', 'main', 'CWE-79', 'results/printing.py',
             'Printout.as_banner'),
            ('HTML-009', 'twin', 'CWE-79', 'results/printing.py',
             'Sheet.as_banner'),
            ('HTML-010', 'main', 'CWE-79', 'results/printing.py',
             'summary_card'),
            ('HTML-010', 'twin', 'CWE-79', 'results/printing.py',
             'summary_tile'),
            ('INFO-001', 'main', 'CWE-200', 'api/people.py', 'person'),
            ('INFO-001', 'variant', 'CWE-200', 'api/serializers.py',
             'SurveyFullSerializer'),
            ('INFO-001', 'twin', 'CWE-200', 'api/serializers.py',
             'PersonCardSerializer'),
            ('INFO-002', 'main', 'CWE-497', 'integrations/status.py',
             'status'),
            ('INFO-002', 'variant', 'CWE-497', 'integrations/status.py',
             'settings_dump'),
            ('INFO-002', 'twin', 'CWE-497', 'integrations/status.py',
             'version'),
            ('INFO-003', 'main', 'CWE-209', 'integrations/errors.py',
             'report'),
            ('INFO-003', 'variant', 'CWE-209', 'api/exceptions.py',
             'detailed_handler'),
            ('INFO-003', 'twin', 'CWE-209', 'integrations/errors.py',
             'summary'),
            ('INFO-004', 'main', 'CWE-488', 'integrations/caching.py',
             'my_votes'),
            ('INFO-004', 'variant', 'CWE-488', 'integrations/caching.py',
             'surveys_for_request'),
            ('INFO-004', 'twin', 'CWE-488', 'integrations/caching.py',
             'own_votes'),
            ('LOG-001', 'main', 'CWE-532', 'accounts/audit.py',
             'audited_sign_in'),
            ('LOG-001', 'variant', 'CWE-532', 'accounts/middleware.py',
             'TraceMiddleware'),
            ('LOG-001', 'twin', 'CWE-532', 'accounts/audit.py',
             'noted_sign_in'),
            ('LOG-002', 'main', 'CWE-117', 'accounts/audit.py',
             'logged_search'),
            ('LOG-002', 'variant', 'CWE-117', 'accounts/audit.py',
             'append_feedback'),
            ('LOG-002', 'twin', 'CWE-117', 'accounts/audit.py',
             'logged_find'),
            ('MASS-001', 'main', 'CWE-915', 'accounts/forms.py',
             'ProfileForm'),
            ('MASS-001', 'variant', 'CWE-915', 'accounts/forms.py',
             'details_form'),
            ('MASS-001', 'twin', 'CWE-915', 'accounts/forms.py',
             'PublicProfileForm'),
            ('MASS-002', 'main', 'CWE-915', 'api/serializers.py',
             'MembershipSerializer'),
            ('MASS-002', 'variant', 'CWE-915', 'api/serializers.py',
             'MembershipNoteSerializer'),
            ('MASS-002', 'twin', 'CWE-915', 'api/serializers.py',
             'MembershipLabelSerializer'),
            ('MASS-003', 'main', 'CWE-915', 'workspaces/surveys.py',
             'create_survey'),
            ('MASS-003', 'variant', 'CWE-915', 'accounts/views.py',
             'quick_profile'),
            ('MASS-003', 'twin', 'CWE-915', 'workspaces/surveys.py',
             'create_draft'),
            ('MASS-004', 'main', 'CWE-915', 'accounts/services.py',
             'apply_changes'),
            ('MASS-004', 'variant', 'CWE-915', 'accounts/services.py',
             'sync_profile'),
            ('MASS-004', 'twin', 'CWE-915', 'accounts/services.py',
             'apply_preferences'),
            ('NAV-001', 'main', 'CWE-601', 'accounts/navigation.py', 'leave'),
            ('NAV-001', 'variant', 'CWE-601', 'accounts/navigation.py',
             'BackView.get_redirect_url'),
            ('NAV-001', 'twin', 'CWE-601', 'accounts/navigation.py',
             'return_to'),
            ('NAV-002', 'main', 'CWE-601', 'results/navigation.py',
             'continue_to'),
            ('NAV-002', 'twin', 'CWE-601', 'results/navigation.py',
             'proceed_to'),
            ('NAV-003', 'main', 'CWE-601', 'results/navigation.py',
             'ShareView.post'),
            ('NAV-003', 'twin', 'CWE-601', 'results/navigation.py',
             'ShareFormView.post'),
            ('NAV-004', 'main', 'CWE-601', 'results/navigation.py',
             'finish_review'),
            ('NAV-004', 'twin', 'CWE-601', 'results/navigation.py',
             'complete_review'),
            ('NET-001', 'main', 'CWE-918', 'integrations/webhooks.py',
             'test_webhook'),
            ('NET-001', 'variant', 'CWE-918', 'integrations/signals.py',
             'fetch_preview'),
            ('NET-001', 'twin', 'CWE-918', 'integrations/webhooks.py',
             'check_webhook'),
            ('NET-002', 'main', 'CWE-918', 'integrations/regions.py',
             'region_status'),
            ('NET-002', 'variant', 'CWE-918', 'integrations/regions.py',
             'partner_status'),
            ('NET-002', 'twin', 'CWE-918', 'integrations/regions.py',
             'known_region_status'),
            ('ORIG-001', 'main', 'CWE-89', 'polls/views.py', 'sql_injector'),
            ('ORIG-002', 'main', 'CWE-79', 'polls/views.py', 'inject'),
            ('ORIG-003', 'main', 'CWE-79',
             'polls/templates/polls/injector.html', None),
            ('ORIG-004', 'main', 'CWE-79', 'polls/views.py', 'search'),
            ('ORIG-005', 'main', 'CWE-79',
             'polls/templates/polls/search_detail.html', None),
            ('ORIG-006', 'main', 'CWE-79',
             'polls/templates/polls/sequeleye.html', None),
            ('ORIG-007', 'main', 'CWE-79',
             'polls/templates/polls/index.html', None),
            ('ORIG-008', 'main', 'CWE-352', 'polls/views.py', 'vote'),
            ('ORIG-009', 'main', 'CWE-352',
             'polls/templates/polls/detail.html', None),
            ('ORIG-010', 'main', 'CWE-352', 'polls/views.py', 'sql_injector'),
            ('ORIG-011', 'main', 'CWE-862', 'polls/views.py', 'vote'),
            ('ORIG-012', 'main', 'CWE-362', 'polls/views.py', 'vote'),
            ('ORIG-013', 'main', 'CWE-798', 'vuln_django/settings.py', None),
            ('ORIG-014', 'main', 'CWE-798', 'Dockerfile', None),
            ('ORIG-015', 'main', 'CWE-798', 'docker-micro.yml', None),
            ('ORIG-016', 'main', 'CWE-798', 'stackhawk.yml', None),
            ('ORIG-017', 'main', 'CWE-798',
             'workspaces/management/commands/load_demo.py',
             'Command._administrator'),
            ('ORIG-018', 'main', 'CWE-798',
             'workspaces/management/commands/load_demo.py',
             'Command._member'),
            ('ORIG-019', 'main', 'CWE-1188', 'vuln_django/settings.py', None),
            ('ORIG-020', 'main', 'CWE-1188', 'vuln_django/settings.py', None),
            ('ORIG-021', 'main', 'CWE-614', 'vuln_django/settings.py', None),
            ('ORIG-022', 'main', 'CWE-532', 'vuln_django/settings.py', None),
            ('ORIG-023', 'main', 'CWE-532', 'accounts/middleware.py',
             'RequestLoggingMiddleware.__call__'),
            ('ORIG-024', 'main', 'CWE-250', 'Dockerfile', None),
            ('ORIG-025', 'main', 'CWE-1395', 'sca/requirements.txt',
             'urllib3'),
            ('ORM-001', 'main', 'CWE-943', 'reports/directory.py',
             'member_directory'),
            ('ORM-001', 'variant', 'CWE-943', 'api/search.py',
             'MemberSearchView.get_queryset'),
            ('ORM-001', 'twin', 'CWE-943', 'reports/directory.py',
             'member_find'),
            ('ORM-002', 'main', 'CWE-943', 'reports/directory.py',
             'people_fields'),
            ('ORM-002', 'variant', 'CWE-943', 'reports/directory.py',
             'PeopleSortedView.get_ordering'),
            ('ORM-002', 'twin', 'CWE-943', 'reports/directory.py',
             'people_columns'),
            ('ORM-003', 'main', 'CWE-943', 'reports/codes.py',
             'redeem_code'),
            ('ORM-003', 'variant', 'CWE-943', 'reports/decorators.py',
             'with_code'),
            ('ORM-003', 'twin', 'CWE-943', 'reports/codes.py', 'use_code'),
            ('ORM-004', 'main', 'CWE-943', 'results/ballots.py',
             'ballot_list'),
            ('ORM-004', 'twin', 'CWE-943', 'results/ballots.py',
             'ballot_table'),
            ('ORM-005', 'main', 'CWE-943', 'results/ballots.py',
             'ballot_rows'),
            ('ORM-005', 'twin', 'CWE-943', 'results/ballots.py',
             'ballot_grid'),
            ('OUT-001', 'main', 'CWE-1236', 'discussion/exports.py',
             'export_comments'),
            ('OUT-001', 'variant', 'CWE-1236', 'discussion/exports.py',
             'stream_comments'),
            ('OUT-001', 'twin', 'CWE-1236', 'discussion/exports.py',
             'table_comments'),
            ('RACE-001', 'main', 'CWE-362', 'integrations/credits.py',
             'spend_credit'),
            ('RACE-001', 'variant', 'CWE-362', 'integrations/credits.py',
             'claim_bonus'),
            ('RACE-001', 'twin', 'CWE-362', 'integrations/credits.py',
             'use_credit'),
            ('SQL-001', 'main', 'CWE-89', 'reports/views.py',
             'ballot_search'),
            ('SQL-001', 'variant', 'CWE-89', 'reports/activity.py',
             'build_activity_sql'),
            ('SQL-001', 'twin', 'CWE-89', 'reports/history.py',
             'build_history_sql'),
            ('SQL-002', 'main', 'CWE-89', 'reports/views.py',
             'survey_titles'),
            ('SQL-002', 'variant', 'CWE-89', 'reports/managers.py',
             'SurveyReportManager.written_by'),
            ('SQL-002', 'twin', 'CWE-89', 'reports/views.py',
             'survey_lookup'),
            ('SQL-003', 'main', 'CWE-89', 'reports/views.py',
             'open_surveys'),
            ('SQL-003', 'variant', 'CWE-89', 'reports/querysets.py',
             'SurveyQuerySet.weighted'),
            ('SQL-003', 'twin', 'CWE-89', 'reports/views.py',
             'open_survey_search'),
            ('SQL-004', 'main', 'CWE-89', 'reports/views.py',
             'popular_surveys'),
            ('SQL-004', 'variant', 'CWE-89', 'reports/measures.py',
             'option_measure'),
            ('SQL-004', 'twin', 'CWE-89', 'reports/views.py',
             'popular_in_range'),
            ('SQL-005', 'main', 'CWE-89', 'reports/views.py', 'ranking'),
            ('SQL-005', 'variant', 'CWE-89', 'reports/ranking.py',
             'RankingMixin.get_queryset'),
            ('SQL-005', 'twin', 'CWE-89', 'reports/views.py',
             'ranking_board'),
            ('SQL-006', 'main', 'CWE-89', 'reports/views.py', 'table_rows'),
            ('SQL-006', 'variant', 'CWE-89', 'reports/columns.py',
             'select_columns'),
            ('SQL-006', 'twin', 'CWE-89', 'reports/views.py', 'table_view'),
            ('SQL-007', 'main', 'CWE-89', 'reports/saved.py',
             'run_saved_view'),
            ('SQL-007', 'variant', 'CWE-89', 'reports/signals.py',
             'refresh_saved_count'),
            ('SQL-007', 'twin', 'CWE-89', 'reports/bookmarks.py',
             'run_bookmark'),
            ('SQL-008', 'main', 'CWE-89', 'reports/views.py',
             'settings_by_key'),
            ('SQL-008', 'variant', 'CWE-89', 'reports/json_filters.py',
             'theme_clause'),
            ('SQL-008', 'twin', 'CWE-89', 'reports/views.py',
             'settings_value'),
            ('SQL-009', 'main', 'CWE-89', 'reports/views.py', 'adjust_votes'),
            ('SQL-009', 'variant', 'CWE-89', 'reports/maintenance.py',
             'clear_options'),
            ('SQL-009', 'twin', 'CWE-89', 'reports/maintenance.py',
             'reset_options'),
            ('SQL-010', 'main', 'CWE-89', 'results/listing.py',
             'option_list'),
            ('SQL-010', 'twin', 'CWE-89', 'results/listing.py',
             'option_table'),
            ('SQL-011', 'main', 'CWE-89', 'results/listing.py',
             'option_search'),
            ('SQL-011', 'twin', 'CWE-89', 'results/listing.py',
             'option_finder'),
            ('SQL-012', 'main', 'CWE-89', 'results/listing.py',
             'column_values'),
            ('SQL-012', 'twin', 'CWE-89', 'results/listing.py',
             'column_report'),
            ('SQL-013', 'main', 'CWE-89', 'results/listing.py',
             'lookup_options'),
            ('SQL-013', 'twin', 'CWE-89', 'results/listing.py',
             'lookup_rows'),
            ('TEXT-001', 'main', 'CWE-1333', 'library/patterns.py',
             'match_titles'),
            ('TEXT-001', 'variant', 'CWE-1333', 'library/validators.py',
             'code_validator'),
            ('TEXT-001', 'twin', 'CWE-1333', 'library/patterns.py',
             'match_text'),
            ('TPL-001', 'main', 'CWE-1336', 'discussion/invitations.py',
             'preview_invitation'),
            ('TPL-001', 'variant', 'CWE-1336', 'discussion/invitations.py',
             'render_subject'),
            ('TPL-001', 'twin', 'CWE-1336', 'discussion/invitations.py',
             'compose_invitation'),
            ('TPL-002', 'main', 'CWE-134', 'discussion/notices.py',
             'preview_notice'),
            ('TPL-002', 'variant', 'CWE-134', 'discussion/notices.py',
             'batch_notices'),
            ('TPL-002', 'twin', 'CWE-134', 'discussion/notices.py',
             'fill_notice'),
            ('TPL-003', 'main', 'CWE-1336', 'discussion/certificates.py',
             'preview_certificate'),
            ('TPL-003', 'variant', 'CWE-1336', 'discussion/certificates.py',
             'StoredCertificate.get_context_data'),
            ('TPL-003', 'twin', 'CWE-1336', 'discussion/certificates.py',
             'print_certificate'),
        ]
        self.assertEqual(actual_inventory, expected_inventory)

        # Every SAST row with a line must point at non-empty code in its file.
        catalog_by_key = {
            (entry['id'], entry['role']): entry
            for entry in json.loads(CATALOG.read_text())
        }
        for row in rows:
            if row['scanner'] == 'SAST' and row['line'] is not None:
                entry = catalog_by_key[(row['id'], row['role'])]
                lines = (ROOT / row['source']).read_text().splitlines()
                self.assertIn(entry['anchor'], lines[row['line'] - 1])
