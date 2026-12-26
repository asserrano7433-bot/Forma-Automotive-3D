import unittest
from visual import command
class VisualTests(unittest.TestCase):
    def test_setup(self): self.assertEqual(command('setup')[-2:],['setup','--yes'])
    def test_generate(self): self.assertEqual(command('reconstruct','photo.jpg','unused_test_model.glb','High')[-2:],['--resolution','256'])
    def test_missing(self):
        with self.assertRaises(ValueError): command('reconstruct')
