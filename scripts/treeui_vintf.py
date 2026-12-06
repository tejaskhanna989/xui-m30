#!/usr/bin/env python3
"""Inventory the M305 TreeUI VINTF files after the three installer overlays.

Reads only XML and does not extract ZIP paths to disk or execute the installer.
The view is limited to VINTF XML; installer symlinks, properties, AROMA options,
sepolicy and other modifications are not modeled. Not a checkvintf verdict.
"""
import argparse
import hashlib
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

LAYERS = ('vendor/', 'device/m30/vendor/', 'device/newhwc/vendor/')
MAX_XML = 8 * 1024 * 1024


def inventory(archive, expected):
    h = hashlib.sha256()
    with archive.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    if h.hexdigest() != expected.lower():
        raise ValueError('TreeUI archive SHA256 mismatch')
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        paths = [x.filename for x in infos]
        if len(paths) != len(set(paths)):
            raise ValueError('duplicate ZIP entries')
        selected = {}
        overwrites = []
        for layer in LAYERS:
            for item in infos:
                name = item.filename
                if not name.startswith(layer) or item.is_dir():
                    continue
                rel = name[len(layer):]
                if not ((rel.startswith('etc/vintf/') or rel == 'manifest.xml') and rel.endswith('.xml')):
                    continue
                if '..' in Path(rel).parts or item.file_size > MAX_XML:
                    raise ValueError('unsafe or oversized VINTF input')
                if rel in selected:
                    overwrites.append({'path': rel, 'previous': selected[rel][0], 'replacement': name})
                selected[rel] = (name, item)
        files = []
        for rel, (source, item) in sorted(selected.items()):
            data = z.read(item)
            root = ET.fromstring(data)
            files.append({'path': rel, 'source': source, 'sha256': hashlib.sha256(data).hexdigest(),
                          'root': root.tag, 'type': root.get('type'), 'target_level': root.get('target-level'),
                          'hals': [{'name': h.findtext('name'), 'format': h.get('format', 'hidl'),
                                    'versions': [v.text for v in h.findall('version') if v.text],
                                    'interfaces': [{'name': i.findtext('name'),
                                        'instances': [n.text for n in i.findall('instance') if n.text]} for i in h.findall('interface')],
                                    'fqnames': [f.text for f in h.findall('fqname') if f.text]}
                                   for h in root.findall('hal')]})
        if not any(f['path'] == 'etc/vintf/manifest.xml' and f['root'] == 'manifest' for f in files):
            raise ValueError('vendor root manifest missing')
    return {'scope': 'VINTF XML overlay inventory only; not assembled vendor, checkvintf or boot validation',
            'layers': list(LAYERS), 'overwrites': overwrites, 'files': files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--sha256', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(inventory(args.archive, args.sha256), indent=2))
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(f'inventory failed: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
