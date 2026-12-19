import hashlib
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RECEIPTS_FILE = BASE_DIR / "data" / "receipts.json"


def generate_file_hash(file_path):
    return hashlib.sha256(file_path.read_bytes()).hexdigest()


def verify_submission():
    with RECEIPTS_FILE.open("r", encoding="utf-8") as file:
        receipts = json.load(file)

    matches = [
        receipt for receipt in receipts
        if receipt["file_name"] == "README.md"
    ]

    if not matches:
        print("No receipt found")
        return

    receipt = matches[0]
    file_path = BASE_DIR / "README.md"

    print("Deadline Rescue - Integrity Verification")
    print("Receipt ID:", receipt["receipt_id"])
    print("File Name:", receipt["file_name"])

    if not file_path.is_file():
        print("Status: MISSING")
        return

    original_hash = receipt["file_hash"]
    current_hash = generate_file_hash(file_path)

    print("Original Hash:", original_hash)
    print("Current Hash:", current_hash)

    if original_hash == current_hash:
        print("Status: VERIFIED")
    else:
        print("Status: MODIFIED")


if __name__ == "__main__":
    verify_submission()