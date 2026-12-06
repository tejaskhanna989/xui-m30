import hashlib
import io
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from scripts.extract_donor_super import extract


class Tests(unittest.TestCase):
    def test_wrong_hash_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); archive = root / 'rom.zip'; archive.write_bytes(b'test')
            output = root / 'super.img'
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                extract(archive, output, '0' * 64)
            self.assertFalse(output.exists())

    def test_missing_super_fails_without_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); archive = root / 'rom.zip'; output = root / 'super.img'
            tarbuf = io.BytesIO()
            with tarfile.open(fileobj=tarbuf, mode='w') as t:
                content = b'x'; info = tarfile.TarInfo('boot.img.lz4'); info.size = len(content)
                t.addfile(info, io.BytesIO(content))
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('AP_A556BXXU7BYDB.tar.md5', tarbuf.getvalue())
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError, 'does not contain'):
                extract(archive, output, digest)
            self.assertFalse(output.exists())

    def test_ap_prefix_rejects_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); archive = root / 'rom.zip'; archive.write_bytes(b'x')
            with self.assertRaisesRegex(ValueError, 'invalid AP prefix'):
                pfx = 'AP_../../unsafe'
                p_digest = hashlib.sha256(b'x').hexdigest()
                p_output = root / 'super.img'
                p_input = archive
                extract(p_input, p_output, p_digest, pfx)

    def test_existing_output_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); archive = root / 'rom.zip'; archive.write_bytes(b'x')
            output = root / 'super.img'; output.write_bytes(b'preserve')
            with self.assertRaisesRegex(ValueError, 'already exists'):
                extract(archive, output, hashlib.sha256(b'x').hexdigest())
            self.assertEqual(output.read_bytes(), b'preserve')


if __name__ == '__main__':
    unittest.main()
