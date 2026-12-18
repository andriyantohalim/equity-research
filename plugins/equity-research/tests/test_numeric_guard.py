import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from numeric_guard import finite,ratio,sub,avg
class NumericGuardTests(unittest.TestCase):
    def test_invalid_and_overflow(self):
        for x in (None,True,float("nan"),float("inf"),10**1000):
            self.assertFalse(finite(x));self.assertIsNone(ratio(x,1));self.assertIsNone(sub(x,1));self.assertIsNone(avg(x,1))
        self.assertIsNone(ratio(1,0));self.assertIsNone(ratio(1,-1));self.assertIsNone(ratio(1e308,1e-308))
        self.assertIsNone(sub(1e308,-1e308));self.assertEqual(avg(1e308,1e308),1e308)
        self.assertEqual(ratio(0,2),0);self.assertEqual(sub(1,2),-1)
