import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from inventory_donor_apps import inventory, read_badging

class AppsTest(unittest.TestCase):
    def test_apk_triage_and_symlink_not_followed(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as external:
            root=Path(tmp); app=root/'system/app/Test'; app.mkdir(parents=True)
            (app/'base.apk').write_bytes(b'x'*100)
            (app/'outside').symlink_to(external, target_is_directory=True)
            (Path(external)/'secret.apk').write_text('do not read')
            with patch('inventory_donor_apps.read_badging', return_value={'status':'ok','package':'pkg'}):
                result=inventory(root,'system')
            self.assertEqual(len(result['apps']),1)
            self.assertEqual([x['path'] for x in result['apps'][0]['apks']], ['system/app/Test/base.apk'])
            self.assertGreater(result['apps'][0]['allocated_bytes_within_directory'],0)

    def test_symlink_prefix_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'app').symlink_to('/tmp')
            self.assertEqual(inventory(root,'product')['errors'][0]['error'], 'symlink in prefix')

    def test_bad_tool_is_reported(self):
        self.assertEqual(read_badging('/does/not/exist','/does/not/exist')['status'],'error')
