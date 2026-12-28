import unittest
import trimesh
from quality_report import inspect_quality
class QualityTests(unittest.TestCase):
    def test_closed(self):
        q=inspect_quality(trimesh.Scene(trimesh.creation.box()))
        self.assertTrue(q['closed_volume_pass'])
        self.assertEqual(q['photographic_accuracy'],'not verified')
    def test_empty(self):
        self.assertFalse(inspect_quality(trimesh.Scene())['closed_volume_pass'])
