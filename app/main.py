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

    content = RECEIPTS_FILE.read_text(encoding="utf-8").strip()

    if not content:
        return []

    receipts = json.loads(content)

    if not isinstance(receipts, list):
        raise ValueError("Invalid receipt format")

    return receipts


def save_receipts(receipts):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    temp_file = RECEIPTS_FILE.with_suffix(".tmp")
    temp_file.write_text(
        json.dumps(receipts, indent=4),
        encoding="utf-8"
    )
    temp_file.replace(RECEIPTS_FILE)


def create_receipt():
    file_path = BASE_DIR / "README.md"

    if not file_path.is_file():
        print("File not found")
        return

    receipts = load_receipts()
    file_hash = generate_file_hash(file_path)

    for receipt in receipts:
        if (
            receipt.get("student_id") == "STU001"
            and receipt.get("file_name") == file_path.name
            and receipt.get("file_hash") == file_hash
        ):
            print("Receipt already exists")
            print("Receipt ID:", receipt["receipt_id"])
            return

    receipt = {
        "receipt_id": str(uuid.uuid4()),
        "student_id": "STU001",
        "file_name": file_path.name,
        "file_hash": file_hash,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "status": "Recorded"
    }

    receipts.append(receipt)
    save_receipts(receipts)

    print("Receipt generated successfully")
    print("Receipt ID:", receipt["receipt_id"])


def view_receipts():
    receipts = load_receipts()

    if not receipts:
        print("No receipts available")
        return

    print("\nTotal Receipts:", len(receipts))

    for number, receipt in enumerate(receipts, start=1):
        print("\n" + "=" * 50)
        print("Receipt Number:", number)
        print("Receipt ID:", receipt["receipt_id"])
        print("Student ID:", receipt["student_id"])
        print("File Name:", receipt["file_name"])
        print("File Hash:", receipt["file_hash"])
        print("Submitted At:", receipt["submitted_at"])
        print("Status:", receipt["status"])
        print("=" * 50)


def main():
    while True:
        print("\n===== DEADLINE RESCUE =====")
        print("1. View All Receipts")
        print("2. Generate Sample Receipt")
        print("3. Exit")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                view_receipts()
            elif choice == "2":
                create_receipt()
            elif choice == "3":
                print("Exiting Deadline Rescue")
                break
            else:
                print("Invalid choice. Try again.")
        except (OSError, ValueError, KeyError) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()