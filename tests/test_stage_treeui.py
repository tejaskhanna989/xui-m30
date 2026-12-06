import hashlib
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.stage_treeui import stage


class StageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.zip = self.root / 'rom.zip'; self.out = self.root / 'out'

    def make_zip(self, bad=False):
        with zipfile.ZipFile(self.zip, 'w') as z:
            z.writestr('vendor/etc/test', b'base')
            z.writestr('vendor/empty/path/', b'')
            z.writestr('device/m30/vendor/etc/test', b'm30')
            z.writestr('device/newhwc/vendor/etc/test', b'hwc')
            z.writestr('boot/m30lte.img', b'boot')
            z.writestr('META-INF/com/google/android/updater-script', 'symlink("toolbox", file_getprop("/tmp/vendor.cfg", "vendordir") + "/bin/tool");\n')
            if bad:
                z.writestr('vendor/../escape', b'bad')
            info = zipfile.ZipInfo('vendor/bin/link'); info.create_system = 3
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(info, '/etc/passwd')
        return hashlib.sha256(self.zip.read_bytes()).hexdigest()

    def test_overlay_order_and_skipped_symlink(self):
        result = stage(self.zip, self.out, self.make_zip())
        self.assertEqual((self.out/'vendor/etc/test').read_bytes(), b'hwc')
        self.assertTrue((self.out/'vendor/empty/path').is_dir())
        self.assertEqual(result['overlay_replacements'], 2)
        self.assertEqual(result['skipped_archive_symlinks'], ['bin/link'])
        self.assertFalse((self.out/'vendor/bin/link').exists())
        self.assertTrue((self.out/'NOT_FLASHABLE.json').exists())
        self.assertEqual(result['installer_symlink_count'], 1)
        self.assertEqual((self.out/'vendor/bin/tool').readlink(), Path('toolbox'))

    def test_reject_symlink_parent(self):
        with zipfile.ZipFile(self.zip, 'w') as z:
            z.writestr('vendor/a', b'base')
            z.writestr('device/m30/vendor/b', b'm30')
            z.writestr('device/newhwc/vendor/c', b'hwc')
            z.writestr('boot/m30lte.img', b'boot')
            script = ('symlink("/tmp", file_getprop("/tmp/vendor.cfg", "vendordir") + "/outside");\n'
                      'symlink("tool", file_getprop("/tmp/vendor.cfg", "vendordir") + "/outside/link");\n')
            z.writestr('META-INF/com/google/android/updater-script', script)
        digest = hashlib.sha256(self.zip.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, 'symlink parent'):
            stage(self.zip, self.out, digest)
        self.assertFalse(self.out.exists())

    def test_reject_traversal(self):
        digest = self.make_zip(True)
        with self.assertRaisesRegex(ValueError, 'unsafe'):
            stage(self.zip, self.out, digest)
        self.assertFalse(self.out.exists())

    def test_never_overwrite_existing_output(self):
        digest = self.make_zip(); self.out.mkdir()
        with self.assertRaisesRegex(ValueError, 'already exists'):
            stage(self.zip, self.out, digest)
        self.assertTrue(self.out.is_dir())


if __name__ == '__main__':
    unittest.main()
