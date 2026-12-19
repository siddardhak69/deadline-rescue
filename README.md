# Deadline Rescue

A local assignment recovery portal built with Python, FastAPI, PostgreSQL and Docker Compose. Upload a document, see its deadline classification, then download a verified copy if the original disappears.

## Try the portal on macOS

Install Docker with Compose and run these commands from the repository root in one terminal. Use a fresh local demo with synthetic files. The generated credentials last for this shell session. Keep the database password in a password manager to reopen an existing volume.

```bash
export DR_DB_PASSWORD=$(openssl rand -hex 24)
export DR_STUDENT=$(openssl rand -hex 16)
export DR_ADMIN=$(openssl rand -hex 16)
export DEADLINE_RESCUE_DUE=2099-01-01T00:00:00Z
docker compose up --build -d
echo "$DR_STUDENT"
```

Open [the portal](http://127.0.0.1:8765) and sign in as `student` with the displayed password. Use a private browser window for `admin` with the value of `DR_ADMIN`. Keep passwords off screen during demos. The example deadline is for testing. Use a timezone-aware timestamp for an actual exercise.

1. Upload a small TXT, PDF, DOC or DOCX file (maximum 25 MiB). Check the timestamp and status.
2. Choose **Recover** and compare the download with the source. The portal logs verified downloads and blocks missing or altered backups.
3. Inspect recent activity as admin. Stop the stack with `docker compose down`. Named volumes persist.

## Architecture

```mermaid
flowchart TD
  Browser[Local browser] --> API[FastAPI account checks]
  API --> DB[(PostgreSQL receipts and activity)]
  API --> Files[Original and backup copies]
  Files --> Verify[SHA-256 comparison]
  DB --> Verify
  Verify -->|Match| Download[Download]
  Verify -->|Mismatch| Block[Block recovery]
```

Each upload gets a unique ID. The portal checks both saved copies against the uploaded bytes. Recovery looks up the owner and stored digest before reading the backup. The admin can review all records. Other accounts see only their own. Times use UTC and equality counts as on time.

## Verification

[Local tests](https://github.com/siddardhak69/deadline-rescue/actions/workflows/local-tests.yml) run 20 tests and check dashboard syntax. [Portal integration](https://github.com/siddardhak69/deadline-rescue/actions/workflows/portal.yml) runs a disposable Compose stack, checks account isolation and recovery, and exercises the UI with synthetic assignments. Download the portal-demo artifact from a successful run for screenshots and a short walkthrough.

## Limits

This is a loopback-only prototype with HTTP Basic authentication and fixed demo accounts. Both copies share one host. A compromised host or database can invalidate the integrity check. The activity history is not tamper-proof. There is no independent timestamp authority, malware scanner, or off-site disaster recovery. Use synthetic files only.

The [original CLI](docs/legacy.md), FastAPI sample and Streamlit dashboard use separate local JSON receipts. They do not share portal accounts or data. The Compose demo does not call AWS. Older S3 examples require separate configuration and may incur charges.

## Author

Siddardha Kattepogu · Texas Tech University
