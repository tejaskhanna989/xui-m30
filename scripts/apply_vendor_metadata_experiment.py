#!/usr/bin/env python3
"""Apply ONLY planned uid/gid/mode to a disposable TreeUI vendor staging tree.

The static plan does not model installer control flow. Symlinks, capabilities,
SELinux and paths without applicable attributes are not handled. Output remains
NON-FLASHABLE. Never run this against a mounted phone or production filesystem.
"""
import argparse
import json
import os
import stat
from pathlib import Path

from stage_treeui import safe_relative


def apply(root, plan):
    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK
    rootfd = os.open(root, flags | os.O_DIRECTORY)
    counts = {'regular_or_directory_applied': 0, 'symlinks_skipped': 0,
              'no_posix_attributes': 0, 'capability_rules_unapplied': 0,
              'selabel_rules_unapplied': 0}
    try:
        for relative, entry in sorted(plan['plan'].items()):
            parts = safe_relative(relative).parts
            attrs = entry['attrs']
            counts['capability_rules_unapplied'] += int('capabilities' in attrs)
            counts['selabel_rules_unapplied'] += int('selabel' in attrs)
            if entry['type'] == 'symlink':
                counts['symlinks_skipped'] += 1
                continue
            if entry['type'] not in ('file', 'directory'):
                raise ValueError('unsupported plan file type')
            fd = os.dup(rootfd)
            try:
                for component in parts[:-1]:
                    child = os.open(component, flags | os.O_DIRECTORY, dir_fd=fd)
                    os.close(fd)
                    fd = child
                child = os.open(parts[-1], flags, dir_fd=fd)
                os.close(fd)
                fd = child
                st = os.fstat(fd)
                if (entry['type'] == 'file' and not stat.S_ISREG(st.st_mode) or
                        entry['type'] == 'directory' and not stat.S_ISDIR(st.st_mode)):
                    raise ValueError('plan type mismatch: '+relative)
                for key in ('uid', 'gid', 'mode'):
                    if key in attrs and (type(attrs[key]) is not int or attrs[key] < 0):
                        raise ValueError('invalid metadata: '+relative)
                if 'uid' in attrs or 'gid' in attrs:
                    os.fchown(fd, attrs.get('uid', -1), attrs.get('gid', -1))
                if 'mode' in attrs:
                    if attrs['mode'] > 0o7777:
                        raise ValueError('invalid mode: '+relative)
                    os.fchmod(fd, attrs['mode'])
                after = os.fstat(fd)
                for key, actual in [('uid', after.st_uid), ('gid', after.st_gid),
                                    ('mode', stat.S_IMODE(after.st_mode))]:
                    if key in attrs and attrs[key] != actual:
                        raise ValueError('metadata verification failed: '+relative+' '+key)
                if any(k in attrs for k in ('uid','gid','mode')):
                    counts['regular_or_directory_applied'] += 1
                else:
                    counts['no_posix_attributes'] += 1
            finally:
                os.close(fd)
    finally:
        os.close(rootfd)
    return {'classification': 'NON-FLASHABLE PARTIAL METADATA EXPERIMENT',
            'scope': __doc__.strip(), 'counts': counts,
            'unmatched_rule_count': len(plan['unmatched_rules']),
            'uncovered_path_count': len(plan['uncovered_paths'])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', type=Path, help='disposable directory created by stage_treeui.py')
    p.add_argument('plan', type=Path)
    p.add_argument('report', type=Path)
    args = p.parse_args()
    if not (args.stage / 'NOT_FLASHABLE.json').is_file():
        raise ValueError('expected disposable TreeUI staging directory')
    result = apply(args.stage / 'vendor', json.loads(args.plan.read_text()))
    args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
