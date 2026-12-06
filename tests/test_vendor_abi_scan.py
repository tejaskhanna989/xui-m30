import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from scripts.vendor_abi_scan import elf_class, providers, scan


class AbiTests(unittest.TestCase):
    def test_class_and_no_follow_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'libok.so').write_bytes(b'\x7fELF\x02')
            (root / 'link.so').symlink_to(root / 'libok.so')
            self.assertEqual(elf_class(root / 'libok.so'), 64)
            self.assertEqual(providers(root), [(64, 'libok.so')])

    def test_needed_filename_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'daemon').write_bytes(b'\x7fELF\x02')
            output = ' 0x1 (NEEDED) Shared library: [libok.so]\n 0x1 (NEEDED) Shared library: [libmissing.so]\n'
            with patch('scripts.vendor_abi_scan.subprocess.run', return_value=SimpleNamespace(returncode=0, stdout=output, stderr='')):
                report = scan(root, [(64, 'libok.so')])
            self.assertEqual(report['vendor_elf_counts'][64], 1)
            self.assertEqual(report['unresolved_by_filename'][0]['needed'], 'libmissing.so')
            self.assertIn('NOT an Android linker compatibility test', report['scope'])


if __name__ == '__main__':
    unittest.main()
