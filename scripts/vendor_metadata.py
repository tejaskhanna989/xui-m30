#!/usr/bin/env python3
"""Derive an offline vendor metadata plan from TreeUI's literal edify rules.

No edify is executed and no ownership, SELinux labels or capabilities are
applied. Control-flow and conditional execution are NOT modeled. This plan is
for audit/reconstruction, not proof of runtime compatibility or flashability.
"""
import argparse
import json
import os
import re
import stat
import zipfile
from pathlib import Path
from stage_treeui import safe_relative, digest_file

RULE = re.compile(r'^\s*(set_metadata(?:_recursive)?)\(file_getprop\("/tmp/vendor\.cfg",\s*"vendordir"\)\s*\+\s*"(/[^"\\]+)"(.*)\);\s*$')
PAIR = re.compile(r',\s*"(uid|gid|mode|dmode|fmode|capabilities|selabel)"\s*,\s*("[^"\\]*"|0x[0-9a-fA-F]+|[0-9]+)')


def numeric(value):
    if value.startswith('0x'):
        return int(value, 16)
    return int(value, 8 if len(value) > 1 and value.startswith('0') else 10)


def parse(script):
    rules = []
    for line_no, line in enumerate(script.splitlines(), 1):
        if not line.strip().startswith('set_metadata') or 'vendordir' not in line:
            continue
        match = RULE.fullmatch(line)
        if not match:
            raise ValueError(f'unsupported vendor metadata syntax at line {line_no}')
        op, raw_path, args = match.groups()
        path = str(safe_relative(raw_path[1:]))
        attrs = {}; pos = 0
        for pair in PAIR.finditer(args):
            if pair.start() != pos or pair.group(1) in attrs:
                raise ValueError(f'unsupported or duplicate metadata at line {line_no}')
            key, value = pair.groups()
            attrs[key] = value[1:-1] if value.startswith('"') else numeric(value)
            pos = pair.end()
        if pos != len(args) or not attrs:
            raise ValueError(f'unsupported metadata fields at line {line_no}')
        rules.append({'path': path, 'recursive': op.endswith('_recursive'), 'attrs': attrs, 'line': line_no})
    if not rules:
        raise ValueError('no vendor metadata rules found')
    return rules


def list_paths(root):
    paths = {}
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in dirs + files:
            path = Path(directory) / name
            rel = path.relative_to(root).as_posix()
            mode = path.lstat().st_mode
            paths[rel] = 'symlink' if stat.S_ISLNK(mode) else 'directory' if stat.S_ISDIR(mode) else 'file'
        dirs[:] = [d for d in dirs if not (Path(directory) / d).is_symlink()]
    return paths


def plan(script, root):
    rules = parse(script)
    paths = list_paths(root)
    planned = {p: {'type': t, 'attrs': {}} for p, t in paths.items()}
    unmatched = []
    for rule in rules:
        affected = [p for p in planned if p == rule['path'] or
                    (rule['recursive'] and p.startswith(rule['path'] + '/'))]
        if not affected:
            unmatched.append({'path': rule['path'], 'line': rule['line']})
        for p in affected:
            attrs = dict(rule['attrs'])
            mode = attrs.pop('dmode', None) if planned[p]['type'] == 'directory' else attrs.pop('fmode', None)
            attrs.pop('fmode', None); attrs.pop('dmode', None)
            if mode is not None:
                attrs['mode'] = mode
            planned[p]['attrs'].update(attrs)
    uncovered = sorted(p for p, value in planned.items() if not value['attrs'])
    return {'scope': __doc__.strip(), 'rules': len(rules), 'paths': len(paths),
            'unmatched_rules': unmatched, 'uncovered_paths': uncovered, 'plan': planned}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path); p.add_argument('vendor', type=Path)
    p.add_argument('--sha256', required=True); p.add_argument('--report', type=Path, required=True)
    args = p.parse_args()
    if digest_file(args.archive) != args.sha256.lower():
        raise ValueError('archive SHA256 mismatch')
    with zipfile.ZipFile(args.archive) as z:
        script = z.read('META-INF/com/google/android/updater-script').decode('utf-8')
    result = plan(script, args.vendor)
    args.report.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
