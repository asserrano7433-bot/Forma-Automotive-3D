import unittest
import trimesh
from solid_geometry import solid_scene
class GraphEngineTests(unittest.TestCase):
    def test_disconnected_solids(self):
        a=trimesh.creation.box()
        b=a.copy(); b.apply_translation([3,0,0])
        result=solid_scene(trimesh.Scene(trimesh.util.concatenate([a,b])))
        self.assertEqual(len(result.geometry),2)
        self.assertTrue(all(g.is_volume for g in result.geometry.values()))
