import unittest
from vehicle_type import choose,scale_candidates
class VehicleTests(unittest.TestCase):
    def test_pickup(self):
        self.assertEqual(choose([.8]+[.025]*8)[0],'pickup')
    def test_uncertain(self):
        self.assertEqual(choose([1/9]*9)[0],'unknown')
    def test_conservative(self):
        self.assertLess(len(scale_candidates('pickup')),len(scale_candidates('unknown')))
