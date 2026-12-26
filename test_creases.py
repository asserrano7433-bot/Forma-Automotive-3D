import unittest
import trimesh
from volume_repair import sharp_edge_error
class CreaseTests(unittest.TestCase):
    def test_displaced(self):
        a=trimesh.creation.box(); b=a.copy(); b.apply_translation([5,0,0])
        self.assertGreater(sharp_edge_error(a,b,.1),2.5)
    def test_no_adjacency(self):
        a=trimesh.Trimesh(vertices=[[0,0,0],[1,0,0],[0,1,0]],faces=[[0,1,2]])
        self.assertEqual(sharp_edge_error(a,a,.1),0)
