#!/usr/bin/env python3
"""Inspect PITs in a Samsung firmware ZIP without writing firmware or contacting a device.

Numeric fields are raw PIT words, not verified partition capacities. An included
PIT is a firmware reference and is not evidence of the live device layout.
"""
import argparse
import hashlib
import json
import struct
import tarfile
import zipfile
from pathlib import Path

MAX_PIT = 1024 * 1024


def parse_pit(data):
    if len(data) < 28 or len(data) > MAX_PIT:
        raise ValueError('invalid PIT length')
    magic, count = struct.unpack_from('<II', data)
    if magic != 0x12349876 or count > 512 or 28 + count * 132 > len(data):
        raise ValueError('invalid PIT header or truncated entries')
    entries = []
    for index in range(count):
        chunk = data[28 + index * 132:28 + (index + 1) * 132]
        words = struct.unpack_from('<9I', chunk)
        name = chunk[36:68].split(b'\0', 1)[0].decode('ascii', errors='strict')
        filename = chunk[68:100].split(b'\0', 1)[0].decode('ascii', errors='strict')
        if name.upper() in ('SYSTEM', 'VENDOR', 'BOOT', 'PRODUCT', 'USERDATA'):
            entries.append({'name': name, 'filename': filename, 'binary_type': words[0],
                            'device_type': words[1], 'identifier': words[2],
                            'block_size_or_offset_raw': words[5], 'block_count_raw': words[6]})
    return {'sha256': hashlib.sha256(data).hexdigest(), 'entry_count': count,
            'relevant_entries': entries}


def inspect(path):
    results = []
    with zipfile.ZipFile(path) as archive:
        members = [m for m in archive.infolist() if Path(m.filename).name.startswith('CSC_')
                   and Path(m.filename).name.endswith(('.tar.md5', '.tar'))]
        if not members:
            raise ValueError('no CSC tar found')
        for member in members:
            with archive.open(member) as stream, tarfile.open(fileobj=stream, mode='r|*') as tar:
                for item in tar:
                    if not item.name.lower().endswith('.pit') or not item.isfile():
                        continue
                    if item.size > MAX_PIT:
                        raise ValueError('PIT exceeds limit')
                    f = tar.extractfile(item)
                    if f is None:
                        raise ValueError('could not read PIT')
                    data = f.read(MAX_PIT + 1)
                    if len(data) != item.size:
                        raise ValueError('PIT length mismatch')
                    results.append({'archive_member': member.filename, 'pit_name': item.name,
                                    **parse_pit(data)})
    if not results:
        raise ValueError('no PIT found in CSC tar')
    return {'scope': __doc__.strip(), 'pits': results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('firmware', type=Path)
    p.add_argument('report', type=Path)
    args = p.parse_args()
    args.report.write_text(json.dumps(inspect(args.firmware), indent=2) + '\n')


if __name__ == '__main__':
    main()
