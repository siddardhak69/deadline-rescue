import hashlib

import boto3


class S3Storage:

    def __init__(self, bucket_name):
        self.bucket_name = bucket_name
        self.client = boto3.client("s3", region_name="us-east-1")

    def upload(self, key, content):
        self.client.put_object(
            Bucket=self.bucket_name,
            Key=key,
            Body=content,
            ServerSideEncryption="AES256"
        )

        return self.verify(key, content)

    def download(self, key):
        response = self.client.get_object(
            Bucket=self.bucket_name,
            Key=key
        )

        return response["Body"].read()

    def verify(self, key, original):
        downloaded = self.download(key)

        original_hash = hashlib.sha256(original).hexdigest()
        downloaded_hash = hashlib.sha256(downloaded).hexdigest()

        return original_hash == downloaded_hash