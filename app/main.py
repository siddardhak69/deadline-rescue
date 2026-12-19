import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from submit import submit_file

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PRIVATE_DIR = BASE_DIR / "private_data"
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


def display_receipts(receipts):
    if not receipts:
        print("No receipts available")
        return

    print("\nTotal Receipts:", len(receipts))

    for number, receipt in enumerate(receipts, start=1):
        print("\n" + "=" * 55)
        print("Receipt Number:", number)
        print("Receipt ID:", receipt.get("receipt_id"))
        print("Student ID:", receipt.get("student_id"))
        print("File Name:", receipt.get("file_name"))
        print("File Hash:", receipt.get("file_hash"))
        print("Submitted At:", receipt.get("submitted_at"))
        print("Status:", receipt.get("status"))

        if receipt.get("deadline"):
            print("Deadline (UTC):", receipt["deadline"])
        if "deadline_status" in receipt:
            print("Deadline Status:", receipt["deadline_status"])

        if "file_size_bytes" in receipt:
            print("File Size:", receipt["file_size_bytes"], "bytes")

        if "backup_status" in receipt:
            print("Backup Status:", receipt["backup_status"])

        print("=" * 55)


def view_receipts():
    display_receipts(load_receipts())


def load_private_receipts():
    receipts = []

    if not PRIVATE_DIR.exists():
        return receipts

    for file_path in PRIVATE_DIR.glob("*.json"):
        try:
            receipt = json.loads(
                file_path.read_text(encoding="utf-8")
            )

            if isinstance(receipt, dict) and "receipt_id" in receipt:
                receipts.append(receipt)

        except (OSError, ValueError):
            print("Unable to read:", file_path.name)

    receipts.sort(
        key=lambda item: str(item.get("submitted_at", "")),
        reverse=True
    )

    return receipts


def view_private_receipts():
    print("\n===== PRIVATE SUBMISSION RECEIPTS =====")
    display_receipts(load_private_receipts())


def main():
    while True:
        print("\n========== DEADLINE RESCUE ==========")
        print("1. View Sample Receipts")
        print("2. Generate Sample Receipt")
        print("3. Exit")
        print("4. View Private Submission Receipts")
        print("5. Submit New File")
        print("=====================================")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                view_receipts()
            elif choice == "2":
                create_receipt()
            elif choice == "3":
                print("Exiting Deadline Rescue")
                break
            elif choice == "4":
                view_private_receipts()
            elif choice == "5":
                submit_file()
            else:
                print("Invalid choice. Try again.")
        except (OSError, ValueError, KeyError) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
