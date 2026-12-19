import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import main
import submit


class DeadlineTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ))
        os.environ.pop("DEADLINE_RESCUE_DUE", None)
        self.now = datetime(2026, 12, 21, 5, 59, tzinfo=timezone.utc)

    def test_before(self):
        self.assertEqual(submit.deadline_status(self.now, self.now + timedelta(seconds=1)), "ON_TIME")

    def test_exact_with_offset(self):
        os.environ["DEADLINE_RESCUE_DUE"] = "2026-12-20T23:59:00-06:00"
        self.assertEqual(submit.load_deadline(), self.now)
        self.assertEqual(submit.deadline_status(self.now, submit.load_deadline()), "ON_TIME")

    def test_after(self):
        self.assertEqual(submit.deadline_status(self.now + timedelta(microseconds=1), self.now), "LATE")

    def test_unset(self):
        self.assertEqual(submit.deadline_status(self.now, submit.load_deadline()), "NOT_SET")

    def test_invalid(self):
        for value in ("", "invalid", "2026-12-20T23:59", "2026-02-30T00:00Z"):
            os.environ["DEADLINE_RESCUE_DUE"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                submit.submit_file()

    def test_legacy_display(self):
        with redirect_stdout(io.StringIO()) as output:
            main.display_receipts([{"receipt_id": "legacy"}])
        self.assertIn("legacy", output.getvalue())

    def test_late_file_saved_and_displayed(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        source = root / "assignment.txt"
        source.write_bytes(b"assignment")
        os.environ["DEADLINE_RESCUE_DUE"] = "2000-01-01T00:00Z"
        self.enterContext(patch.multiple(submit, SUBMISSIONS_DIR=root/"files",
                                        BACKUP_DIR=root/"backups", PRIVATE_DIR=root/"private"))
        self.enterContext(patch.object(main, "PRIVATE_DIR", root/"private"))
        self.enterContext(patch.object(submit, "select_file", return_value=source))
        self.enterContext(patch("builtins.input", side_effect=["5", "TEST", "4", "3"]))
        with redirect_stdout(io.StringIO()) as output:
            main.main()
        receipt, = main.load_private_receipts()
        self.assertEqual(receipt["deadline_status"], "LATE")
        self.assertEqual(receipt["deadline"], "2000-01-01T00:00:00+00:00")
        self.assertEqual(output.getvalue().count("Deadline Status: LATE"), 2)
        for folder in ("files", "backups"):
            self.assertEqual((root/folder/receipt["receipt_id"]/source.name).read_bytes(), source.read_bytes())
