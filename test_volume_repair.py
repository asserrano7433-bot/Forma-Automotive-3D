import unittest
import trimesh
from volume_repair import volumetric_repair
class VolumeTests(unittest.TestCase):
    def test_zero_extent(self):
        mesh=trimesh.Trimesh(vertices=[[0,0,0]]*3,faces=[[0,1,2]],process=False)
        self.assertIs(volumetric_repair(mesh),mesh)
    def test_box(self):
        mesh=trimesh.creation.box()
        self.assertTrue(volumetric_repair(mesh).is_volume)
