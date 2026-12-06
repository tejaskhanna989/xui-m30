import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# The script is also invoked directly by the CI job from scripts/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from inventory_apex import main


class TestApex(unittest.TestCase):
    def test_corrupt_and_unsupported_apex_are_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); apex = root / 'system/apex'; apex.mkdir(parents=True)
            (apex / 'com.android.runtime.apex').write_bytes(b'not a zip')
            (apex / 'com.android.vndk.v30.capex').write_bytes(b'compressed')
            out = root / 'report.json'
            with patch('sys.argv', ['inventory_apex', str(root), str(out)]):
                main()
            result = json.loads(out.read_text())
            self.assertEqual(result['providers'], [])
            self.assertEqual(result['apexes'][0]['status'], 'error')
            self.assertIn('unsupported', result['apexes'][1]['status'])


if __name__ == '__main__':
    unittest.main()
