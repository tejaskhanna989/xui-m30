#!/usr/bin/env python3
"""Summarize VINTF metadata on a read-only mounted donor partition."""
import hashlib
import json
import sys
from pathlib import Path
import xml.etree.ElementTree as ET


def inspect(root, label):
    root = root.resolve(strict=True)
    results = []
    for rel in ('etc/vintf', 'system/etc/vintf'):
        base = root / rel
        if not base.is_dir() or not base.resolve().is_relative_to(root):
            continue
        for path in sorted(base.rglob('*.xml')):
            if not path.is_file() or not path.resolve().is_relative_to(root):
                continue
            if path.stat().st_size > 8 * 1024 * 1024:
                raise ValueError(f'VINTF file too large: {path}')
            data = path.read_bytes()
            xml = ET.fromstring(data)
            results.append({'path': str(path.relative_to(root)), 'sha256': hashlib.sha256(data).hexdigest(),
                            'root': xml.tag, 'type': xml.get('type'), 'level': xml.get('level'),
                            'hal_names': sorted({h.findtext('name') for h in xml.findall('hal') if h.findtext('name')}),
                            'hals': [{'name': h.findtext('name'), 'format': h.get('format', 'hidl'),
                                      'versions': [v.text for v in h.findall('version') if v.text],
                                      'optional': h.get('optional'),
                                      'interfaces': [{'name': i.findtext('name'),
                                          'instances': [n.text for n in i.findall('instance') if n.text],
                                          'regex_instances': [n.text for n in i.findall('regex-instance') if n.text]}
                                          for i in h.findall('interface')],
                                      'fqnames': [v.text for v in h.findall('fqname') if v.text]}
                                     for h in xml.findall('hal')]})
    return {'partition': label, 'vintf': results,
            'scope': 'inventory only; not a checkvintf result or evidence of bootability'}


if __name__ == '__main__':
    root, output, label = sys.argv[1:]
    Path(output).write_text(json.dumps(inspect(Path(root), label), indent=2) + '\n')
