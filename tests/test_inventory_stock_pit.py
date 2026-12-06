import io
import json
import struct
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from inventory_stock_pit import inspect, parse_pit


def pit():
    entry = struct.pack('<9I', 0, 2, 3, 0, 0, 123, 456, 0, 0)
    entry += b'SYSTEM\0'.ljust(32, b'\0') + b'system.img\0'.ljust(32, b'\0') + bytes(32)
    return struct.pack('<II', 0x12349876, 1) + bytes(20) + entry


class StockPitTest(unittest.TestCase):
    def test_raw_geometry_not_assumed_bytes(self):
        entry = parse_pit(pit())['relevant_entries'][0]
        self.assertEqual(entry['block_count_raw'], 456)
        self.assertNotIn('size_bytes', entry)

    def test_truncated_and_wrong_magic(self):
        with self.assertRaises(ValueError): parse_pit(pit()[:-1])
        with self.assertRaises(ValueError): parse_pit(bytes(28))

    def test_archive_stream(self):
        with tempfile.TemporaryDirectory() as d:
            tar = io.BytesIO()
            with tarfile.open(fileobj=tar, mode='w') as t:
                data = pit(); info = tarfile.TarInfo('test.pit'); info.size = len(data)
                t.addfile(info, io.BytesIO(data))
            path = Path(d)/'stock.zip'
            with zipfile.ZipFile(path, 'w') as z: z.writestr('CSC_test.tar.md5', tar.getvalue())
            self.assertEqual(inspect(path)['pits'][0]['relevant_entries'][0]['name'], 'SYSTEM')
