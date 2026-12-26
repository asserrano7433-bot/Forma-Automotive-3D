import unittest
from processing_profile import plan
class PlanTests(unittest.TestCase):
    def test_low(self):
        self.assertEqual(plan(2*1024**3,8)['resolution'],64)
    def test_balanced(self):
        self.assertEqual(plan(5*1024**3,4)['resolution'],128)
    def test_high(self):
        self.assertEqual(plan(16*1024**3,16)['resolution'],256)
        self.assertEqual(plan(16*1024**3,16)['threads'],8)
