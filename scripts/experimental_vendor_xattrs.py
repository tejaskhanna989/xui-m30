#!/usr/bin/env python3
"""Write planned vendor xattrs into a disposable, unmounted ext4 image.

The plan is an unverified static interpretation of TreeUI installer rules.
Only regular files and directories are handled. Symlink attributes and paths
without plan entries remain unresolved. This does not validate SELinux policy,
Android compatibility, or permit flashing. Never run on a device/block node.
"""
import argparse
import json
import re
import shutil
import stat
import struct
import subprocess
import tempfile
from pathlib import Path
from stage_treeui import safe_relative

LABEL = re.compile(r'u:object_r:[A-Za-z0-9_]+:s[0-9]+(?:[:c0-9.,-]+)?\Z')


def capability(value):
    if type(value) is not int or value < 0 or value >= 1 << 64:
        raise ValueError('invalid capability mask')
    return struct.pack('<IIIII', 0x02000001, value & 0xffffffff, 0,
                       value >> 32, 0)


def debugfs(exe, image, request, write=False):
    cmd = [exe]
    if write:
        cmd.append('-w')
    cmd += ['-R', request, str(image)]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    errors = result.stderr.decode('utf-8', errors='replace').splitlines()
    # debugfs returns status zero for many command errors, so validate stderr.
    errors = [line for line in errors if not line.startswith('debugfs ')]
    if errors or result.stdout:
        raise ValueError('debugfs failure: '+repr((errors, result.stdout[:300])))


def apply(image, plan, exe='debugfs'):
    if image.is_symlink() or not stat.S_ISREG(image.stat().st_mode):
        raise ValueError('image must be an ordinary, non-symlink file')
    counts = {'labels_set_verified': 0, 'capabilities_set_verified': 0,
              'zero_capabilities_skipped': 0, 'symlinks_skipped': 0,
              'uncovered_paths': len(plan['uncovered_paths']),
              'unmatched_rules': len(plan['unmatched_rules'])}
    with tempfile.TemporaryDirectory(prefix='xui-xattr-') as tmp:
        value_file = Path(tmp)/'value'
        readback = Path(tmp)/'readback'
        for relative, entry in sorted(plan['plan'].items()):
            safe_relative(relative)
            if any(c in relative for c in ('"', '\\', '\n', '\r', '\x00')):
                raise ValueError('unsafe debugfs path')
            attrs = entry['attrs']
            if entry['type'] == 'symlink':
                counts['symlinks_skipped'] += 1
                continue
            if entry['type'] not in ('file', 'directory'):
                raise ValueError('unsupported plan file type')
            values = []
            if 'selabel' in attrs:
                label = attrs['selabel']
                if not isinstance(label, str) or not LABEL.fullmatch(label):
                    raise ValueError('unsupported selabel')
                values.append(('security.selinux', label.encode() + b'\0', 'labels_set_verified'))
            if 'capabilities' in attrs:
                mask = attrs['capabilities']
                if type(mask) is not int or not 0 <= mask < 1 << 64:
                    raise ValueError('invalid capability mask')
                if mask:
                    values.append(('security.capability', capability(mask), 'capabilities_set_verified'))
                else:
                    counts['zero_capabilities_skipped'] += 1
            for name, data, count in values:
                value_file.write_bytes(data)
                readback.unlink(missing_ok=True)
                # Relative paths are quoted and values use files, not shell input.
                debugfs(exe, image, f'ea_set -f {value_file} "/{relative}" {name}', True)
                debugfs(exe, image, f'ea_get -f {readback} "/{relative}" {name}')
                if not readback.exists() or readback.read_bytes() != data:
                    raise ValueError('xattr readback mismatch: '+relative+' '+name)
                counts[count] += 1
    return {'classification': 'NON-FLASHABLE EXPERIMENT', 'scope': __doc__.strip(), 'counts': counts}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('image', type=Path)
    p.add_argument('plan', type=Path)
    p.add_argument('report', type=Path)
    args = p.parse_args()
    exe = shutil.which('debugfs') or '/usr/sbin/debugfs'
    result = apply(args.image, json.loads(args.plan.read_text()), exe)
    args.report.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
