import sys,unittest
from pathlib import Path,PureWindowsPath
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
sys.path.insert(0,str(ROOT.parents[1]/"scripts"))
from coverage_gate import assess,CRITICAL

class PortablePathsTests(unittest.TestCase):
    def test_windows_branch_counts(self):
        data={"meta":{"branch_coverage":True},"files":{str(PureWindowsPath("C:/repo/scripts")/name):{"summary":{"covered_lines":90,"num_statements":100,"covered_branches":8,"num_branches":10}} for name in CRITICAL}}
        self.assertEqual(assess(data)["critical_branch_coverage"],80)
    def test_timezone_available(self):
        self.assertEqual(ZoneInfo("America/New_York").key,"America/New_York")
