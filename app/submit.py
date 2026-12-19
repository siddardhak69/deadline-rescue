import hashlib
import json
import os
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SUBMISSIONS_DIR = BASE_DIR / "submissions"
BACKUP_DIR = BASE_DIR / "backups"
PRIVATE_DIR = BASE_DIR / "private_data"

ALLOWED_TYPES = {".pdf", ".doc", ".docx", ".txt"}
MAX_SIZE = 25 * 1024 * 1024


def calculate_hash(content):
    return hashlib.sha256(content).hexdigest()


def select_file():
    result = subprocess.run(
        [
            "osascript",
            "-e",
            'POSIX path of (choose file with prompt "Select your assignment")'
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return None

    return Path(result.stdout.rstrip("\n"))


def load_deadline():
    value = os.getenv("DEADLINE_RESCUE_DUE")
    if value is None:
        return None
    try:
        due = datetime.fromisoformat(value.strip())
        if due.tzinfo is not None:
            return due.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        pass
    raise ValueError("Set DEADLINE_RESCUE_DUE with a timezone, e.g. 2026-12-20T23:59:00-06:00")


def deadline_status(submitted_at, due):
    if due is None:
        return "NOT_SET"
    return "ON_TIME" if submitted_at <= due else "LATE"


def submit_file():
    due = load_deadline()
    print("\n===== DEADLINE RESCUE =====")
    print("Student Submission System")

    student_id = input("Enter Student ID: ").strip()

    if not student_id:
        print("Student ID is required")
        return

    source = select_file()

    if source is None:
        print("File selection cancelled")
        return

    if not source.is_file():
        print("Invalid file")
        return

    if source.suffix.lower() not in ALLOWED_TYPES:
        print("Only PDF, DOC, DOCX and TXT files are allowed")
        return

    if source.stat().st_size > MAX_SIZE:
        print("File exceeds 25 MB")
        return

    content = source.read_bytes()

    if not content:
        print("Empty files are not allowed")
        return

    submitted_at = datetime.now(timezone.utc)
    receipt_id = str(uuid.uuid4())
    file_hash = calculate_hash(content)

    submission_folder = SUBMISSIONS_DIR / receipt_id
    backup_folder = BACKUP_DIR / receipt_id

    submission_folder.mkdir(parents=True)
    backup_folder.mkdir(parents=True)
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)

    submission_file = submission_folder / source.name
    backup_file = backup_folder / source.name

    submission_file.write_bytes(content)
    backup_file.write_bytes(content)

    if calculate_hash(submission_file.read_bytes()) != file_hash:
        print("Submission verification failed")
        return

    if calculate_hash(backup_file.read_bytes()) != file_hash:
        print("Backup verification failed")
        return

    receipt = {
        "receipt_id": receipt_id,
        "student_id": student_id,
        "file_name": source.name,
        "file_size_bytes": len(content),
        "file_hash": file_hash,
        "submitted_at": submitted_at.isoformat(),
        "deadline": due.isoformat() if due else None,
        "deadline_status": deadline_status(submitted_at, due),
        "status": "SUBMITTED",
        "backup_status": "VERIFIED"
    }

    receipt_file = PRIVATE_DIR / f"{receipt_id}.json"

    with receipt_file.open("x", encoding="utf-8") as file:
        json.dump(receipt, file, indent=4)

    print("\n===== SUBMISSION SUCCESSFUL =====")
    print("Receipt ID:", receipt_id)
    print("Student ID:", student_id)
    print("File Name:", source.name)
    print("File Size:", len(content), "bytes")
    print("SHA-256:", file_hash)
    print("Submitted At:", receipt["submitted_at"])
    if due:
        print("Deadline (UTC):", receipt["deadline"])
    print("Deadline Status:", receipt["deadline_status"])
    print("Status: SUBMITTED")
    print("Backup Status: VERIFIED")


if __name__ == "__main__":
    try:
        submit_file()
    except (OSError, ValueError) as error:
        print("Error:", error)
