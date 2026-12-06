import os
import tempfile
import unittest
from pathlib import Path
from scripts.compare_fs_trees import compare


class TreeTests(unittest.TestCase):
    def test_same_tree_detects_content_and_link_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); a=root/'a'; b=root/'b'; a.mkdir(); b.mkdir()
            for p in (a,b):
                (p/'x').write_text('same'); (p/'sym').symlink_to('x')
                os.utime(p/'x', ns=(1_000_000_000,1_000_000_000))
                os.utime(p, ns=(1_000_000_000,1_000_000_000))
                os.utime(p/'sym', ns=(1_000_000_000,1_000_000_000), follow_symlinks=False)
            self.assertTrue(compare(a,b)['equivalent'])
            (b/'x').write_text('different')
            report=compare(a,b)
            self.assertFalse(report['equivalent'])
            self.assertIn('sha256', next(x['fields'] for x in report['changed_sample'] if x['path']=='x'))

    def test_hardlinks_differ(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); a=root/'a'; b=root/'b'; a.mkdir(); b.mkdir()
            (a/'x').write_text('x'); os.link(a/'x', a/'y')
            (b/'x').write_text('x'); (b/'y').write_text('x')
            self.assertFalse(compare(a,b)['hardlink_groups_match'])


if __name__ == '__main__':
    unittest.main()
