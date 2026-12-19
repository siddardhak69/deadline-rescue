import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app import api
from fastapi import HTTPException, UploadFile
from io import BytesIO


class ApiDeadlineTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(api, "BASE_DIR", self.root))
        self.enterContext(patch.dict(os.environ))
        os.environ.pop("DEADLINE_RESCUE_DUE", None)

    def upload(self):
        return api.submit_file("TEST01", UploadFile(BytesIO(b"demo"), filename="demo.txt"))

    def test_receipts(self):
        for due, status in [(None, "NOT_SET"), ("2099-01-01T00:00:00Z", "ON_TIME"),
                            ("2000-01-01T00:00:00Z", "LATE")]:
            with self.subTest(status=status):
                if due:
                    os.environ["DEADLINE_RESCUE_DUE"] = due
                receipt = self.upload()
                self.assertEqual(receipt["deadline_status"], status)
                path = self.root / "private_data" / (receipt["receipt_id"] + ".json")
                self.assertEqual(json.loads(path.read_text()), receipt)
                self.assertEqual(receipt["backup_status"], "VERIFIED")

    def test_invalid_deadline(self):
        os.environ["DEADLINE_RESCUE_DUE"] = "invalid"
        with self.assertRaises(HTTPException) as error:
            self.upload()
        self.assertEqual(error.exception.status_code, 500)
        self.assertFalse(list(self.root.iterdir()))
