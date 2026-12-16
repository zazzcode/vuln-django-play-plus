#!/usr/bin/env python3
"""Export tracked application source without answer material for scanning."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]

EXCLUDED_FILES = {
    'polls/tests.py',
    'AGENTS.md',
    'CLAUDE.md',
    'README.md',
    'scripts/answer_key.py',
}

EXCLUDED_PREFIXES = (
    '.zazz/',
    '.agents/',
    'tests/',
    'docs/',
)


def is_excluded(rel_path):
    if rel_path in EXCLUDED_FILES:
        return True
    return any(rel_path.startswith(prefix) for prefix in EXCLUDED_PREFIXES)


def tracked_files(root=ROOT):
    result = subprocess.run(
        ['git', 'ls-files', '-z'],
        cwd=root,
        capture_output=True,
        check=True,
    )
    entries = [
        item.decode('utf-8')
        for item in result.stdout.split(b'\x00')
        if item
    ]
    return entries


def is_inside_checkout(target, root=ROOT):
    try:
        target.relative_to(root)
    except ValueError:
        return False
    return True


def export_source(target, root=ROOT):
    resolved_root = root.resolve()
    resolved_target = Path(target).resolve()

    if is_inside_checkout(resolved_target, resolved_root):
        raise ValueError(
            f'target must be outside the checkout: {resolved_target}'
        )

    if resolved_target.exists():
        if not resolved_target.is_dir():
            raise ValueError(
                f'target exists and is not a directory: {resolved_target}'
            )
        if any(resolved_target.iterdir()):
            raise ValueError(
                f'target directory must be empty: {resolved_target}'
            )
    else:
        resolved_target.mkdir(parents=True)

    copied = 0
    for rel_path in tracked_files(resolved_root):
        if is_excluded(rel_path):
            continue
        source = resolved_root / rel_path
        if not source.is_file():
            continue
        destination = resolved_target / rel_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        copied += 1
    return copied


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'target',
        type=Path,
        help='new or empty directory outside the checkout',
    )
    return parser.parse_args(argv)


def main(argv=None):
    options = parse_args(argv)
    try:
        export_source(options.target)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f'export_scan_source: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
