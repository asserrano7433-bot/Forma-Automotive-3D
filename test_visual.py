import unittest
from visual import command
class VisualTests(unittest.TestCase):
    def test_setup(self): self.assertEqual(command('setup')[-2:],['setup','--yes'])
    def test_generate(self):
        args=command('reconstruct','photo.jpg','unused_test_model.glb','High')
        self.assertEqual(args[args.index('--resolution')+1],'256')
        self.assertEqual(args[args.index('--vehicle')+1],'auto')
    def test_missing(self):
        with self.assertRaises(ValueError): command('reconstruct')
