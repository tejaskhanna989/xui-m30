#!/usr/bin/env python3
"""Inventory donor mountpoint layout and allocated sizes, without following links.

This is not a sizing, SELinux, compatibility, or flashability assessment.
"""
import argparse
import json
import os
import stat
from pathlib import Path

MOUNTPOINTS = ('product', 'system_ext', 'vendor', 'odm', 'system/product',
               'system/system_ext', 'system/vendor', 'system/odm')


def inventory(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('root must be a directory')
    # lstat each component, never traversing a symlink in an intermediate path.
    entries = {}
    for name in MOUNTPOINTS:
        node = root
        blocked = False
        for component in name.split('/'):
            node = node / component
            try:
                s = node.lstat()
            except FileNotFoundError:
                entries[name] = {'type': 'absent'}
                blocked = True
                break
            if component != name.split('/')[-1] and not stat.S_ISDIR(s.st_mode):
                entries[name] = {'type': 'blocked_by_non_directory'}
                blocked = True
                break
        if blocked:
            continue
        kind = ('symlink' if stat.S_ISLNK(s.st_mode) else 'directory' if stat.S_ISDIR(s.st_mode)
                else 'file' if stat.S_ISREG(s.st_mode) else 'other')
        entries[name] = {'type': kind}
        if kind == 'symlink':
            entries[name]['target'] = os.readlink(node)
    return {'mountpoints': entries, 'scope': __doc__.strip()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(inventory(args.root), indent=2) + '\n')


if __name__ == '__main__':
    main()
