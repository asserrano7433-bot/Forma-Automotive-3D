import tempfile, unittest, subprocess
from pathlib import Path
from unittest.mock import patch
import easy_setup
class StabilityTests(unittest.TestCase):
    def test_package_specific_install(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'requirements.txt').write_text('xatlas\ngit+https://github.com/tatsy/torchmcubes.git\n')
            with patch('easy_setup.run') as run:
                easy_setup.install_requirements('python',root)
                self.assertIn('--only-binary=:all:',run.call_args_list[0].args[0])
                self.assertIn('--no-build-isolation',run.call_args_list[1].args[0])
    def test_isolated_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'requirements.txt').write_text('xatlas==0.0.11\n')
            with patch('easy_setup.platform.system',return_value='Linux'), patch('easy_setup.run',side_effect=[subprocess.CalledProcessError(1,'pip'),None]) as run:
                easy_setup.install_requirements('python',root)
                self.assertEqual(run.call_args_list[1].args[0],['python','-m','pip','install','xatlas==0.0.11'])

    def test_apple_xatlas_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'requirements.txt').write_text('xatlas\n')
            with patch('easy_setup.platform.system',return_value='Darwin'), patch('easy_setup.platform.machine',return_value='arm64'), patch('easy_setup.run',side_effect=[subprocess.CalledProcessError(1,'pip'),None]) as run:
                easy_setup.install_requirements('python',root)
                self.assertEqual(run.call_args_list[0].args[0][-1],'xatlas==0.0.11')
                self.assertEqual(run.call_args_list[1].args[0][-1],'xatlas')

    def test_legacy_apple_pin(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'requirements.txt').write_text('xatlas==0.0.9\n')
            with patch('easy_setup.platform.system',return_value='Darwin'), patch('easy_setup.platform.machine',return_value='arm64'), patch('easy_setup.run') as run:
                easy_setup.install_requirements('python',root)
                self.assertEqual(run.call_args.args[0][-1],'xatlas==0.0.11')
                self.assertEqual(run.call_count,1)
