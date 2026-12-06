import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from vendor_metadata import parse, plan


class MetadataTests(unittest.TestCase):
    def test_recursive_then_specific(self):
        s = ('set_metadata_recursive(file_getprop("/tmp/vendor.cfg", "vendordir") + "/bin", "uid", 0, "gid", 2000, "dmode", 0755, "fmode", 0644, "selabel", "u:object_r:vendor_file:s0");\n'
             'set_metadata(file_getprop("/tmp/vendor.cfg", "vendordir") + "/bin/foo", "mode", 0755, "capabilities", 0x10);\n')
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); (root/'bin').mkdir(); (root/'bin/foo').write_text('x')
            d=plan(s,root)
            self.assertEqual(d['plan']['bin']['attrs']['mode'],0o755)
            self.assertEqual(d['plan']['bin/foo']['attrs']['mode'],0o755)
            self.assertEqual(d['plan']['bin/foo']['attrs']['gid'],2000)
            self.assertEqual(d['plan']['bin/foo']['attrs']['capabilities'],16)
            self.assertFalse(d['uncovered_paths'])

    def test_unrecognized_key_fails_closed(self):
        s='set_metadata(file_getprop("/tmp/vendor.cfg", "vendordir") + "/bin", "unknown", 1);'
        with self.assertRaises(ValueError): parse(s)

    def test_parent_traversal_rejected(self):
        s='set_metadata(file_getprop("/tmp/vendor.cfg", "vendordir") + "/../bad", "uid", 0);'
        with self.assertRaises(ValueError): parse(s)


if __name__ == '__main__':
    unittest.main()
