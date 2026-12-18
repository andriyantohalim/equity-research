import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import report_theme as theme

class ThemeTests(unittest.TestCase):
    def test_palette(self):
        for value in (theme.NAVY,theme.TEAL,theme.SLATE,theme.INK,theme.MUTED,theme.RULE,theme.PALE,theme.RED):
            self.assertRegex(value,r"^#[0-9A-F]{6}$")
        self.assertGreaterEqual(theme.CHART_DPI,200)
        self.assertGreater(theme.TITLE_PT,theme.HEADING_PT)
        self.assertGreater(theme.HEADING_PT,theme.BODY_PT)
