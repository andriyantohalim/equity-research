import sys,unittest
from pathlib import Path
from zipfile import ZipInfo,ZIP_DEFLATED
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from archive_limits import check_inventory
from validate_runtime_package import check_members
class ArchiveLimitTests(unittest.TestCase):
    def test_stored_only_and_bounds(self):
        i=ZipInfo("file");check_inventory([i])
        i.compress_type=ZIP_DEFLATED
        with self.assertRaises(ValueError):check_inventory([i])
        i.compress_type=0;i.file_size=10_000_001
        with self.assertRaises(ValueError):check_inventory([i])
    def test_runtime_pins_and_unsafe_requirements(self):
        files={"requirements-reporting.txt":b"sample>=1,<2","requirements-guardrails.txt":b"other[extra]>=2,<3","constraints/runtime-3.11.txt":b"sample==1\nother==2","constraints/runtime-3.12.txt":b"sample==1\nother==2"}
        check_members(files)
        for change in ({"requirements-reporting.txt":b"sample @ https://example.invalid/a.whl"},{"constraints/runtime-3.11.txt":b"sample==1"},{"requirements-testing.txt":b"test"}):
            with self.assertRaises(ValueError):check_members(dict(files,**change))
