import hashlib
from pathlib import Path
from uuid import UUID

from main import load_receipts

BASE_DIR = Path(__file__).resolve().parent.parent
BACKUP_DIR = BASE_DIR / "backups"
RECOVERY_DIR = BASE_DIR / "recovered"


def calculate_hash(content):
    return hashlib.sha256(content).hexdigest()


def recover_files():
    receipts = load_receipts()

    if not receipts:
        print("No receipts found")
        return

    print("\n===== DEADLINE RESCUE RECOVERY =====")

    for receipt in receipts:
        if receipt.get("file_name") != "README.md":
            continue

        receipt_id = str(UUID(receipt["receipt_id"]))
        expected_hash = receipt["file_hash"]

        backup_file = BACKUP_DIR / receipt_id / "README.md"

        print("\nReceipt ID:", receipt_id)

        if not backup_file.is_file():
            print("Status: BACKUP MISSING")
            continue

        content = backup_file.read_bytes()

        if calculate_hash(content) != expected_hash:
            print("Status: BACKUP CORRUPTED")
            continue

        recovery_folder = RECOVERY_DIR / receipt_id
        recovery_folder.mkdir(parents=True, exist_ok=True)

        recovered_file = recovery_folder / "README.md"

        if not recovered_file.exists():
            with recovered_file.open("xb") as file:
                file.write(content)

        recovered_hash = calculate_hash(
            recovered_file.read_bytes()
        )

        if recovered_hash == expected_hash:
            print("Recovered File:", recovered_file)
            print("Status: RECOVERY VERIFIED")
        else:
            print("Status: RECOVERY FAILED")


if __name__ == "__main__":
    try:
        recover_files()
    except (OSError, ValueError, KeyError) as error:
        print("Error:", error)