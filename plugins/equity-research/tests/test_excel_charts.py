import sys,unittest,tempfile,zipfile,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from excel_charts import add_native_charts
class ExcelChartsTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("xlsxwriter"),"optional reporting dependency missing")
    def test_chart_uses_existing_price_range(self):
        import xlsxwriter
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"test.xlsx"
            with xlsxwriter.Workbook(str(p)) as w:
                s=w.add_worksheet("Prices");s.write_row(0,0,["date","open","high","low","close"])
                s.write_row(1,0,["2026-12-01",1,2,1,2]);s.write_row(2,0,["2026-12-02",2,3,2,3])
                add_native_charts(w,{"prices":[{},{}],"security":{"currency":"USD"},"price_basis":"raw"},[])
            with zipfile.ZipFile(p) as z:
                c=z.read("xl/charts/chart1.xml").decode()
                self.assertIn("Prices!$E$2:$E$3",c)
                self.assertIn("Prices!$A$2:$A$3",c)
