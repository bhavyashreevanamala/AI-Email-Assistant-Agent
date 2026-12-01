import tempfile
import unittest
from pathlib import Path

from database import get_draft, list_drafts, save_draft


class DatabaseTests(unittest.TestCase):
    def test_saved_draft_can_be_opened_after_reinitializing(self):
        with tempfile.TemporaryDirectory() as folder:
            db_path = Path(folder) / "test.db"
            draft_id = save_draft(
                request_text="Ask for leave",
                action="new_email",
                subject="Leave request",
                body="Hello [Recipient], may I take leave?",
                db_path=db_path,
            )

            opened = get_draft(draft_id, db_path=db_path)
            self.assertIsNotNone(opened)
            self.assertEqual(opened.subject, "Leave request")
            self.assertEqual(len(list_drafts(db_path=db_path)), 1)

    def test_only_email_drafts_can_be_saved(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                save_draft(
                    request_text="Classify this",
                    action="categorize",
                    subject="",
                    body="",
                    db_path=Path(folder) / "test.db",
                )


if __name__ == "__main__":
    unittest.main()
