from cloud_backup import connect
from pathlib import Path
from uuid import uuid4

s3, bucket = connect()

def recover(key):
    folder = Path(__file__).resolve().parent.parent / "recovered"
    folder.mkdir(exist_ok=True)
    pages = s3.get_paginator("list_object_versions")
    for page in pages.paginate(Bucket=bucket, Prefix=key):
        for version in page.get("Versions", []):
            if version["Key"] == key and not version["IsLatest"]:
                destination = folder / f"{uuid4().hex[:8]}_{Path(key).name}"
                s3.download_file(
                    bucket,
                    key,
                    str(destination),
                    ExtraArgs={"VersionId": version["VersionId"]}
                )
                return destination
    raise ValueError("No previous version found")

if __name__ == "__main__":
    file = recover("test.txt")
    print("Recovered:", file.name)
    print("PASS" if file.read_text().strip() == "Deadline Rescue - Version 1" else "FAIL")
