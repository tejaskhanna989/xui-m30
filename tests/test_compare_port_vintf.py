import unittest
from scripts.compare_port_vintf import compare


class TestComparison(unittest.TestCase):
    def test_classifies_names_without_claiming_version_or_instance_match(self):
        vendor = {'files': [{'path': 'etc/vintf/manifest.xml', 'root': 'manifest', 'type': 'device',
                    'target_level': '3', 'source': 'overlay', 'hals': [
                    {'name': 'h', 'format': 'hidl'}, {'name': 'a', 'format': 'aidl'}]}]}
        donor = {'vintf': [{'root': 'compatibility-matrix', 'type': 'framework', 'path': 'matrix.xml',
                            'level': '5', 'sha256': 'x', 'hals': [
                                {'name': 'h', 'format': 'aidl'}, {'name': 'a', 'format': 'aidl'},
                                {'name': 'n', 'format': 'hidl'}]}]}
        result = compare(donor, vendor)
        self.assertEqual(result['treeui_target_level'], '3')
        self.assertEqual([x['name_comparison'] for x in result['matrices'][0]['entries']],
                         ['same-name-other-format', 'same-name-and-format', 'not-declared-by-name'])
        self.assertIn('not Android VINTF compatibility', result['scope'])

    def test_missing_manifest_fails(self):
        with self.assertRaises(ValueError):
            compare({'vintf': []}, {'files': []})


if __name__ == '__main__':
    unittest.main()
