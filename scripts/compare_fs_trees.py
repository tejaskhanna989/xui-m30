#!/usr/bin/env python3
"""Compare two offline filesystem trees without following symlinks.

Checks paths, file types, mode, uid/gid, mtime, symlink targets, file contents,
all readable xattrs and hardlink relationships. Extra root lost+found can be
ignored. Equal output is not Android compatibility or flash authorization.
"""
import argparse
import hashlib
import json
import os
import stat
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def snapshot(root, ignore_lost_found=False):
    root = root.resolve(strict=True)
    result, errors, links = {}, [], {}
    def visit(path, rel):
        if ignore_lost_found and (rel == 'lost+found' or rel.startswith('lost+found/')):
            return
        try:
            s = path.lstat()
            item = {'type': stat.S_IFMT(s.st_mode), 'mode': stat.S_IMODE(s.st_mode),
                    'uid': s.st_uid, 'gid': s.st_gid, 'mtime_ns': s.st_mtime_ns}
            attrs = {}
            for name in sorted(os.listxattr(path, follow_symlinks=False)):
                attrs[name] = hashlib.sha256(os.getxattr(path, name, follow_symlinks=False)).hexdigest()
            item['xattrs'] = attrs
            if stat.S_ISREG(s.st_mode):
                item.update(size=s.st_size, sha256=sha256(path))
                if s.st_nlink > 1:
                    links.setdefault((s.st_dev, s.st_ino), []).append(rel)
            elif stat.S_ISLNK(s.st_mode):
                item['target'] = os.readlink(path)
            elif stat.S_ISCHR(s.st_mode) or stat.S_ISBLK(s.st_mode):
                item['rdev'] = s.st_rdev
            result[rel] = item
            if stat.S_ISDIR(s.st_mode):
                for entry in sorted(os.scandir(path), key=lambda x: x.name):
                    visit(Path(entry.path), entry.name if rel == '.' else rel + '/' + entry.name)
        except OSError as exc:
            errors.append({'path': rel, 'error': str(exc)})
    visit(root, '.')
    hardlinks = sorted(sorted(v) for v in links.values() if len(v) > 1)
    return result, errors, hardlinks


def compare(source, candidate):
    a, errors_a, links_a = snapshot(source)
    b, errors_b, links_b = snapshot(candidate, ignore_lost_found=True)
    missing = sorted(a.keys() - b.keys())
    extra = sorted(b.keys() - a.keys())
    changed = []
    for name in sorted(a.keys() & b.keys()):
        fields = sorted(k for k in a[name].keys() | b[name].keys() if a[name].get(k) != b[name].get(k))
        if fields:
            changed.append({'path': name, 'fields': fields})
    return {'scope': 'offline filesystem tree comparison only; not a boot or flash safety validation',
            'source_entries': len(a), 'candidate_entries': len(b),
            'missing_count': len(missing), 'extra_count': len(extra), 'changed_count': len(changed),
            'source_errors': errors_a[:100], 'candidate_errors': errors_b[:100],
            'source_error_count': len(errors_a), 'candidate_error_count': len(errors_b),
            'hardlink_groups_match': links_a == links_b,
            'missing_sample': missing[:200], 'extra_sample': extra[:200], 'changed_sample': changed[:200],
            'equivalent': not (missing or extra or changed or errors_a or errors_b or links_a != links_b)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path); p.add_argument('candidate', type=Path); p.add_argument('--report', type=Path, required=True)
    args = p.parse_args()
    report = compare(args.source, args.candidate)
    args.report.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    return 0 if report['equivalent'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
