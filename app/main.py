import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RECEIPTS_FILE = DATA_DIR / "receipts.json"


def generate_file_hash(file_path):
    return hashlib.sha256(file_path.read_bytes()).hexdigest()


def load_receipts():
    if not RECEIPTS_FILE.exists():
        return []

    content = RECEIPTS_FILE.read_text().strip()
    return json.loads(content) if content else []


def save_receipts(receipts):
    DATA_DIR.mkdir(exist_ok=True)

    with open(RECEIPTS_FILE, "w") as file:
        json.dump(receipts, file, indent=4)


def create_receipt(student_id, file_path):
    receipt = {
        "receipt_id": str(uuid.uuid4()),
        "student_id": student_id,
        "file_name": file_path.name,
        "file_hash": generate_file_hash(file_path),
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "status": "Recorded"
    }

    receipts = load_receipts()
    receipts.append(receipt)
    save_receipts(receipts)

    return receipt


def main():
    print("=" * 45)
    print("          DEADLINE RESCUE")
    print("=" * 45)

    file_path = BASE_DIR / "README.md"

    if not file_path.is_file():
        print("File not found.")
        return

    receipt = create_receipt("STU001", file_path)

    print("\nReceipt generated successfully!")
    print("Receipt ID:", receipt["receipt_id"])
    print("Student ID:", receipt["student_id"])
    print("File Name:", receipt["file_name"])
    print("File Hash:", receipt["file_hash"])
    print("Submitted At:", receipt["submitted_at"])
    print("Status:", receipt["status"])


if __name__ == "__main__":
    main()