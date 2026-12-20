import argparse
import base64
import hashlib
import os
import stat
import time
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError

ROOT = Path(__file__).resolve().parent.parent
WATCH = ROOT / "submissions" / "AutoBackup"
LIMIT = 32 * 1024 * 1024


def connect():
    bucket = os.getenv("DEADLINE_RESCUE_BUCKET", "").strip()
    if not bucket:
        raise ValueError("Set DEADLINE_RESCUE_BUCKET or use Start Cloud.command")
    region = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION") or "us-east-2"
    return boto3.client("s3", region_name=region), bucket


def require_versions(client, bucket):
    if client.get_bucket_versioning(Bucket=bucket).get("Status") != "Enabled":
        raise ValueError("Enable S3 bucket versioning before uploading.")


def upload(client, bucket, key, data):
    digest = hashlib.sha256(data)
    result = client.put_object(
        Bucket=bucket, Key=key, Body=data,
        ChecksumSHA256=base64.b64encode(digest.digest()).decode(),
        Metadata={"sha256": digest.hexdigest()},
    )
    if result.get("VersionId") in (None, "null"):
        raise ValueError("Upload returned no version ID. Check bucket versioning.")
    return result["VersionId"]


def backup(client, bucket, path):
    if path.name.startswith((".", "~")) or not stat.S_ISREG(path.lstat().st_mode):
        return
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        before = os.fstat(f.fileno())
        if not stat.S_ISREG(before.st_mode):
            return
        data = f.read(LIMIT + 1)
        after = os.fstat(f.fileno())
    if len(data) > LIMIT:
        raise ValueError("32 MiB auto backup limit exceeded")
    if before.st_mtime_ns != after.st_mtime_ns or len(data) != after.st_size:
        return
    key = f"automatic-backups/{path.name}"
    try:
        info = client.head_object(Bucket=bucket, Key=key)
    except ClientError as error:
        if error.response["Error"]["Code"] not in ("404", "NoSuchKey"):
            raise
    else:
        if info["Metadata"].get("sha256") == hashlib.sha256(data).hexdigest():
            return
    require_versions(client, bucket)
    return upload(client, bucket, key, data)


def scan(client, bucket, folder):
    if folder.is_symlink() or folder.parent.is_symlink():
        raise ValueError("Use a real directory for submissions/AutoBackup")
    folder.mkdir(parents=True, exist_ok=True)
    failures = 0
    for path in folder.iterdir():
        try:
            if backup(client, bucket, path):
                print("Backup successful:", path.name, flush=True)
        except (OSError, ValueError, ClientError, BotoCoreError) as error:
            failures += 1
            print("Backup failed:", path.name, error, flush=True)
    return failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    client, bucket = connect()
    require_versions(client, bucket)
    print("Automatic Backup Running", flush=True)
    while True:
        failures = scan(client, bucket, WATCH)
        if args.once:
            return int(bool(failures))
        time.sleep(30)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, ClientError, BotoCoreError) as error:
        raise SystemExit(str(error))
