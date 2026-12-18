import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from mutation_check import MUTANTS
class MutationContract(unittest.TestCase):
    def test_unique_valid_anchors(self):
        self.assertEqual(len({x[0] for x in MUTANTS}),len(MUTANTS))
        for _,file,old,new,pattern in MUTANTS:
            self.assertEqual((ROOT/"scripts"/file).read_text().count(old),1)
            self.assertNotEqual(old,new)
            self.assertTrue((ROOT/"tests"/pattern).is_file())
