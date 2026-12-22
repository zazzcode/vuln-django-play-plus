from pathlib import Path
import re
import subprocess
import sys
import tempfile

from django.test import SimpleTestCase


ROOT = Path(__file__).resolve().parents[1]
EXPORT_SCRIPT = ROOT / 'scripts' / 'export_scan_source.py'

EXCLUDED_PATHS = (
    'polls/tests.py',
    '.zazz',
    '.agents',
    'tests',
    'docs',
    'AGENTS.md',
    'CLAUDE.md',
    'README.md',
    'scripts/answer_key.py',
)

FORBIDDEN_WORDS = (
    'vuln',
    'insecure',
    'unsafe',
    'exploit',
    'attack',
    'inject',
    'malicious',
    'hack',
)

EXAMPLE_ID_GROUPS = (
    'ORIG', 'SQL', 'ORM', 'CVE', 'ACC', 'MASS', 'AUTH', 'LOG', 'HTML', 'TPL',
    'OUT', 'CMD', 'CODE', 'FILE', 'NET', 'NAV', 'DATA', 'TEXT', 'CONF', 'INFO',
    'RACE', 'CALL',
)

ALLOWLIST = (
    'UnsafeLoader',
    'unsafe_load',
    'add_insecure_port',
)

WORD_RE = re.compile(
    '|'.join(re.escape(word) for word in FORBIDDEN_WORDS),
    re.IGNORECASE,
)
ADVISORY_RE = re.compile(r'(?<![A-Za-z0-9])(?:CWE|CVE)-\d+', re.IGNORECASE)
EXAMPLE_ID_RE = re.compile(
    r'(?<![A-Za-z0-9])(?:' + '|'.join(EXAMPLE_ID_GROUPS)
    + r')-\d{3}(?![A-Za-z0-9])',
    re.IGNORECASE,
)
TODO_FIX_RE = re.compile(r'\bTODO[:\s-]+fix\b', re.IGNORECASE)
ALLOWLIST_RE = re.compile(
    r'\b(?:' + '|'.join(re.escape(token) for token in ALLOWLIST) + r')\b',
)
COMMENT_PAYLOAD_RE = re.compile(r'(?:#|<!--|//).*?\bpayload\b', re.IGNORECASE)

UPSTREAM_DIRS = {'polls', 'vuln_django', 'static', 'scripts', 'sca'}
TEXT_SUFFIXES = {'.py', '.html', '.txt', '.js', '.css', '.json', '.yml',
                 '.yaml', '.xml', '.csv'}


def iter_new_app_files(export_root):
    for entry in sorted(export_root.iterdir()):
        if not entry.is_dir() or entry.name.startswith('.'):
            continue
        if entry.name in UPSTREAM_DIRS:
            continue
        if entry.name == 'templates':
            for child in sorted(entry.iterdir()):
                if child.is_file():
                    yield child
                elif child.is_dir() and child.name != 'admin':
                    yield from sorted(
                        p for p in child.rglob('*') if p.is_file()
                    )
            continue
        if (entry / '__init__.py').is_file() or (entry / 'apps.py').is_file():
            yield from sorted(p for p in entry.rglob('*') if p.is_file())


def strip_allowlisted(text):
    return ALLOWLIST_RE.sub('', text)


def find_wording_violations(export_root):
    violations = []
    for path in iter_new_app_files(export_root):
        rel = path.relative_to(export_root).as_posix()
        rel_clean = strip_allowlisted(rel)
        if (
            WORD_RE.search(rel_clean)
            or ADVISORY_RE.search(rel_clean)
            or EXAMPLE_ID_RE.search(rel_clean)
        ):
            violations.append(f'{rel}: filename contains forbidden wording')

        if path.name.endswith(('_pb2.py', '_pb2_grpc.py')):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        for lineno, line in enumerate(text.splitlines(), start=1):
            cleaned = strip_allowlisted(line)
            for pattern, label in (
                (WORD_RE, 'forbidden word'),
                (ADVISORY_RE, 'advisory identifier'),
                (EXAMPLE_ID_RE, 'example identifier'),
                (TODO_FIX_RE, 'TODO fix marker'),
                (COMMENT_PAYLOAD_RE, 'payload comment'),
            ):
                match = pattern.search(cleaned)
                if match:
                    violations.append(
                        f'{rel}:{lineno}: {label} {match.group(0)!r}'
                    )
    return violations


class ExportAndWordingTests(SimpleTestCase):
    def run_export(self, target):
        return subprocess.run(
            [sys.executable, str(EXPORT_SCRIPT), str(target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def test_export_excludes_answer_material_and_passes_django_check(self):
        # AC4
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'scan-copy'
            result = self.run_export(target)
            self.assertEqual(
                result.returncode, 0, result.stdout + result.stderr,
            )

            for excluded in EXCLUDED_PATHS:
                self.assertFalse(
                    (target / excluded).exists(),
                    f'excluded path leaked into export: {excluded}',
                )

            self.assertTrue((target / 'manage.py').is_file())
            self.assertTrue((target / 'sca' / 'requirements.txt').is_file())

            check = subprocess.run(
                [sys.executable, 'manage.py', 'check'],
                cwd=target,
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_export_rejects_target_inside_checkout_or_non_empty(self):
        inside = self.run_export(ROOT / 'tmp-export-inside')
        self.assertNotEqual(inside.returncode, 0)
        self.assertIn('outside the checkout', inside.stderr.lower())

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            (target / 'existing.txt').write_text('keep')
            non_empty = self.run_export(target)
            self.assertNotEqual(non_empty.returncode, 0)
            self.assertIn('must be empty', non_empty.stderr.lower())

    def test_exported_new_apps_have_no_forbidden_wording(self):
        # AC5
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'scan-copy'
            result = self.run_export(target)
            self.assertEqual(
                result.returncode, 0, result.stdout + result.stderr,
            )
            self.assertEqual(find_wording_violations(target), [])

    def test_wording_check_fails_on_planted_words_and_honors_allowlist(self):
        # AC5
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'scan-copy'
            result = self.run_export(target)
            self.assertEqual(
                result.returncode, 0, result.stdout + result.stderr,
            )

            planted = target / 'accounts' / 'planted_note.py'
            for sample in (
                '# insecure query\n',
                '# CWE-89 example\n',
                '# SQL-001\n',
                '# sql-001\n',
                'view_SQL-001 = 1\n',
                'fix_CWE-89 = 1\n',
                '# TODO fix later\n',
                '# TODO: fix later\n',
                '# craft payload here\n',
                'def my_unsafe_load_helper(): pass\n',
            ):
                with self.subTest(sample=sample.strip()):
                    planted.write_text(sample, encoding='utf-8')
                    violations = find_wording_violations(target)
                    self.assertTrue(violations, f'missed: {sample}')

            planted.write_text(
                'loader = UnsafeLoader\nfn = unsafe_load\n',
                encoding='utf-8',
            )
            self.assertEqual(find_wording_violations(target), [])

            top_template = target / 'templates' / 'shared_note.html'
            top_template.write_text(
                '<!-- insecure marker -->\n', encoding='utf-8',
            )
            self.assertTrue(find_wording_violations(target))
            top_template.unlink()

            bad_name = target / 'accounts' / 'sql-001_helper.py'
            bad_name.write_text('x = 1\n', encoding='utf-8')
            self.assertTrue(find_wording_violations(target))
            bad_name.unlink()
