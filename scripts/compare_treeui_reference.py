#!/usr/bin/env python3
"""Compare ABI triage leads with TreeUI's historical system library filenames.

This does not copy libraries, validate symbols or establish binary compatibility.
APEX contents and symlinks are not resolved; old Android libraries are NOT
safe replacements for Android 15 libraries without further engineering.
"""
import argparse
import hashlib
import json
import stat
import zipfile
from pathlib import Path


def compare(archive, expected, previous):
    h = hashlib.sha256()
    with archive.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    if h.hexdigest() != expected.lower():
        raise ValueError('archive SHA256 mismatch')
    providers = set()
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)):
            raise ValueError('duplicate ZIP entry')
        for i in infos:
            if not i.filename.startswith(('system/system/lib/', 'system/system/lib64/')) or i.is_dir():
                continue
            name = i.filename.rsplit('/', 1)[-1]
            if '.so' not in name or stat.S_IFMT((i.external_attr >> 16) & 0xffff) == stat.S_IFLNK:
                continue
            with z.open(i) as f:
                head = f.read(5)
            if len(head) == 5 and head[:4] == b'\x7fELF' and head[4] in (1, 2):
                providers.add((32 if head[4] == 1 else 64, name))
    results = []
    for entry in previous['unresolved_by_filename']:
        item = dict(entry)
        item['treeui_regular_system_filename_present'] = (entry['elf_class'], entry['needed']) in providers
        results.append(item)
    return {'scope': __doc__.strip(), 'treeui_provider_names': len(providers), 'leads': results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path); p.add_argument('previous', type=Path)
    p.add_argument('--sha256', required=True); p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    result = compare(args.archive, args.sha256, json.loads(args.previous.read_text()))
    args.out.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
