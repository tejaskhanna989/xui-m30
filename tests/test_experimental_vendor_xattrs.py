import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from experimental_vendor_xattrs import apply, capability


def plan(entries): return {'plan': entries, 'uncovered_paths': [], 'unmatched_rules': []}

class XattrTests(unittest.TestCase):
    def test_capability_encoding(self):
        self.assertEqual(struct.unpack('<IIIII', capability((1<<40)|2)), (0x02000001,2,0,256,0))
        for value in (-1,1<<64,True):
            with self.assertRaises(ValueError): capability(value)

    @unittest.skipUnless(Path('/usr/sbin/mke2fs').exists() and Path('/usr/sbin/debugfs').exists(), 'e2fsprogs absent')
    def test_apply_and_readback(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); root=base/'root'; root.mkdir(); (root/'test').write_text('test')
            image=base/'test.img'
            with image.open('wb') as f: f.truncate(16*1024*1024)
            subprocess.run(['/usr/sbin/mke2fs','-q','-F','-t','ext4','-d',str(root),str(image)], check=True)
            result=apply(image,plan({'test':{'type':'file','attrs':{'selabel':'u:object_r:vendor_file:s0','capabilities':1}}}), '/usr/sbin/debugfs')
            self.assertEqual(result['counts']['labels_set_verified'],1)
            self.assertEqual(result['counts']['capabilities_set_verified'],1)
            with self.assertRaises(ValueError):
                apply(image,plan({'absent':{'type':'file','attrs':{'selabel':'u:object_r:vendor_file:s0'}}}),'/usr/sbin/debugfs')
