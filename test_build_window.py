import unittest
from build_window import detect_stage
class BuildWindowTests(unittest.TestCase):
    def test_export(self): self.assertEqual(detect_stage('INFO - Exporting mesh ...'),4)
    def test_mesh(self): self.assertEqual(detect_stage('Extracting mesh'),3)
    def test_unknown(self): self.assertIsNone(detect_stage('unrelated output'))
