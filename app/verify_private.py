import hashlib
import re
from pathlib import Path

from main import load_private_receipts

BASE_DIR = Path(__file__).resolve().parent.parent


def check_file(path, expected_hash):
    if any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
        return "INVALID PATH"

    if not path.is_file():
        return "MISSING"

    try:
        with path.open("rb") as file:
            actual_hash = hashlib.file_digest(file, "sha256").hexdigest()

        return "VERIFIED" if actual_hash == expected_hash else "MODIFIED"
    except OSError:
        return "READ ERROR"


def verify_private_submissions():
    receipts = load_private_receipts()

    print("\nPRIVATE SUBMISSION VERIFICATION")
    print("Total Receipts:", len(receipts))

    for receipt in receipts:
        receipt_id = receipt.get("receipt_id")
        filename = receipt.get("file_name")
        expected_hash = receipt.get("file_hash")

        if not isinstance(receipt_id, str) or not re.fullmatch(
            r"[a-zA-Z0-9_-]+", receipt_id
        ):
            print("Invalid receipt ID")
            continue

        if (
            not isinstance(filename, str)
            or filename in ("", ".", "..")
            or Path(filename).name != filename
            or "\x00" in filename
            or not isinstance(expected_hash, str)
            or not re.fullmatch(r"[a-fA-F0-9]{64}", expected_hash)
        ):
            print("Invalid receipt")
            continue

        submission = BASE_DIR / "submissions" / receipt_id / filename
        backup = BASE_DIR / "backups" / receipt_id / filename

        print("\nFile Name:", filename)
        print("Student ID:", receipt.get("student_id"))
        print("Submission Status:", check_file(submission, expected_hash.lower()))
        print("Backup Status:", check_file(backup, expected_hash.lower()))


if __name__ == "__main__":
    verify_private_submissions()