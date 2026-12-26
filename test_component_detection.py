import unittest
from component_detection import proposals
class ComponentTests(unittest.TestCase):
    def test_filter_and_normalize(self):
        p=proposals([[0,0,50,50],[0,0,10,10]],[.8,.1],[0,1],100,100)
        self.assertEqual(len(p),1)
        self.assertEqual(p[0]['box'],[0,0,.5,.5])
