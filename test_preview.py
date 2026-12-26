import unittest,tempfile
from pathlib import Path
import numpy as np,trimesh
from preview import load_edges,project
class PreviewTests(unittest.TestCase):
    def test_scene(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'box.glb'; trimesh.creation.box().export(p)
            t=load_edges(p,5); self.assertEqual(t.shape,(5,3,3)); self.assertTrue(np.isfinite(t).all()); self.assertEqual(project(t,.2,.3,800,600).shape,(5,3,2))
    def test_invalid(self):
        with self.assertRaises(ValueError): load_edges('bad.jpg')
