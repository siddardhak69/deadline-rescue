import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import api
from fastapi.testclient import TestClient


class TestDeadlineAPI(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.base = Path(self.temp.name)
        self.patcher = patch.object(api, "BASE_DIR", self.base)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        self.client = TestClient(api.app)
        self.addCleanup(self.client.close)

    def upload(self, name, content, student="STU001"):
        return self.client.post(
            "/submit",
            data={"student_id": student},
            files={"file": (name, content)}
        )

    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_valid_upload(self):
        response = self.upload("sample.txt", b"Test submission")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "SUBMITTED")

    def test_invalid_student(self):
        response = self.upload("sample.txt", b"Test", "STU@001")
        self.assertEqual(response.status_code, 400)

    def test_invalid_file_type(self):
        response = self.upload("sample.exe", b"Test")
        self.assertEqual(response.status_code, 400)

    def test_empty_file(self):
        response = self.upload("sample.pdf", b"")
        self.assertEqual(response.status_code, 400)

    def test_backup_and_receipt(self):
        content = b"Deadline Rescue Test"
        response = self.upload("sample.txt", content)
        self.assertEqual(response.status_code, 201)

        receipt = response.json()
        rid = receipt["receipt_id"]

        for folder in ("submissions", "backups"):
            path = self.base / folder / rid / "sample.txt"
            self.assertEqual(path.read_bytes(), content)

        saved = self.base / "private_data" / f"{rid}.json"
        self.assertEqual(json.loads(saved.read_text()), receipt)
        self.assertEqual(
            receipt["file_hash"],
            hashlib.sha256(content).hexdigest()
        )
        self.assertEqual(receipt["backup_status"], "VERIFIED")


if __name__ == "__main__":
    unittest.main(verbosity=2)