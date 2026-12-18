"""Chart footers must not request a layout engine the figure cannot honour."""
import sys
import unittest
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from render import chart_footer  # noqa: E402

IDS = ["SEC-10K"]


def positions(fig):
    return [tuple(ax.get_position().bounds) for ax in fig.axes]


def layout_warnings(caught):
    return [str(w.message) for w in caught if "tight_layout" in str(w.message)]


class ChartFooterLayoutTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_subplot_figures_keep_automatic_layout(self):
        fig, axes = plt.subplots(2, 1)
        axes[0].plot([0, 1], [0, 1])
        before = positions(fig)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            chart_footer(fig, None, IDS)
        self.assertEqual([], layout_warnings(caught))
        self.assertNotEqual(before, positions(fig), "subplot figures still get tight_layout")

    def test_vendor_axes_skip_layout_and_keep_geometry(self):
        # mplfinance panels are placed with add_axes, so they have no SubplotSpec.
        fig = plt.figure()
        ax = fig.add_axes((0.2, 0.3, 0.7, 0.5))
        ax.plot([0, 1], [0, 1])
        before = positions(fig)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            chart_footer(fig, None, IDS)
        self.assertEqual([], layout_warnings(caught))
        self.assertEqual(before, positions(fig), "external-axes geometry is left to the vendor layout")

    def test_mixed_figures_do_not_request_layout(self):
        fig = plt.figure()
        fig.add_subplot(1, 1, 1).plot([0, 1], [0, 1])
        fig.add_axes((0.2, 0.05, 0.5, 0.1)).plot([0, 1], [0, 1])
        before = positions(fig)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            chart_footer(fig, None, IDS)
        self.assertEqual([], layout_warnings(caught))
        self.assertEqual(before, positions(fig))


if __name__ == "__main__":
    unittest.main()
