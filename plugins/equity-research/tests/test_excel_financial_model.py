import sys,unittest,tempfile,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from research import read,fundamentals
from render import xlsx_report
class FinancialModelTests(unittest.TestCase):
    def test_linked_formula_and_cache(self):
        d=read(Path(__file__).resolve().parents[1]/'examples/synthetic.json')
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'research.xlsx';xlsx_report(d,path,[])
            with zipfile.ZipFile(path) as z:
                names=[s.attrib['name'] for s in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')]
                root=ET.fromstring(z.read('xl/worksheets/sheet'+str(names.index('Financial Model')+1)+'.xml'))
                cell=root.find('.//{*}c[@r="B2"]')
                self.assertIn('Financials!',cell.find('{*}f').text)
                self.assertAlmostEqual(float(cell.find('{*}v').text),fundamentals(d)[0]['gross_margin'])
                self.assertIn('DCF Sensitivity Grid',names)
