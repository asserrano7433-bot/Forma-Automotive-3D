import unittest
import trimesh
from solid_geometry import solid_scene
class RecoveryMeshTests(unittest.TestCase):
    def test_open_surface(self):
        mesh=trimesh.Trimesh(vertices=[[0,0,0],[1,0,0],[0,1,0]],faces=[[0,1,2]],process=False)
        scene=trimesh.Scene(mesh)
        with self.assertRaises(ValueError): solid_scene(scene)
        recovered=solid_scene(scene,allow_open=True)
        self.assertFalse(next(iter(recovered.geometry.values())).is_volume)
