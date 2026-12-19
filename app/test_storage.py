import unittest

import boto3
from moto import mock_aws
from storage import S3Storage


@mock_aws
class TestS3Storage(unittest.TestCase):

    def setUp(self):
        self.bucket = "deadline-rescue-test"
        client = boto3.client("s3", region_name="us-east-1")
        client.create_bucket(Bucket=self.bucket)
        self.storage = S3Storage(self.bucket)

    def test_upload(self):
        result = self.storage.upload("sample.txt", b"Hello")
        self.assertTrue(result)

    def test_download(self):
        self.storage.upload("sample.txt", b"Deadline Rescue")
        result = self.storage.download("sample.txt")
        self.assertEqual(result, b"Deadline Rescue")

    def test_modified_file(self):
        self.storage.upload("sample.txt", b"Original")
        result = self.storage.verify("sample.txt", b"Modified")
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main(verbosity=2)