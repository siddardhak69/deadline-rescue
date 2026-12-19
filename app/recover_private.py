import re
import shutil
from pathlib import Path

from main import load_private_receipts
from verify_private import check_file

BASE_DIR = Path(__file__).resolve().parent.parent


def recover_private_file():
    receipts = load_private_receipts()

    if not receipts:
        print("No private receipts found")
        return

    print("\nAVAILABLE SUBMISSIONS")

    for index, receipt in enumerate(receipts, 1):
        print(index, receipt.get("file_name"))

    choice = input("\nSelect file number: ").strip()

    if not choice.isdecimal() or not 1 <= int(choice) <= len(receipts):
        print("Invalid selection")
        return

    receipt = receipts[int(choice) - 1]
    receipt_id = receipt.get("receipt_id")
    filename = receipt.get("file_name")
    expected_hash = receipt.get("file_hash")

    if (
        not isinstance(receipt_id, str)
        or not re.fullmatch(r"[a-zA-Z0-9_-]+", receipt_id)
        or not isinstance(filename, str)
        or filename in ("", ".", "..")
        or Path(filename).name != filename
        or "\x00" in filename
        or not isinstance(expected_hash, str)
        or not re.fullmatch(r"[a-fA-F0-9]{64}", expected_hash)
    ):
        print("Invalid receipt")
        return

    expected_hash = expected_hash.lower()
    backup = BASE_DIR / "backups" / receipt_id / filename
    folder = BASE_DIR / "recovered" / receipt_id
    destination = folder / filename

    if check_file(backup, expected_hash) != "VERIFIED":
        print("Recovery stopped: backup verification failed")
        return

    if folder.is_symlink() or folder.parent.is_symlink():
        print("Invalid recovery path")
        return

    folder.mkdir(parents=True, exist_ok=True)

    try:
        with backup.open("rb") as source:
            with destination.open("xb") as target:
                shutil.copyfileobj(source, target)
    except FileExistsError:
        print("Recovered file already exists")
    except OSError as error:
        print("Recovery failed:", error)
        return

    status = check_file(destination, expected_hash)

    print("\nFile Name:", filename)
    print("Recovery Status:", status)


if __name__ == "__main__":
    recover_private_file()