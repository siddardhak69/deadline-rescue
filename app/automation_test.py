from s3_recovery import s3, bucket, recover
from uuid import uuid4

key = f"submissions/{uuid4().hex}_assignment.txt"

s3.put_object(Bucket=bucket, Key=key, Body=b"Original Assignment")
print("Version 1 uploaded")

s3.put_object(Bucket=bucket, Key=key, Body=b"Updated Assignment")
print("Version 2 uploaded")

file = recover(key)
print("Previous version recovered")

if file.read_bytes() == b"Original Assignment":
    print("PASS")
else:
    print("FAIL")
