import tempfile
import unittest
from pathlib import Path
from tools.ssg_orchestrator import stage_task, validate_copy

class OrchestratorTests(unittest.TestCase):
    def test_valid_internal_copy(self):
        self.assertEqual(validate_copy("telegram", "A concise product update."), [])

    def test_rejects_prohibited_copy(self):
        bad = "The word " + "hydrogen" + " gas" + " is not allowed."
        self.assertIn("PROHIBITED_COPY_TERM", validate_copy("telegram", bad))

    def test_linkedin_restriction(self):
        bad = "Reference: " + "Stanley" + " Meyer"
        self.assertIn("LINKEDIN_COPY_RESTRICTED_TERM", validate_copy("linkedin", bad))

    def test_required_hardware_link_for_social_post(self):
        errors = validate_copy("telegram", "A new update.", "social_post")
        self.assertIn("REQUIRED_HARDWARE_LINK_MISSING", errors)

    def test_dry_run_is_required(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "LIVE_EXECUTION_DISABLED"):
                stage_task(platform="telegram", account_label="test", agent_id="agent-test",
                           owner_name="Human Owner", text="Test", dry_run=False,
                           queue_path=Path(temp) / "queue.sqlite3")

    def test_idempotent_same_day_staging(self):
        with tempfile.TemporaryDirectory() as temp:
            queue = Path(temp) / "queue.sqlite3"
            args = dict(platform="telegram", account_label="test-account",
                        agent_id="agent-test", owner_name="Human Owner",
                        text="Internal test task", queue_path=queue)
            first = stage_task(**args)
            second = stage_task(**args)
            self.assertEqual(first["status"], "STAGED_DRY_RUN")
            self.assertEqual(second["status"], "SKIPPED_DUPLICATE_SAME_DAY")

if __name__ == "__main__":
    unittest.main()
