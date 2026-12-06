#!/usr/bin/env python3
"""Inventory a local TreeUI+ archive without extracting or executing it."""
import argparse
import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

PREFIXES = ('vendor/', 'device/m30/vendor/', 'device/newhwc/vendor/')
BOOT = 'boot/m30lte.img'


def hash_stream(stream):
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        digest.update(chunk)
    return digest.hexdigest()


def inspect(path):
    with path.open('rb') as source:
        archive_sha = hash_stream(source)
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        names = Counter(i.filename for i in entries)
        duplicates = sorted(n for n, count in names.items() if count > 1)
        unsafe = []
        layers = {prefix: {} for prefix in PREFIXES}
        for entry in entries:
            name = entry.filename
            parts = PurePosixPath(name).parts
            if name.startswith('/') or '\\' in name or '..' in parts:
                unsafe.append(name)
            if entry.is_dir():
                continue
            for prefix in PREFIXES:
                if name.startswith(prefix):
                    layers[prefix][name[len(prefix):]] = entry.file_size
                    break
        blockers = []
        if duplicates:
            blockers.append('Duplicate archive entry names require manual review.')
        if unsafe:
            blockers.append('Unsafe archive paths require manual review.')
        if names[BOOT] != 1:
            blockers.append('Expected exactly one M30 boot image.')
            boot = None
        else:
            entry = archive.getinfo(BOOT)
            with archive.open(entry) as stream:
                boot = {'path': BOOT, 'bytes': entry.file_size, 'sha256': hash_stream(stream)}
        for prefix, layer in layers.items():
            if not layer:
                blockers.append(f'Missing or empty expected layer: {prefix}')
        overwritten = {}
        seen = set()
        for prefix in PREFIXES:
            overwritten[prefix] = len(seen.intersection(layers[prefix]))
            seen.update(layers[prefix])
        blockers.append('Archive identity, Android 15 compatibility, permissions, symlinks and SELinux remain unverified.')
        return {'archive_bytes': path.stat().st_size, 'archive_sha256': archive_sha,
                'scope': 'inventory only; not a ROM, extraction, compatibility test or flash authorization',
                'boot': boot,
                'layers_in_installer_order': [
                    {'prefix': prefix, 'files': len(layers[prefix]),
                     'uncompressed_bytes': sum(layers[prefix].values()),
                     'paths_overlapping_earlier_layers': overwritten[prefix]}
                    for prefix in PREFIXES],
                'duplicate_names': duplicates, 'unsafe_paths': unsafe, 'blockers': blockers}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    try:
        report = inspect(args.archive)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError, EOFError) as exc:
        print(f'archive inspection failed: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 1  # Inventory cannot approve a build or flash.


if __name__ == '__main__':
    sys.exit(main())
