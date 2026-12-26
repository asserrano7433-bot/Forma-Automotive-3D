import unittest
import trimesh
from upgrades import appearance,component
class Upgrades(unittest.TestCase):
    def test_parts(self):
        for k in ['tire','wheel','bumper','mirror','headlight','grille','trim']:
            self.assertTrue(component(k,1).is_watertight)
    def test_paint(self):
        s=trimesh.Scene(component('wheel',1)); before=appearance(s)
        next(iter(s.geometry.values())).visual.material.baseColorFactor=[255,0,0,255]
        self.assertNotEqual(before,appearance(s))
    def test_size(self):
        with self.assertRaises(ValueError): component('tire',0)
