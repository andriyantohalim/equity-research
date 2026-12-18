import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import prepare_distribution as distribution

class DistributionTests(unittest.TestCase):
    def test_blocked_evidence_creates_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"public"
            with patch.object(distribution,"assess",return_value={"status":"blocked"}):
                with self.assertRaises(ValueError):
                    distribution.prepare({}, {}, {}, {}, {}, "unused",target,"unused","unused")
            self.assertFalse(target.exists())
