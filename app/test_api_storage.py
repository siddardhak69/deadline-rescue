import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import api
import boto3
from fastapi.testclient import TestClient
from moto import mock_aws
from storage import S3Storage


@mock_aws
class TestAPIStorage(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.base = Path(self.temp.name)
        self.patcher = patch.object(api, "BASE_DIR", self.base)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        self.bucket = "deadline-rescue-api-test"

        client = boto3.client("s3", region_name="us-east-1")
        client.create_bucket(Bucket=self.bucket)

        self.storage = S3Storage(self.bucket)
        api.app.state.storage = self.storage
        self.addCleanup(delattr, api.app.state, "storage")

        self.client = TestClient(api.app)
        self.addCleanup(self.client.close)

    def upload(self):
        return self.client.post(
            "/submit",
            data={"student_id": "STU001"},
            files={"file": ("sample.txt", b"Cloud Test")}
        )

    def test_api_s3_upload(self):
        response = self.upload()
        self.assertEqual(response.status_code, 201)

        receipt = response.json()
        key = f"submissions/{receipt['receipt_id']}/sample.txt"

        content = self.storage.download(key)
        self.assertEqual(content, b"Cloud Test")

    def test_cloud_verification_failure(self):
        with patch.object(self.storage, "upload", return_value=False):
            response = self.upload()

        self.assertEqual(response.status_code, 502)

        receipts = list((self.base / "private_data").glob("*.json"))
        self.assertEqual(len(receipts), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)