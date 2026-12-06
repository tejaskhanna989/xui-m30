import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.compare_treeui_reference import compare


class CompareTests(unittest.TestCase):
    def test_historical_provider_is_only_a_lead(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'rom.zip'
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('system/system/lib/libold.so', b'\x7fELF\x01')
            prior={'unresolved_by_filename':[{'elf_class':32,'needed':'libold.so','references':['bin/example']},
                                               {'elf_class':64,'needed':'libold.so','references':['bin/other']}]}
            r=compare(p,hashlib.sha256(p.read_bytes()).hexdigest(),prior)
            self.assertTrue(r['leads'][0]['treeui_regular_system_filename_present'])
            self.assertFalse(r['leads'][1]['treeui_regular_system_filename_present'])
            self.assertIn('does not copy libraries',r['scope'])


if __name__ == '__main__':
    unittest.main()
