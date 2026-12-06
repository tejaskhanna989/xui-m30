import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.treeui_archive import inspect


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'rom.zip'

    def test_inventory_and_overlay_order(self):
        with zipfile.ZipFile(self.path, 'w') as z:
            z.writestr('boot/m30lte.img', b'boot')
            z.writestr('vendor/etc/file', b'base')
            z.writestr('device/m30/vendor/etc/file', b'm30')
            z.writestr('device/newhwc/vendor/etc/file', b'hwc')
        report = inspect(self.path)
        self.assertEqual(report['boot']['sha256'], hashlib.sha256(b'boot').hexdigest())
        self.assertEqual([x['paths_overlapping_earlier_layers'] for x in report['layers_in_installer_order']], [0, 1, 1])
        self.assertTrue(report['blockers'])

    def test_missing_boot_and_unsafe_path(self):
        with zipfile.ZipFile(self.path, 'w') as z:
            z.writestr('../unsafe', b'x')
        report = inspect(self.path)
        self.assertIsNone(report['boot'])
        self.assertEqual(report['unsafe_paths'], ['../unsafe'])
        self.assertIn('Expected exactly one', ' '.join(report['blockers']))

    def test_duplicate_boot_is_not_selected(self):
        with zipfile.ZipFile(self.path, 'w') as z:
            z.writestr('boot/m30lte.img', b'one')
            with self.assertWarns(UserWarning):
                z.writestr('boot/m30lte.img', b'two')
        report = inspect(self.path)
        self.assertIsNone(report['boot'])
        self.assertIn('boot/m30lte.img', report['duplicate_names'])


if __name__ == '__main__':
    unittest.main()
