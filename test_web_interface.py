import unittest
try:
    from web_interface import app
except ImportError:
    app=None
@unittest.skipIf(app is None,'optional web extra unavailable')
class WebTests(unittest.TestCase):
    def test_home(self):
        self.assertEqual(app.test_client().get('/').status_code,200)
    def test_empty(self):
        self.assertEqual(app.test_client().post('/').status_code,400)
