import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from host_acceptance import template,assess
from evaluate import suite
class InstalledHostRequirements(unittest.TestCase):
    def test_new_checks_cannot_be_skipped(self):
        data=template('a'*40,'b'*64)
        self.assertEqual(assess(data,suite())['status'],'blocked')
        del data['hosts']['codex']['checks']['provider_capability_discovery']
        with self.assertRaises(ValueError):assess(data,suite())
