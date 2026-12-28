import unittest
import trimesh
from solid_geometry import solid_scene
from visual import command
class SolidTests(unittest.TestCase):
    def test_box(self):
        s=solid_scene(trimesh.Scene(trimesh.creation.box()))
        self.assertTrue(all(g.is_volume for g in s.geometry.values()))
    def test_open(self):
        m=trimesh.Trimesh(vertices=[[0,0,0],[1,0,0],[0,1,0]],faces=[[0,1,2]],process=False)
        with self.assertRaises(ValueError): solid_scene(trimesh.Scene(m))
    def test_gui(self):
        self.assertIn('--geometry-only',command('reconstruct','a.jpg','unused.glb','High',True))
