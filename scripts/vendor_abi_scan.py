#!/usr/bin/env python3
"""Offline ELF dependency triage; NOT an Android linker compatibility test.

Indexes ELF filenames by 32/64-bit class and scans DT_NEEDED from regular
TreeUI vendor ELFs with host readelf. No symlinks are followed, no APEX files
are unpacked, and namespaces, symbols, versions, runpaths and runtime behavior
are not checked. Missing names are investigation leads, not proven failures.
"""
import argparse
import json
import os
import re
import subprocess
from collections import defaultdict
from pathlib import Path

NEEDED = re.compile(r'\(NEEDED\).*?\[([^\]]+)\]')


def elf_class(path):
    try:
        with path.open('rb') as f:
            data = f.read(5)
    except OSError:
        return None
    return {1: 32, 2: 64}.get(data[4]) if len(data) == 5 and data[:4] == b'\x7fELF' else None


def files(root):
    for directory, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not (Path(directory) / d).is_symlink())
        for name in sorted(names):
            path = Path(directory) / name
            if not path.is_symlink() and path.is_file():
                yield path


def providers(root):
    found = set()
    for p in files(root):
        if '.so' not in p.name:
            continue
        cls = elf_class(p)
        if cls:
            found.add((cls, p.name))
    return sorted(found)


def scan(vendor, donor_providers):
    available = set(tuple(x) for x in donor_providers) | set(providers(vendor))
    unresolved = defaultdict(list)
    errors = []
    count = {32: 0, 64: 0}
    for p in files(vendor):
        cls = elf_class(p)
        if not cls:
            continue
        count[cls] += 1
        relative = p.relative_to(vendor).as_posix()
        try:
            result = subprocess.run(['readelf', '-dW', str(p)], capture_output=True, text=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append({'file': relative, 'error': str(exc)})
            continue
        # Static binaries may not have a dynamic section and are not an error.
        if result.returncode and 'no dynamic section' not in result.stdout.lower():
            errors.append({'file': relative, 'error': result.stderr.strip()[:500]})
            continue
        for name in set(NEEDED.findall(result.stdout)):
            if (cls, name) not in available:
                unresolved[(cls, name)].append(relative)
    return {'scope': __doc__.strip(), 'vendor_elf_counts': count,
            'indexed_donor_and_vendor_provider_names': len(available),
            'unresolved_by_filename': [{'elf_class': c, 'needed': n, 'references': paths}
                                       for (c, n), paths in sorted(unresolved.items())],
            'readelf_errors': errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    i = sub.add_parser('index'); i.add_argument('root', type=Path); i.add_argument('output', type=Path)
    s = sub.add_parser('scan'); s.add_argument('vendor', type=Path); s.add_argument('output', type=Path); s.add_argument('indices', nargs='+', type=Path)
    args = parser.parse_args()
    if args.command == 'index':
        result = {'providers': providers(args.root), 'scope': 'regular ELF filenames only; symlinks and packed APEX omitted'}
    else:
        donor = [x for index in args.indices for x in json.loads(index.read_text())['providers']]
        result = scan(args.vendor, donor)
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
