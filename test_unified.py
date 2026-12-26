import unittest, tempfile, subprocess, sys, json
from pathlib import Path
class TestCLI(unittest.TestCase):
    def test_batches(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for i in range(21): (p/f'{i:02}.jpg').touch()
            out=p/'batches.json'
            subprocess.run([sys.executable,'-m','unified','references',d,'--out',str(out)],check=True)
            self.assertEqual([len(x) for x in json.loads(out.read_text())],[10,10,1])
    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); a=p/'a.glb'; b=p/'b.glb'; a.write_bytes(b'test')
            cmd=[sys.executable,'-m','unified','checkpoint',str(a),'--out',str(b)]
            subprocess.run(cmd,check=True); self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
