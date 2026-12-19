# Deadline Rescue

A Python-based submission recovery project designed to help verify student assignments after system failures, data loss, or backup restoration.

## Problem Statement

When an academic submission portal crashes, students may lose their submitted assignments. Restoring a backup can leave some submissions missing or modified.

Deadline Rescue aims to identify these issues using submission receipts, timestamps, and file integrity verification.

## Current Features

- Unique submission receipt generation
- SHA-256 file hashing
- UTC submission timestamps
- Student ID tracking
- JSON-based receipt storage

## Technology Stack

- Python 3.11
- JSON
- Hashlib
- UUID
- Git and GitHub

## How to Run

Clone the repository.

```bash
git clone https://github.com/siddardhak69/deadline-rescue.git
cd deadline-rescue
python3 app/main.py
```

The current prototype uses README.md as a sample submission and saves generated receipts in `data/receipts.json`.

## Development Roadmap

- [x] Submission receipt generation
- [x] File hash generation
- [x] Local receipt storage
- [x] File integrity verification
- [x] Missing submission detection
- [x] Deadline validation
- [x] Automated backup and recovery
- [ ] REST API using FastAPI
- [ ] AWS S3 integration
- [ ] Web dashboard
- [ ] Docker deployment
- [ ] Automated testing with GitHub Actions

## Project Status

Under active development.

## Author

Siddardha Kattepogu

M.S. in Computer Science  
Texas Tech University

## Getting Started

### Requirements

- Python 3.11 or later
- Git
- macOS for the current file selection interface

### Installation

```bash
git clone https://github.com/siddardhak69/deadline-rescue.git
cd deadline-rescue
```

### Run the Application

```bash
python3 app/main.py
```

## Menu Options

| Option | Function |
|--------|----------|
| 1 | View Sample Receipts |
| 2 | Generate Sample Receipt |
| 3 | Exit |
| 4 | View Private Submission Receipts |
| 5 | Submit New File |

## Private submission deadlines

Set one deadline for all submissions in a local session. Replace the example
with the assignment's ISO 8601 date, time and UTC offset (or Z for UTC).

```bash
DEADLINE_RESCUE_DUE="2026-12-20T23:59:00-06:00" python3 app/main.py
```

Option 5 records the local computer's time in UTC after reading the file,
before saving and verifying copies. Submissions at or before the exact
deadline are ON_TIME. Later files are still saved and marked LATE.
Without the variable, the status is NOT_SET. Invalid or timezone-free
values stop submission before any files are written. Option 4 shows
the saved result. Older receipts remain readable.

The clock and deadline are locally controlled. These receipts cannot
independently prove submission time to an instructor.

Run tests with `python3 -m unittest discover -s tests`.

## Supported File Formats

- PDF
- DOC
- DOCX
- TXT

Maximum file size is 25 MB.

## File Integrity Verification

Verify submitted files and their backups against
the SHA-256 hashes stored in their receipts.

```bash
python3 app/verify_private.py
```

Possible verification results include:

- VERIFIED
- MODIFIED
- MISSING

## File Recovery

Restore a verified backup into a separate recovery
directory while preserving the original submission.

```bash
python3 app/recover_private.py
```

Existing recovered files are protected against
accidental overwriting.

## Privacy and Data Storage

The following directories are excluded from Git
through .gitignore.

- submissions/
- private_data/
- backups/
- recovered/

Private submissions and receipts are stored locally.
The current implementation uses local storage.
Cloud storage integration is planned.

## Upcoming Features

- [ ] Automated unit testing
- [ ] FastAPI REST API
- [ ] AWS S3 integration
- [ ] User authentication
- [ ] Docker deployment
- [ ] CI/CD pipeline
