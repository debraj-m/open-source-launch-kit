import tempfile, unittest
from open_source_launchkit.cli import audit, init

class Tests(unittest.TestCase):
    def test_init(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(init(d)['missing'], [])
