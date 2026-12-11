import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from clone_snapshot import SnapshotError, normalize

CAPTURED = "2026-12-11T09:00:00Z"
REPO = "Secure-Supplies/securesupplies-agent-network"


def payload():
    return {
        "count": 5,
        "uniques": 3,
        "clones": [
            {"timestamp": "2026-12-10T00:00:00Z", "count": 2, "uniques": 1},
            {"timestamp": "2026-12-09T00:00:00Z", "count": 3, "uniques": 2},
        ],
    }


class CloneSnapshotTests(unittest.TestCase):
    def test_normalizes_and_sorts_daily_rows(self):
        result = normalize(payload(), REPO, CAPTURED)
        self.assertEqual([row["date"] for row in result["daily"]], ["2026-12-09", "2026-12-10"])
        self.assertTrue(result["totals_match"])
        self.assertEqual(result["window_days"], 2)

    def test_rejects_uniques_above_count(self):
        bad = payload()
        bad["uniques"] = 6
        with self.assertRaises(SnapshotError):
            normalize(bad, REPO, CAPTURED)

    def test_rejects_boolean_counts(self):
        bad = payload()
        bad["count"] = True
        with self.assertRaises(SnapshotError):
            normalize(bad, REPO, CAPTURED)

    def test_rejects_duplicate_dates(self):
        bad = payload()
        bad["clones"][1]["timestamp"] = "2026-12-10T12:00:00Z"
        with self.assertRaises(SnapshotError):
            normalize(bad, REPO, CAPTURED)

    def test_records_total_mismatch_without_rewriting(self):
        bad = payload()
        bad["count"] = 7
        result = normalize(bad, REPO, CAPTURED)
        self.assertFalse(result["totals_match"])
        self.assertEqual(result["daily_count_sum"], 5)


if __name__ == "__main__":
    unittest.main()
