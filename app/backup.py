import hashlib
import subprocess
from pathlib import Path
from uuid import UUID

from main import load_receipts

BASE_DIR = Path(__file__).resolve().parent.parent
BACKUP_DIR = BASE_DIR / "backups"


def calculate_hash(content):
    return hashlib.sha256(content).hexdigest()


def find_original_file(expected_hash):
    file_path = BASE_DIR / "README.md"

    if file_path.is_file():
        content = file_path.read_bytes()

        if calculate_hash(content) == expected_hash:
            return content

    commits = subprocess.check_output(
        ["git", "log", "--format=%H", "--", "README.md"],
        cwd=BASE_DIR,
        text=True
    ).splitlines()

    for commit in commits:
        result = subprocess.run(
            ["git", "show", f"{commit}:README.md"],
            cwd=BASE_DIR,
            capture_output=True
        )

        if result.returncode == 0:
            if calculate_hash(result.stdout) == expected_hash:
                return result.stdout

    return None


def create_backup():
    receipts = load_receipts()

    if not receipts:
        print("No receipts found")
        return

    print("\n===== DEADLINE RESCUE BACKUP =====")

    for receipt in receipts:
        if receipt.get("file_name") != "README.md":
            continue

        receipt_id = str(UUID(receipt["receipt_id"]))
        expected_hash = receipt["file_hash"]

        print("\nReceipt ID:", receipt_id)

        content = find_original_file(expected_hash)

        if content is None:
            print("Original file version not found")
            continue

        folder = BACKUP_DIR / receipt_id
        folder.mkdir(parents=True, exist_ok=True)

        backup_file = folder / "README.md"

        if not backup_file.exists():
            with backup_file.open("xb") as file:
                file.write(content)

        backup_hash = calculate_hash(backup_file.read_bytes())

        if backup_hash == expected_hash:
            print("Backup Location:", backup_file)
            print("Status: BACKUP VERIFIED")
        else:
            print("Status: BACKUP CORRUPTED")


if __name__ == "__main__":
    try:
        create_backup()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print("Error:", error)