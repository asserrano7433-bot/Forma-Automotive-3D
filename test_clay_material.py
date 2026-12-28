import unittest
import trimesh
from clay_material import apply_clay
class ClayTests(unittest.TestCase):
    def test_material(self):
        scene=trimesh.Scene(trimesh.creation.box())
        apply_clay(scene)
        mesh=next(iter(scene.geometry.values()))
        self.assertTrue(mesh.is_volume)
        self.assertEqual(mesh.visual.material.alphaMode,'OPAQUE')
        self.assertEqual(mesh.visual.material.metallicFactor,0.)
        self.assertIsNone(mesh.visual.material.baseColorTexture)
