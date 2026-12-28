import unittest
from build_window import describe,DESCRIPTIONS
class DescriptionTests(unittest.TestCase):
    def test_repair(self):
        self.assertIn('holes',describe('Repairing solid geometry',4))
    def test_reference(self):
        self.assertIn('skip reasons',describe('Reference fit: {}',4))
    def test_default(self):
        self.assertEqual(describe('Extracting mesh',3),DESCRIPTIONS[3])
