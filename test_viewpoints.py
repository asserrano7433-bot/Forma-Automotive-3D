import unittest
from multiview import choose_view,primary_view
class ViewTests(unittest.TestCase):
    def test_uncertain(self):
        self.assertEqual(choose_view([1/9]*9),'unknown')
    def test_front(self):
        self.assertEqual(choose_view([.9]+[.0125]*8),'front')
    def test_primary(self):
        self.assertEqual(primary_view([('a','interior'),('b','front three-quarter')]),'b')
