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