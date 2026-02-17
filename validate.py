#!/usr/bin/env python3
"""
Validate data.tsv structure.

Checks:
  - Every row has exactly 7 tab-separated fields
  - File ends with a trailing newline

Usage: python3 validate.py
Exit code: 0 if valid, 1 if issues found
"""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(SCRIPT_DIR, 'data.tsv')
EXPECTED_FIELDS = 7


def main():
    with open(DATA_FILE, 'rb') as f:
        raw = f.read()

    issues = []

    if not raw.endswith(b'\n'):
        issues.append('Missing trailing newline')

    lines = raw.decode('utf-8').split('\n')
    # After split, last element is '' when file ends with \n — skip it
    rows = lines[:-1] if raw.endswith(b'\n') else lines

    for i, row in enumerate(rows, start=1):
        fields = row.split('\t')
        if len(fields) != EXPECTED_FIELDS:
            issues.append(
                f'Line {i}: expected {EXPECTED_FIELDS} fields, got {len(fields)} — {row!r}'
            )

    if issues:
        print('Validation failed:')
        for issue in issues:
            print(f'  x {issue}')
        sys.exit(1)
    else:
        print(f'OK: {DATA_FILE} ({len(rows)} rows, {EXPECTED_FIELDS} fields each, trailing newline present)')


if __name__ == '__main__':
    main()
