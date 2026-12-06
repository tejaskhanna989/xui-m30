#!/usr/bin/env python3
"""Stream only super.img.lz4 from an offline Samsung firmware ZIP to lz4.

No device access, no execution of firmware content, no AP extraction to disk.
"""
import argparse
import hashlib
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path


def extract(archive, output, expected_sha256, ap_prefix="AP_A556BXXU7BYDB"):
    digest = hashlib.sha256()
    with archive.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    if digest.hexdigest() != expected_sha256.lower():
        raise ValueError('firmware archive SHA256 mismatch')
    if not ap_prefix.startswith('AP_') or not ap_prefix.isascii() or not ap_prefix.replace('_', '').isalnum():
        raise ValueError('invalid AP prefix')
    if output.exists():
        raise ValueError('output already exists')
    found = False
    try:
        with zipfile.ZipFile(archive) as z:
            entries = [i for i in z.infolist() if i.filename.split('/')[-1].startswith(ap_prefix) and i.filename.endswith('.tar.md5')]
            if len(entries) != 1:
                raise ValueError('expected exactly one matching AP')
            with z.open(entries[0]) as source, tarfile.open(fileobj=source, mode='r|') as tar:
                for member in tar:
                    if member.name == 'super.img.lz4':
                        if found or not member.isfile():
                            raise ValueError('invalid or duplicate super image')
                        found = True
                        child = subprocess.Popen(['lz4', '-d', '--sparse', '-', str(output)], stdin=subprocess.PIPE)
                        try:
                            with tar.extractfile(member) as image:
                                for data in iter(lambda: image.read(1024 * 1024), b''):
                                    child.stdin.write(data)
                        finally:
                            child.stdin.close()
                            status = child.wait()
                        if status:
                            raise ValueError('lz4 decompression failed')
        if not found:
            raise ValueError('AP does not contain super.img.lz4')
    except BaseException:
        output.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--ap-prefix', default='AP_A556BXXU7BYDB', help='expected AP entry prefix')
    args = parser.parse_args()
    try:
        extract(args.archive, args.output, args.sha256, args.ap_prefix)
    except (OSError, ValueError, tarfile.TarError, zipfile.BadZipFile) as exc:
        print(f'extraction failed: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
