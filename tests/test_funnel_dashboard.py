import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from funnel_dashboard import DashboardError, render

BASELINE = (
    Path(__file__).resolve().parents[1]
    / "reports"
    / "funnel-baseline-2026-12-08.json"
)


def baseline():
    return json.loads(BASELINE.read_text(encoding="utf-8"))


class FunnelDashboardTests(unittest.TestCase):
    def test_baseline_renders_unknown_not_zero(self):
        markdown = render([baseline()])
        self.assertIn(
            "| 2026-12-08T13:23:00+07:00 | Unknown | Unknown | Unknown | 0 | 0 | 0 | 0 | 0 | 0 |",
            markdown,
        )
        self.assertIn("Unknown means not measured", markdown)

    def test_value_without_evidence_fails(self):
        report = baseline()
        report["evidence"] = [
            item for item in report["evidence"] if item["metric"] != "verified_owners"
        ]
        with self.assertRaises(DashboardError):
            render([report])

    def test_markdown_injection_is_escaped(self):
        report = baseline()
        report["measurement_notes"] = ["bad | row\n<script>alert(1)</script>"]
        markdown = render([report])
        self.assertIn("bad \\| row &lt;script&gt;", markdown)
        self.assertNotIn("<script>", markdown)

    def test_duplicate_timestamps_fail(self):
        with self.assertRaises(DashboardError):
            render([baseline(), copy.deepcopy(baseline())])


if __name__ == "__main__":
    unittest.main()
