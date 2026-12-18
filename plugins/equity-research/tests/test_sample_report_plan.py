import sys,unittest,tempfile,json
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from generate_sample_reports import generate,SAMPLES,FORMATS

class SampleReportPlanTests(unittest.TestCase):
    def test_three_reference_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"samples"
            def render(d,folder,formats):
                folder.mkdir()
                (folder/"research-audit.json").write_text("{}")
                return {"errors":[],"rating":"NO_RATING"}
            with patch("generate_sample_reports.reports",side_effect=render) as reports,patch("generate_sample_reports.verify_directory",return_value={"rating":"NO_RATING","formats":list(FORMATS)}) as verify:
                result=generate(dest)
                self.assertEqual([c.args[1].name for c in reports.call_args_list],list(SAMPLES))
                self.assertEqual(verify.call_count,3)
                self.assertEqual(result,json.loads((dest/"sample-index.json").read_text()))
                self.assertTrue(result["synthetic"])
    def test_selection_and_failed_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"samples"
            for invalid in ([],["../private"],["synthetic","synthetic"]):
                with self.assertRaises(ValueError):generate(dest,invalid)
                self.assertFalse(dest.exists())
            with patch("generate_sample_reports.reports",return_value={"errors":[],"rating":"NO_RATING"}),patch("generate_sample_reports.verify_directory",return_value={"rating":"NO_RATING","formats":["pdf"]}):
                with self.assertRaises(ValueError):generate(dest,["synthetic"])
                self.assertFalse((dest/"sample-index.json").exists())
