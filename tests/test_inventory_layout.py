import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from inventory_layout import inventory


class LayoutTest(unittest.TestCase):
    def test_mountpoints_and_symlink_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'product').mkdir()
            (root / 'vendor').symlink_to('/vendor')
            (root / 'system').symlink_to('/etc')
            result = inventory(root)['mountpoints']
            self.assertEqual(result['product']['type'], 'directory')
            self.assertEqual(result['vendor'], {'type': 'symlink', 'target': '/vendor'})
            self.assertEqual(result['system/product']['type'], 'blocked_by_non_directory')
            self.assertEqual(result['odm']['type'], 'absent')

    def test_nested(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'system' / 'product').mkdir(parents=True)
            self.assertEqual(inventory(tmp)['mountpoints']['system/product']['type'], 'directory')
