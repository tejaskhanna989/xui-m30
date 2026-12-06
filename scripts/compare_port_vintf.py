#!/usr/bin/env python3
"""Compare inventoried HAL names, not Android VINTF compatibility.

An exploratory prioritization report only: does not evaluate FCM level
selection, HAL versions, interfaces, instances, override semantics, optionality,
APEX declarations or runtime services. Use Android checkvintf for a verdict.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path


def compare(donor, treeui):
    manifests = [f for f in treeui['files'] if f['root'] == 'manifest' and
                 f['path'].startswith('etc/vintf/manifest') and f['type'] in (None, 'device')]
    roots = [f for f in manifests if f['path'] == 'etc/vintf/manifest.xml']
    if len(roots) != 1:
        raise ValueError('expected exactly one TreeUI root vendor manifest')
    vendors = defaultdict(set)
    for file in manifests:
        for hal in file['hals']:
            if hal['name']:
                vendors[hal['name']].add(hal['format'])
    matrices = []
    for file in donor['vintf']:
        if file['root'] != 'compatibility-matrix' or file['type'] != 'framework':
            continue
        rows = []
        for hal in file.get('hals', []):
            if not hal['name']:
                continue
            provided = sorted(vendors.get(hal['name'], set()))
            kind = 'same-name-and-format' if hal['format'] in provided else 'same-name-other-format' if provided else 'not-declared-by-name'
            rows.append({'name': hal['name'], 'format': hal['format'], 'optional': hal.get('optional'),
                         'vendor_formats': provided, 'name_comparison': kind})
        matrices.append({'path': file['path'], 'level': file['level'], 'sha256': file['sha256'], 'entries': rows})
    if not matrices:
        raise ValueError('no donor framework matrices')
    return {'scope': __doc__.strip(), 'treeui_target_level': roots[0]['target_level'],
            'treeui_root_source': roots[0]['source'], 'vendor_manifest_files': len(manifests),
            'matrices': matrices}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('donor', type=Path)
    parser.add_argument('treeui', type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(json.loads(args.donor.read_text()), json.loads(args.treeui.read_text())), indent=2))


if __name__ == '__main__':
    main()
