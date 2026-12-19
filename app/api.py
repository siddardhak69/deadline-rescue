import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

if __package__:
    from .submit import deadline_status, load_deadline
else:
    from submit import deadline_status, load_deadline


app = FastAPI(
    title="Deadline Rescue API",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent.parent
MAX_SIZE = 25 * 1024 * 1024


@app.get("/")
def home():
    return {
        "project": "Deadline Rescue",
        "status": "API Running"
    }


@app.post("/submit", status_code=201)
def submit_file(
    student_id: str = Form(...),
    file: UploadFile = File(...)
):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", student_id):
        raise HTTPException(400, "Invalid student ID")

    filename = file.filename or ""

    if (
        Path(filename).name != filename
        or "\\" in filename
        or "\x00" in filename
        or Path(filename).suffix.lower()
        not in {".pdf", ".doc", ".docx", ".txt"}
    ):
        raise HTTPException(400, "Invalid file name or type")

    content = file.file.read(MAX_SIZE + 1)

    if not content:
        raise HTTPException(400, "Empty file")

    if len(content) > MAX_SIZE:
        raise HTTPException(413, "File exceeds 25 MB")

    try:
        due = load_deadline()
    except ValueError as error:
        raise HTTPException(500, "Invalid server deadline configuration") from error

    submitted_at = datetime.now(timezone.utc)
    receipt_id = str(uuid4())
    file_hash = hashlib.sha256(content).hexdigest()

    for folder in ("submissions", "backups"):
        directory = BASE_DIR / folder / receipt_id
        directory.mkdir(parents=True, exist_ok=False)

        destination = directory / filename
        destination.write_bytes(content)

        saved_hash = hashlib.sha256(
            destination.read_bytes()
        ).hexdigest()

        if saved_hash != file_hash:
            raise HTTPException(500, "Verification failed")
        storage = getattr(app.state, "storage", None)

    if storage is not None:
        key = f"submissions/{receipt_id}/{filename}"

        try:
            verified = storage.upload(key, content)
        except Exception as error:
            raise HTTPException(
                502, "Cloud backup failed"
            ) from error

        if not verified:
            raise HTTPException(
                502, "Cloud verification failed"
            )
    receipt = {
        "receipt_id": receipt_id,
        "student_id": student_id,
        "file_name": filename,
        "file_size_bytes": len(content),
        "file_hash": file_hash,
        "submitted_at": submitted_at.isoformat(),
        "deadline": due.isoformat() if due else None,
        "deadline_status": deadline_status(submitted_at, due),
        "status": "SUBMITTED",
        "backup_status": "VERIFIED"
    }

    private_dir = BASE_DIR / "private_data"
    private_dir.mkdir(exist_ok=True)

    receipt_path = private_dir / f"{receipt_id}.json"
    receipt_path.write_text(
        json.dumps(receipt, indent=4),
        encoding="utf-8"
    )

    return receipt
