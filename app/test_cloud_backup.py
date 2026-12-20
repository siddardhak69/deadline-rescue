import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from moto import mock_aws

import cloud_backup as cloud


@mock_aws
class CloudTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, DEADLINE_RESCUE_BUCKET="rescue-test",
                                     AWS_REGION="us-east-1"))
        self.client, self.bucket = cloud.connect()
        self.client.create_bucket(Bucket=self.bucket)
        self.folder = Path(self.enterContext(TemporaryDirectory())) / "AutoBackup"
        self.path = self.folder / "draft.txt"
        self.assertEqual(self.scan(), 0)

    def scan(self):
        return cloud.scan(self.client, self.bucket, self.folder)

    def test_versions_and_restore(self):
        self.client.put_bucket_versioning(Bucket=self.bucket,
                                          VersioningConfiguration={"Status": "Enabled"})
        self.path.write_bytes(b"first")
        self.assertEqual(self.scan(), 0)
        self.assertEqual(self.scan(), 0)
        self.path.write_bytes(b"second")
        self.assertEqual(self.scan(), 0)
        versions = self.client.list_object_versions(Bucket=self.bucket)["Versions"]
        self.assertEqual(len(versions), 2)
        previous = next(v for v in versions if not v["IsLatest"])
        self.assertEqual(previous["Key"], "automatic-backups/draft.txt")
        data = self.client.get_object(Bucket=self.bucket, Key=previous["Key"],
                                      VersionId=previous["VersionId"])["Body"].read()
        self.assertEqual(data, b"first")

    def test_no_overwrite_without_versioning(self):
        self.path.write_bytes(b"draft")
        self.assertEqual(self.scan(), 1)
        self.assertEqual(self.client.list_objects_v2(Bucket=self.bucket)["KeyCount"], 0)

    def test_exclusions(self):
        hidden = self.folder / ".env"
        hidden.write_text("test")
        self.path.symlink_to(hidden)
        (self.folder / "nested").mkdir()
        self.assertEqual(self.scan(), 0)
        self.assertEqual(self.client.list_objects_v2(Bucket=self.bucket)["KeyCount"], 0)

    def test_missing_configuration(self):
        with patch.dict(os.environ, DEADLINE_RESCUE_BUCKET=""):
            with self.assertRaises(ValueError):
                cloud.connect()


if __name__ == "__main__":
    unittest.main()
