#!/usr/bin/env python3
"""Read-only APK directory sizing and manifest triage, not a debloat allowlist.

App sizes can overlap through hardlinks; manifest dependencies are incomplete.
No package here is declared safe to remove or sufficient for a bootable system.
"""
import argparse
import json
import os
import re
import stat
import subprocess
from pathlib import Path

PACKAGE = re.compile(r"^package: name='([^']+)'", re.M)
LIBRARIES = re.compile(r"^uses-library(?:-not-required)?:'([^']+)'", re.M)


def read_badging(apk, tool):
    try:
        r = subprocess.run([tool, 'dump', 'badging', str(apk)], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'status': 'error', 'error': str(exc)[:300]}
    if r.returncode:
        return {'status': 'error', 'error': r.stderr.decode('utf8', 'replace')[:300]}
    text = r.stdout.decode('utf8', 'replace')
    match = PACKAGE.search(text)
    return {'status': 'ok' if match else 'missing_package',
            'package': match.group(1) if match else None,
            'uses_libraries': sorted(set(LIBRARIES.findall(text)))}


def inventory(root, label, tool='aapt'):
    root = Path(root).resolve(strict=True)
    prefixes = ('system/app', 'system/priv-app', 'system/system_ext/app',
                'system/system_ext/priv-app') if label == 'system' else ('app', 'priv-app')
    apps, errors = [], []
    for prefix in prefixes:
        base = root.joinpath(prefix)
        # Reject intermediate or final symlinks; do not inspect outside this image.
        p = root
        unsafe = False
        for component in prefix.split('/'):
            p = p/component
            if p.is_symlink(): unsafe = True; break
        if unsafe:
            errors.append({'path': prefix, 'error': 'symlink in prefix'})
            continue
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            if child.is_symlink() or not child.is_dir():
                continue
            total, apks, seen = 0, [], set()
            for directory, dirs, files in os.walk(child, followlinks=False):
                dirs[:] = [d for d in dirs if not (Path(directory)/d).is_symlink()]
                for filename in files:
                    path = Path(directory)/filename
                    s = path.lstat()
                    if not stat.S_ISREG(s.st_mode):
                        continue
                    key = (s.st_dev, s.st_ino)
                    if key not in seen:
                        seen.add(key); total += s.st_blocks * 512
                    if filename.lower().endswith('.apk'):
                        apks.append({'path': path.relative_to(root).as_posix(),
                                     'badging': read_badging(path, tool)})
            apps.append({'directory': child.relative_to(root).as_posix(),
                         'allocated_bytes_within_directory': total, 'apks': apks})
    return {'partition': label, 'scope': __doc__.strip(), 'apps': apps, 'errors': errors}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path); p.add_argument('partition', choices=['system', 'product'])
    p.add_argument('report', type=Path); p.add_argument('--aapt', default='aapt')
    args = p.parse_args()
    args.report.write_text(json.dumps(inventory(args.root,args.partition,args.aapt), indent=2)+'\n')


if __name__ == '__main__': main()
