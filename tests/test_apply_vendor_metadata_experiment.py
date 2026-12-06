import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from apply_vendor_metadata_experiment import apply


def plan(entries):
    return {'plan': entries, 'unmatched_rules': [], 'uncovered_paths': []}


class MetadataExperimentTest(unittest.TestCase):
    def test_modes_applied_and_symlinks_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root/'f').write_text('example'); (root/'link').symlink_to('f')
            result = apply(root, plan({'f': {'type': 'file', 'attrs': {'mode': 0o600}},
                                       'link': {'type': 'symlink', 'attrs': {'mode': 0o777, 'selabel': 'x'}}}))
            self.assertEqual((root/'f').stat().st_mode & 0o7777, 0o600)
            self.assertEqual(result['counts']['symlinks_skipped'], 1)
            self.assertEqual(result['counts']['selabel_rules_unapplied'], 1)

    def test_rejects_symlink_parent_and_type_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other:
            root = Path(tmp); (root/'escape').symlink_to(other, target_is_directory=True)
            (Path(other)/'file').write_text('x')
            with self.assertRaises(OSError):
                apply(root, plan({'escape/file': {'type': 'file', 'attrs': {'mode': 0}}}))
            self.assertTrue((Path(other)/'file').stat().st_mode & 0o400)
            (root/'file').write_text('x')
            with self.assertRaises(ValueError):
                apply(root, plan({'file': {'type': 'directory', 'attrs': {}}}))

    def test_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                apply(tmp, plan({'../f': {'type':'file', 'attrs': {}}}))
