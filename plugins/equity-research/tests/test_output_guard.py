import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from output_guard import verify_export,ensure_safe_output
from thesis import DISCLAIMER
from report_model import RESEARCH_NOTICE

class OutputGuardTests(unittest.TestCase):
    def test_mismatched_rating_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"report.html"
            model={"rating":"NO_RATING","disclaimer":DISCLAIMER}
            path.write_text("<h2>Research Conclusion</h2><p>BUY</p><p>"+DISCLAIMER+"</p>")
            with self.assertRaises(ValueError):
                verify_export(path,"html",model)
            path.write_text("<h2>Research Conclusion</h2><p>"+RESEARCH_NOTICE+"</p><p>"+DISCLAIMER+"</p>")
            verify_export(path,"html",model)
    def test_sensitive_text_blocked(self):
        with self.assertRaises(ValueError):
            ensure_safe_output({"sources":[{"url":"https://example.com/?token=fixture"}]},None)
    def test_existing_output_dir_blocked(self):
        from render import reports
        from research import read
        d=read(Path(__file__).resolve().parents[1]/"examples/synthetic.json")
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"research.html"
            path.write_text("old report")
            result=reports(d,Path(temp),["html"])
            self.assertTrue(result["errors"])
            self.assertEqual(path.read_text(),"old report")

    def test_front_order_and_final_disclaimer(self):
        from output_guard import assert_order
        model={"sections":[],"rating":"NO_RATING","disclaimer":DISCLAIMER}
        front="Executive Summary\nResearch Thesis\nBullish and Bearish Considerations\nBull, Base and Bear Scenarios\nResearch Conclusion\n"+RESEARCH_NOTICE+"\n"
        text=front+"Missing detailed Company Overview\nCompany Overview\nSources\nDisclaimer\n"+DISCLAIMER
        assert_order(text,model)
        for broken in (
            text.replace("\nCompany Overview","\n"+DISCLAIMER+"\nCompany Overview",1),
            text.replace("Research Thesis","Missing"),
            text.replace("\nCompany Overview\n","\nMissing Company Overview\n"),
            text.replace("\nSources\nDisclaimer\n","\nDisclaimer\nSources\n"),
            text.replace("\nDisclaimer\n"+DISCLAIMER,"\nDisclaimer\nMissing"),
            text.replace("\nCompany Overview\n","\nCompany Overview\nCompany Overview\n"),
        ):
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                assert_order(broken,model)
        assert_order(text.replace("Missing detailed Company Overview",
                                  "Missing detailed Company Overview; see Sources"),model)
        assert_order(text.replace(DISCLAIMER,DISCLAIMER.replace(" educational ","\neducational ")),model)

    def test_advisory_text_in_rendered_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"report.html"
            model={"rating":"NO_RATING","disclaimer":DISCLAIMER}
            p.write_text("<h2>Research Conclusion</h2><p>"+RESEARCH_NOTICE+"</p><p>"+DISCLAIMER+"</p><p>Investors should accumulate shares now.</p>")
            with self.assertRaisesRegex(ValueError,"Advisory content"):
                verify_export(p,"html",model)

    def test_reader_notice_policy_and_brief_structure_fail_closed(self):
        from output_guard import assert_order,assert_text
        from reader_layout import READER_NOTICE
        model={'sections':[],'reader_profile':'brief','rating':'NO_RATING','disclaimer':DISCLAIMER}
        text='Executive Summary\nCompany Overview\nResearch Conclusion\n'+READER_NOTICE+'\nSources\nDisclaimer\n'+DISCLAIMER
        assert_text(text,model,reader=True);assert_order(text,model,reader=True)
        for broken in (text.replace(READER_NOTICE,'NO_RATING'),text.replace(READER_NOTICE,''),text+'\n'+READER_NOTICE):
            with self.subTest(broken=broken),self.assertRaises(ValueError):assert_text(broken,model,reader=True)
        with self.assertRaises(ValueError):assert_text(text,dict(model,rating='BUY'),reader=True)
        for broken in (text.replace('Company Overview','Research Thesis'),text.replace('Sources\nDisclaimer','Disclaimer\nSources'),text.replace(DISCLAIMER,'',1),text+'\nBull, Base and Bear Scenarios'):
            with self.subTest(broken=broken),self.assertRaises(ValueError):assert_order(broken,model,reader=True)
