import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.treeui_vintf import inventory


class TestTreeuiVintf(unittest.TestCase):
    def test_overlay_last_wins_and_root_level(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'treeui.zip'
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr('vendor/etc/vintf/manifest.xml', '<manifest type="device" target-level="2"/>')
                z.writestr('device/newhwc/vendor/etc/vintf/manifest.xml', '<manifest type="device" target-level="3"><hal><name>example</name></hal></manifest>')
            report = inventory(path, hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(report['files'][0]['target_level'], '3')
            self.assertEqual(len(report['overwrites']), 1)
            self.assertEqual(report['files'][0]['hals'][0]['name'], 'example')

    def test_wrong_hash(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'x.zip'; path.write_bytes(b'x')
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                inventory(path, '0' * 64)


if __name__ == '__main__':
    unittest.main()
