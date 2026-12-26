import unittest,tempfile,sys
from pathlib import Path
import reconstruction
class AdapterTest(unittest.TestCase):
    def test_adapter(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'photo.jpg').write_bytes(b'test'); (p/'run.py').write_text('import sys,pathlib,trimesh\np=pathlib.Path(sys.argv[sys.argv.index("--output-dir")+1])/"0";p.mkdir();trimesh.creation.box().export(p/"mesh.glb")')
            out=p/'car.glb'; reconstruction.reconstruct(p/'photo.jpg',out,p,sys.executable,vehicle='unknown'); self.assertEqual(out.read_bytes()[:4],b'glTF')
            with self.assertRaises(ValueError): reconstruction.reconstruct(p/'photo.jpg',out,p)
