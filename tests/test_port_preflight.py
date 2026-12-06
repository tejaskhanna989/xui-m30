import contextlib
import io
import json
import struct
import tempfile
import unittest
from unittest import mock
from pathlib import Path
from scripts import port_preflight as p


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.system, self.vendor = root / 'system', root / 'vendor'
        for path in (self.system, self.vendor):
            (path / 'etc/vintf').mkdir(parents=True)
        (self.system / 'build.prop').write_text('ro.build.version.sdk=35\nro.build.version.release=15\nro.build.version.oneui=70000\n')
        (self.vendor / 'build.prop').write_text('ro.vendor.build.version.release=11\n')
        (self.system / 'etc/vintf/compatibility_matrix.xml').write_text('<compatibility-matrix type="framework" level="202404"/>')
        (self.vendor / 'etc/vintf/manifest.xml').write_text('<manifest type="device" target-level="3"/>')

    def test_valid_inputs_still_not_compatibility_verdict(self):
        report = p.preflight(self.system, self.vendor)
        self.assertEqual(report['target_vendor']['vintf'][0]['target_level'], '3')
        self.assertTrue(any('not been validated' in x for x in report['blockers']))
        self.assertTrue(any('No candidate' in x for x in report['blockers']))

    def test_raw_and_sparse_capacity(self):
        image = Path(self.tmp.name) / 'system.img'
        image.write_bytes(b'raw image')
        report = p.preflight(self.system, self.vendor, image, 8)
        self.assertIn('exceeds', ' '.join(report['blockers']))
        image.write_bytes(struct.pack('<I4H4I', p.SPARSE_MAGIC, 1, 0, 28, 12, 4096, 10, 1, 0))
        self.assertEqual(p.image_size(image)['expanded_bytes'], 40960)
        self.assertIn('Header only', p.image_size(image)['note'])

    def test_truncated_sparse_rejected(self):
        image = Path(self.tmp.name) / 'system.img'
        image.write_bytes(struct.pack('<I', p.SPARSE_MAGIC))
        with self.assertRaisesRegex(ValueError, 'truncated'):
            p.image_size(image)

    def test_missing_and_bad_xml_fail_closed(self):
        (self.system / 'build.prop').unlink()
        (self.vendor / 'etc/vintf/manifest.xml').write_text('<broken')
        report = p.preflight(self.system, self.vendor)
        blockers = ' '.join(report['blockers'])
        self.assertIn('not confirmed', blockers)
        self.assertIn('could not be parsed', blockers)
        self.assertIn('No target device', blockers)

    def test_cli_always_blocks(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            with mock.patch('sys.argv', ['port_preflight', '--system', str(self.system), '--vendor', str(self.vendor)]):
                self.assertEqual(p.main(), 1)
        self.assertTrue(json.loads(out.getvalue())['blockers'])


if __name__ == '__main__':
    unittest.main()
