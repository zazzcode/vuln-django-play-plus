#!/usr/bin/env python3
"""Generate and verify the answer key from tests/catalog.json."""

import argparse
import ast
import json
import os
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / 'tests' / 'catalog.json'
DEFAULT_OUTPUT = ROOT / 'tests' / 'expected-scanner-findings.json'

VALID_ROLES = ('main', 'variant', 'twin')
ROLE_ORDER = {'main': 0, 'variant': 1, 'twin': 2}
VALID_SCANNERS = ('SAST', 'SCA')
VALID_ORIGINS = ('upstream', 'extension')

SCOPE_NOTE = (
    'expectedFinding: false means only: do not report this CWE here. '
    'It does not say that the code is safe in general. '
    'Findings outside listed locations are neither right nor wrong until '
    'somebody has looked at them.'
)

ROUTE_PLACEHOLDER_RE = re.compile(r'<([^:>]+:)?([^>]+)>')
PIN_RE = re.compile(r'^\s*([A-Za-z0-9_.-]+)==([^\s;#]+)')

_DJANGO_READY = False


def setup_django():
    global _DJANGO_READY
    if _DJANGO_READY:
        return
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vuln_django.settings')
    import django
    django.setup()
    _DJANGO_READY = True


def sample_route_path(route):
    def replace(match):
        converter = (match.group(1) or 'str:').rstrip(':')
        if converter == 'int':
            return '1'
        if converter == 'slug':
            return 'sample'
        if converter == 'uuid':
            return '00000000-0000-0000-0000-000000000000'
        return 'sample'

    path = route.split('?', 1)[0]
    return ROUTE_PLACEHOLDER_RE.sub(replace, path)


def check_route(route, label, errors):
    setup_django()
    from django.urls import Resolver404, resolve

    path = sample_route_path(route)
    try:
        resolve(path)
    except Resolver404:
        errors.append(
            f'{label}: route {route!r} (checked as {path!r}) does not resolve'
        )


def find_python_symbol_range(source_path, symbol):
    text = source_path.read_text(encoding='utf-8')
    tree = ast.parse(text, filename=str(source_path))
    parts = symbol.split('.')
    nodes = tree.body
    target = None
    for index, part in enumerate(parts):
        found = None
        for node in nodes:
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef),
            ) and node.name == part:
                found = node
                break
        if found is None:
            return None
        target = found
        if index + 1 < len(parts):
            nodes = found.body
    start = target.lineno
    if getattr(target, 'decorator_list', None):
        start = min(start, *(d.lineno for d in target.decorator_list))
    return start, target.end_lineno


def check_entry(root, item, label, errors):
    """A route is a path pattern; any other text is <file>:<symbol>."""
    if item.startswith('/'):
        return
    source, _, symbol = item.partition(':')
    source_path = root / source
    if not symbol or source_path.suffix != '.py' or (
        not source_path.is_file()
    ):
        errors.append(
            f'{label}: entry {item!r} is neither a route nor '
            f'<file>:<symbol> in a Python file'
        )
    elif find_python_symbol_range(source_path, symbol) is None:
        errors.append(
            f'{label}: entry {item!r} names no symbol in {source_path.name}'
        )


def find_anchor_line(source_path, symbol, anchor, label, errors):
    lines = source_path.read_text(encoding='utf-8').splitlines()
    if source_path.suffix == '.py' and symbol is not None:
        span = find_python_symbol_range(source_path, symbol)
        if span is None:
            errors.append(
                f'{label}: symbol {symbol!r} not found in {source_path.name}'
            )
            return None
        start, end = span
    else:
        start, end = 1, len(lines)

    if not isinstance(anchor, str) or not anchor:
        errors.append(f'{label}: anchor must be a non-empty string')
        return None

    matched_line = None
    total_matches = 0
    for lineno in range(start, end + 1):
        count = lines[lineno - 1].count(anchor)
        if count:
            total_matches += count
            matched_line = lineno
    if total_matches != 1:
        scope = (
            f'symbol {symbol!r}' if symbol is not None else source_path.name
        )
        errors.append(
            f'{label}: anchor {anchor!r} matched {total_matches} times in '
            f'{scope} (expected 1)'
        )
        return None
    return matched_line


def check_sca_pin(source_path, package, version, label, errors):
    pins = {}
    for raw in source_path.read_text(encoding='utf-8').splitlines():
        match = PIN_RE.match(raw)
        if match:
            pins[match.group(1).lower()] = match.group(2)
    actual = pins.get(package.lower())
    if actual != version:
        errors.append(
            f'{label}: {source_path.name} does not pin '
            f'{package}=={version} (found {actual!r})'
        )


def validate_and_build(catalog_entries, root=ROOT, catalog_rel=None):
    errors = []
    if not isinstance(catalog_entries, list):
        return None, ['catalog must be a JSON list of entries']

    seen_keys = {}
    for idx, entry in enumerate(catalog_entries):
        if not isinstance(entry, dict):
            errors.append(f'entry #{idx}: entry must be a JSON object')
            continue
        entry_id = entry.get('id')
        role = entry.get('role')
        label = f'entry #{idx} ({entry_id}/{role})'

        if not isinstance(entry_id, str) or not entry_id:
            errors.append(f'{label}: missing or invalid id')
            continue
        if role not in VALID_ROLES:
            errors.append(f'{label}: invalid role {role!r}')
            continue
        key = (entry_id, role)
        if key in seen_keys:
            errors.append(f'{label}: duplicate id and role {entry_id}/{role}')
            continue
        seen_keys[key] = entry

        scanner = entry.get('scanner')
        if scanner not in VALID_SCANNERS:
            errors.append(f'{label}: invalid scanner {scanner!r}')
        origin = entry.get('origin')
        if origin not in VALID_ORIGINS:
            errors.append(f'{label}: invalid origin {origin!r}')
        cwe = entry.get('cwe')
        if not isinstance(cwe, str) or not cwe.startswith('CWE-'):
            errors.append(f'{label}: missing or invalid cwe')
        if not isinstance(entry.get('expectedFinding'), bool):
            errors.append(f'{label}: expectedFinding must be a boolean')

        source = entry.get('source')
        if not isinstance(source, str) or not source:
            errors.append(f'{label}: missing source path')
        else:
            source_path = root / source
            if not source_path.is_file():
                errors.append(f'{label}: source file {source!r} not found')

        route = entry.get('route')
        if route is not None:
            if not isinstance(route, str) or not route.startswith('/'):
                errors.append(f'{label}: invalid route {route!r}')
            else:
                check_route(route, label, errors)

        proof = entry.get('proof')
        if proof is not None:
            if not isinstance(proof, str) or not (root / proof).is_file():
                errors.append(f'{label}: proof file {proof!r} not found')
        elif origin == 'extension':
            errors.append(f'{label}: extension entry requires a proof file')

        if 'entries' in entry:
            entries = entry['entries']
            if not isinstance(entries, list) or not entries or not all(
                isinstance(item, str) and item for item in entries
            ):
                errors.append(f'{label}: entries must be a list of texts')
            else:
                for item in entries:
                    check_entry(root, item, label, errors)

    # Cross-row checks: twins and controlFor, and extension mains need a twin.
    twins_by_target = {}
    for (entry_id, role), entry in seen_keys.items():
        label = f'{entry_id}/{role}'
        control_for = entry.get('controlFor')
        if role == 'twin':
            if not isinstance(control_for, list) or not control_for:
                errors.append(
                    f'{label}: twin entry must have a non-empty controlFor'
                )
                continue
            for ref in control_for:
                if not isinstance(ref, str) or '/' not in ref:
                    errors.append(
                        f'{label}: invalid controlFor reference {ref!r}'
                    )
                    continue
                target_id, target_role = ref.split('/', 1)
                target = seen_keys.get((target_id, target_role))
                if target is None:
                    errors.append(
                        f'{label}: controlFor target {ref!r} does not exist'
                    )
                    continue
                if target.get('cwe') != entry.get('cwe'):
                    errors.append(
                        f'{label}: controlFor target {ref!r} has CWE '
                        f'{target.get("cwe")!r}, expected {entry.get("cwe")!r}'
                    )
                twins_by_target.setdefault(
                    (target_id, target_role), [],
                ).append((entry_id, role))
        elif control_for is not None:
            errors.append(f'{label}: controlFor is only allowed on twin rows')

    for (entry_id, role), entry in seen_keys.items():
        if (
            role == 'main'
            and entry.get('origin') == 'extension'
            and (entry_id, role) not in twins_by_target
        ):
            errors.append(
                f'{entry_id}/{role}: extension main row has no twin'
            )

    # Resolve line numbers / SCA pins and build output rows.
    built_rows = []
    for (entry_id, role), entry in seen_keys.items():
        label = f'{entry_id}/{role}'
        source = entry.get('source')
        if not isinstance(source, str) or not source:
            continue
        source_path = root / source
        if not source_path.is_file():
            continue

        scanner = entry.get('scanner')
        row = {
            'id': entry_id,
            'role': role,
            'class': entry.get('class'),
            'cwe': entry.get('cwe'),
            'source': source,
        }
        control_for = entry.get('controlFor')
        if role == 'twin' and isinstance(control_for, list):
            row['controlFor'] = sorted(
                ref for ref in control_for if isinstance(ref, str)
            )

        if scanner == 'SCA':
            package = entry.get('package')
            version = entry.get('version')
            cve = entry.get('cve')
            if not package or not version or not cve:
                errors.append(
                    f'{label}: SCA row requires package, version and cve'
                )
            else:
                check_sca_pin(source_path, package, version, label, errors)
            row['package'] = package
            row['version'] = version
            row['cve'] = cve
        elif scanner == 'SAST':
            symbol = entry.get('symbol')
            anchor = entry.get('anchor')
            if anchor is None:
                if symbol is not None:
                    errors.append(
                        f'{label}: symbol {symbol!r} requires an anchor'
                    )
                line = None
            else:
                line = find_anchor_line(
                    source_path, symbol, anchor, label, errors,
                )
            row['symbol'] = symbol
            row['line'] = line

        row['method'] = entry.get('method')
        row['route'] = entry.get('route')
        row['input'] = entry.get('input')
        row['expectedFinding'] = entry.get('expectedFinding')
        row['scanner'] = scanner
        row['origin'] = entry.get('origin')
        if 'shape' in entry:
            row['shape'] = entry['shape']
        if 'databases' in entry:
            row['databases'] = entry['databases']
        if 'djangoBelow' in entry:
            row['djangoBelow'] = entry['djangoBelow']
        if 'entries' in entry:
            row['entries'] = entry['entries']
        row['proof'] = entry.get('proof')
        built_rows.append(row)

    if errors:
        return None, errors

    built_rows.sort(
        key=lambda r: (r['id'], ROLE_ORDER[r['role']], r['source'],
                       r.get('line') or 0),
    )
    generated = {
        'generatedFrom': catalog_rel or 'tests/catalog.json',
        'scopeNote': SCOPE_NOTE,
        'sources': built_rows,
    }
    return generated, []


def render_json(document):
    return json.dumps(document, indent=2) + '\n'


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true',
                      help='generate the answer key file')
    mode.add_argument('--check', action='store_true',
                      help='validate the catalogue and generated file')
    parser.add_argument('--catalog', type=Path, default=DEFAULT_CATALOG)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args(argv)


def main(argv=None):
    options = parse_args(argv)
    catalog_path = options.catalog.resolve()
    output_path = options.output.resolve()

    if not catalog_path.is_file():
        print(
            f'answer_key: catalog not found: {catalog_path}', file=sys.stderr,
        )
        return 1

    try:
        entries = json.loads(catalog_path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc:
        print(f'answer_key: invalid JSON in {catalog_path}: {exc}',
              file=sys.stderr)
        return 1

    try:
        catalog_rel = catalog_path.relative_to(ROOT).as_posix()
    except ValueError:
        catalog_rel = 'tests/catalog.json'

    generated, errors = validate_and_build(
        entries, root=ROOT, catalog_rel=catalog_rel,
    )
    if errors:
        for err in errors:
            print(f'answer_key: {err}', file=sys.stderr)
        return 1

    rendered = render_json(generated)
    if options.write:
        output_path.write_text(rendered, encoding='utf-8')
        return 0

    if not output_path.is_file():
        print(
            f'answer_key: generated file {output_path} is missing '
            f'(run --write)',
            file=sys.stderr,
        )
        return 1

    actual = output_path.read_text(encoding='utf-8')
    if actual != rendered:
        print(
            f'answer_key: generated file {output_path} is out of date '
            f'(run --write)',
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
