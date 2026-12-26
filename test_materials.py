import unittest
import numpy as np
import trimesh
from materials import apply_preset

class MaterialsTest(unittest.TestCase):
    def test_explicit_edit(self):
        mesh = trimesh.creation.box()
        uv = np.zeros((len(mesh.vertices), 2))
        original = trimesh.visual.material.PBRMaterial(roughnessFactor=0.5)
        mesh.visual = trimesh.visual.texture.TextureVisuals(uv=uv, material=original)
        scene = trimesh.Scene(); scene.add_geometry(mesh, geom_name='trim')
        apply_preset(scene, 'trim', 'chrome')
        self.assertEqual(scene.geometry['trim'].visual.material.metallicFactor, 1.0)
        self.assertEqual(original.roughnessFactor, 0.5)
        np.testing.assert_array_equal(scene.geometry['trim'].visual.uv, uv)

if __name__ == '__main__': unittest.main()
