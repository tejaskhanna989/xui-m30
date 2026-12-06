#!/usr/bin/env python3
"""Inspect donor runtime/VNDK APEX payloads, mounted read-only; not a linker test.

Runs only on an isolated CI runner with root privileges. Never executes the
APEX contents and does not write to the mounted filesystem or any device.
"""
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from vendor_abi_scan import providers

MAX_PAYLOAD = 1024 * 1024 * 1024


def main():
    root, output = Path(sys.argv[1]), Path(sys.argv[2])
    apex_dir = root / 'system/apex'
    if not apex_dir.is_dir():
        apex_dir = root / 'apex'
    entries, all_providers = [], set()
    if apex_dir.is_dir():
        for apex in sorted(apex_dir.iterdir()):
            if not apex.name.startswith(('com.android.runtime', 'com.android.vndk')):
                continue
            item = {'name': apex.name, 'status': 'uninspected'}
            entries.append(item)
            if apex.is_symlink():
                item['status'] = 'symlink not followed'
                continue
            if not apex.is_file() or apex.suffix != '.apex':
                item['status'] = 'unsupported type (possibly compressed apex)'
                continue
            try:
                with tempfile.TemporaryDirectory(prefix='xui-apex-') as tmp:
                    temp = Path(tmp); payload = temp / 'payload.img'; mount = temp / 'mount'; mount.mkdir()
                    with zipfile.ZipFile(apex) as z:
                        matches = [i for i in z.infolist() if i.filename == 'apex_payload.img']
                        if len(matches) != 1 or matches[0].file_size > MAX_PAYLOAD:
                            raise ValueError('missing, duplicate or oversized payload')
                        with z.open(matches[0]) as source, payload.open('xb') as dest:
                            while data := source.read(1024 * 1024):
                                dest.write(data)
                    subprocess.run(['mount', '-o', 'loop,ro,nosuid,nodev,noexec', str(payload), str(mount)], check=True, capture_output=True, text=True)
                    try:
                        found = providers(mount)
                        all_providers.update(tuple(x) for x in found)
                        item.update(status='inspected', provider_count=len(found))
                    finally:
                        subprocess.run(['umount', str(mount)], check=True, capture_output=True, text=True)
            except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as exc:
                item.update(status='error', error=str(exc))
    result = {'providers': sorted(all_providers), 'apexes': entries,
              'scope': 'runtime/VNDK APEX regular ELF names only, no linker namespace or ABI validation'}
    output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
