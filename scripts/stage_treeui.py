#!/usr/bin/env python3
"""Build a non-flashable M305 TreeUI vendor staging directory from a ROM ZIP.

Copies regular ZIP files from the selected vendor overlays and the M30 boot
image, and applies the simple vendor symlink declarations from the installer.
Ownership, capabilities and SELinux labels are NOT applied. Never use the output as an image or flash it to a device.
"""
import argparse
import hashlib
import json
import re
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath

LAYERS = ('vendor/', 'device/m30/vendor/', 'device/newhwc/vendor/')
LINK = re.compile(r'^\s*symlink\("([^"\\]*)",\s*file_getprop\("/tmp/vendor\.cfg",\s*"vendordir"\)\s*\+\s*"(/[^"\\]+)"\);\s*$')


def vendor_links(script):
    links = []
    seen = set()
    for line in script.splitlines():
        if not line.strip().startswith('symlink(') or 'vendordir' not in line:
            continue
        match = LINK.fullmatch(line)
        if not match:
            raise ValueError('unsupported vendor symlink declaration')
        target, dest = match.groups()
        rel = str(safe_relative(dest[1:]))
        if not target or rel in seen:
            raise ValueError('empty or duplicate vendor symlink')
        seen.add(rel)
        links.append((rel, target))
    return links


def digest_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def safe_relative(name):
    if not name or name.startswith('/') or '\\' in name or '\x00' in name:
        raise ValueError('unsafe ZIP path')
    parts = name.split('/')
    if any(p in ('', '.', '..') for p in parts):
        raise ValueError('unsafe ZIP path')
    return PurePosixPath(name)


def stage(archive, output, expected_hash):
    if digest_file(archive) != expected_hash.lower():
        raise ValueError('archive SHA256 mismatch')
    if output.exists():
        raise ValueError('output already exists')
    # Build a final file map first. Never follow archive-supplied symlinks.
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        names = [i.filename for i in entries]
        if len(names) != len(set(names)):
            raise ValueError('duplicate ZIP entry')
        selected = {}
        overrides = 0
        skipped_links = []
        directories = set()
        for prefix in LAYERS:
            count = 0
            for info in entries:
                if not info.filename.startswith(prefix):
                    continue
                suffix = info.filename[len(prefix):]
                if not suffix:
                    continue
                if info.is_dir():
                    directories.add(str(safe_relative(suffix.rstrip('/'))))
                    continue
                rel = str(safe_relative(suffix))
                mode = (info.external_attr >> 16) & 0xffff
                kind = stat.S_IFMT(mode)
                if kind not in (0, stat.S_IFREG, stat.S_IFLNK):
                    raise ValueError(f'unsupported ZIP entry type: {info.filename}')
                if rel in selected:
                    overrides += 1
                selected[rel] = (info, kind)
                count += 1
            if not count:
                raise ValueError(f'missing overlay {prefix}')
        if 'boot/m30lte.img' not in names:
            raise ValueError('missing M30 boot image')
        script = z.read('META-INF/com/google/android/updater-script').decode('utf-8')
        links = vendor_links(script)
        if not links:
            raise ValueError('no installer vendor symlinks found')
        output.mkdir(parents=True)
        try:
            vendor = output / 'vendor'
            vendor.mkdir()
            for rel in sorted(directories, key=lambda p: (p.count('/'), p)):
                vendor.joinpath(*PurePosixPath(rel).parts).mkdir(parents=True, exist_ok=True)
            for rel, (info, kind) in sorted(selected.items()):
                if kind == stat.S_IFLNK:
                    skipped_links.append(rel)
                    continue
                dest = vendor.joinpath(*PurePosixPath(rel).parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as source, dest.open('xb') as target:
                    shutil.copyfileobj(source, target, length=1024 * 1024)
            # Add links last, without ever following an earlier symlink as a parent.
            for rel, link_target in links:
                dest = vendor.joinpath(*PurePosixPath(rel).parts)
                for parent in dest.relative_to(vendor).parents:
                    if parent == PurePosixPath('.'):
                        continue
                    if (vendor / parent).is_symlink():
                        raise ValueError('symlink destination has symlink parent')
                dest.parent.mkdir(parents=True, exist_ok=True)
                if dest.is_symlink() or dest.is_file():
                    dest.unlink()
                elif dest.exists():
                    raise ValueError('symlink destination is a directory')
                dest.symlink_to(link_target)
            with z.open('boot/m30lte.img') as source, (output / 'boot.img').open('xb') as target:
                shutil.copyfileobj(source, target, length=1024 * 1024)
            summary = {'classification': 'INCOMPLETE NON-FLASHABLE STAGING ONLY',
                       'source_archive_sha256': expected_hash.lower(),
                       'boot_sha256': digest_file(output / 'boot.img'),
                       'vendor_file_count': len(selected) - len(skipped_links),
                       'explicit_archive_directories': len(directories),
                       'overlay_replacements': overrides, 'installer_symlink_count': len(links),
                       'skipped_archive_symlinks': skipped_links,
                       'missing': ['ownership, capabilities, SELinux labels and other installer metadata', 'Android 15 system integration',
                                   'SELinux policy and VINTF validation', 'partition size and boot tests']}
            (output / 'NOT_FLASHABLE.json').write_text(json.dumps(summary, indent=2) + '\n')
            return summary
        except BaseException:
            shutil.rmtree(output)
            raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--sha256', required=True)
    args = p.parse_args()
    print(json.dumps(stage(args.archive, args.output, args.sha256), indent=2))


if __name__ == '__main__':
    main()
