#!/usr/bin/env python3
"""Read-only inspection of extracted donor system and target vendor trees.

This does not construct or validate a ROM. Inputs must be regular, extracted
files, not devices or live mounts. The optional image size check understands
Android sparse headers, but does not validate the sparse chunk stream.
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

SPARSE_MAGIC = 0xED26FF3A
MAX_XML_BYTES = 8 * 1024 * 1024


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def image_size(path):
    if not path.is_file():
        raise ValueError('image is not a regular file')
    size = path.stat().st_size
    with path.open('rb') as stream:
        header = stream.read(28)
    if len(header) >= 4 and struct.unpack_from('<I', header)[0] == SPARSE_MAGIC:
        if len(header) < 28:
            raise ValueError('truncated sparse header')
        _, major, _, file_hdr, chunk_hdr, block, blocks, _, _ = struct.unpack('<I4H4I', header)
        if major != 1 or file_hdr < 28 or chunk_hdr < 12 or not block or block % 4 or file_hdr > size:
            raise ValueError('invalid or unsupported sparse header')
        return {'format': 'android-sparse', 'file_bytes': size,
                'expanded_bytes': block * blocks,
                'note': 'Header only; sparse chunks and filesystem are not validated.'}
    return {'format': 'raw', 'file_bytes': size, 'expanded_bytes': size}


def properties(root):
    # Donors may be supplied either as an extracted system partition or its
    # system-as-root parent. Do not recursively read unrelated/private files.
    result = {}
    sources = []
    for name in ('build.prop', 'system/build.prop', 'etc/build.prop', 'system/etc/build.prop'):
        path = root / name
        if path.is_file():
            sources.append(name)
            for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    if key.startswith(('ro.build.version.', 'ro.build.fingerprint',
                                       'ro.vendor.build.version.', 'ro.vendor.build.fingerprint',
                                       'ro.product.first_api_level', 'ro.build.version.oneui')):
                        result[key.strip()] = value.strip()
    return result, sources


def vintf_files(root):
    results = []
    for relative in ('etc/vintf', 'system/etc/vintf'):
        base = root / relative
        if not base.is_dir():
            continue
        for path in sorted(base.rglob('*.xml')):
            if not path.is_file():
                continue
            item = {'path': path.relative_to(root).as_posix(), 'bytes': path.stat().st_size,
                    'sha256': sha256(path)}
            try:
                if item['bytes'] > MAX_XML_BYTES:
                    raise ValueError('XML exceeds size limit')
                xml = ET.parse(path).getroot()
                item.update(root=xml.tag, type=xml.get('type'), level=xml.get('level'),
                            target_level=xml.get('target-level'))
            except (ET.ParseError, ValueError) as exc:
                item['error'] = str(exc)
            results.append(item)
    return results


def inspect(root):
    if not root.is_dir():
        raise ValueError(f'not a directory: {root}')
    props, sources = properties(root)
    return {'properties': props, 'property_files': sources, 'vintf': vintf_files(root)}


def preflight(system, vendor, image=None, capacity=None):
    donor = inspect(system)
    target = inspect(vendor)
    blockers = []
    props = donor['properties']
    if props.get('ro.build.version.sdk') != '35' or props.get('ro.build.version.release') != '15':
        blockers.append('Donor Android 15 / SDK 35 is not confirmed by system build properties.')
    if not props.get('ro.build.version.oneui'):
        blockers.append('Donor One UI version property is missing; One UI 7 is not confirmed.')
    # Samsung encodes One UI 7 as 70000; require explicit identification.
    elif props['ro.build.version.oneui'] != '70000':
        blockers.append('Donor One UI property is not 70000; One UI 7 is not confirmed.')
    if not any(x.get('root') == 'compatibility-matrix' and x.get('type') == 'framework' for x in donor['vintf']):
        blockers.append('No system framework compatibility matrix found; product/system_ext matrices must also be collected where applicable.')
    if not any(x.get('root') == 'manifest' and x.get('type') == 'device' for x in target['vintf']):
        blockers.append('No target device vendor VINTF manifest found.')
    if not target['property_files']:
        blockers.append('Target vendor build properties missing; firmware provenance is unknown.')
    if any('error' in x for x in donor['vintf'] + target['vintf']):
        blockers.append('At least one VINTF XML file could not be parsed.')
    result = {'scope': 'read-only input inventory; NOT a compatibility check or flash authorization',
              'donor_system': donor, 'target_vendor': target}
    if image is not None:
        result['system_image'] = image_size(image)
        result['system_image']['sha256'] = sha256(image)
        if capacity is None:
            blockers.append('System partition capacity is unknown.')
        elif result['system_image']['expanded_bytes'] > capacity:
            blockers.append('Expanded system image exceeds supplied partition capacity.')
        else:
            result['system_image']['capacity_bytes'] = capacity
    else:
        blockers.append('No candidate system image supplied; partition fit cannot be assessed.')
    blockers.append('Actual assembled framework/vendor VINTF and SELinux compatibility have not been validated.')
    result['blockers'] = blockers
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--system', type=Path, required=True, help='extracted donor system tree')
    parser.add_argument('--vendor', type=Path, required=True, help='extracted target vendor tree')
    parser.add_argument('--system-image', type=Path, help='offline system image, raw or Android sparse')
    parser.add_argument('--system-capacity', type=int, help='verified system partition size in bytes')
    args = parser.parse_args()
    if args.system_capacity is not None and (args.system_capacity <= 0 or not args.system_image):
        parser.error('--system-capacity must be positive and requires --system-image')
    try:
        report = preflight(args.system, args.vendor, args.system_image, args.system_capacity)
    except (OSError, ValueError) as exc:
        print(f'preflight error: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    # Always nonzero: this tool alone cannot establish compatibility.
    return 1


if __name__ == '__main__':
    sys.exit(main())
