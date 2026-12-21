# Deadline Rescue

Upload an assignment, check whether it arrived on time, and recover a verified copy if you lose the original.

**[Open the Render demo](https://deadline-rescue-34vv.onrender.com/)** · Sign-in required. The service may take a moment to wake up. Use sample files only. Storage on this demo is temporary and files can disappear after a restart or redeploy. To try it without hosted credentials, follow the local setup below.

## Walkthrough

1. **Upload** a sample document. The responsive dashboard shows a full-screen celebration after a successful upload. Use **Motion** to turn effects off.
2. **Find** a file by name or select **Submissions**, **On time**, or **Late**. Deadline classification requires a configured due date.
3. **Recover** the file. FastAPI compares the backup's SHA-256 digest with the upload record before allowing a download.

The Render portal and the optional macOS S3 backup tool are separate. Uploading to the portal does not create an S3 backup.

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
  Browser[Web browser] --> API[FastAPI account checks]
  API --> DB[(Receipts and activity)]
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

The local Docker Compose setup uses PostgreSQL and binds to loopback. The hosted demo runs on Render. Both use HTTP Basic authentication and fixed demo accounts. Both copies share one host. A compromised host or database can invalidate the integrity check. The activity history is not tamper-proof. There is no independent timestamp authority, malware scanner, or off-site disaster recovery. Use synthetic files only.

The [original CLI](docs/legacy.md), FastAPI sample and Streamlit dashboard use separate local JSON receipts. They do not share portal accounts or data. The Compose demo does not call AWS. Older S3 examples require separate configuration and may incur charges.

## Cloud dashboard and automatic backups on macOS

Use a dedicated private S3 bucket with versioning enabled and an existing AWS profile. The dashboard lists versions across the bucket. The profile needs ListBucket, ListBucketVersions, GetBucketVersioning, GetObject, GetObjectVersion and PutObject. The default region is us-east-2. Set AWS_REGION if yours differs. Requests and stored versions can incur charges.

From a fresh checkout, run `bash "Start Cloud.command"` or open the launcher in Finder. It uses a project virtual environment and installs missing dependencies. Enter the bucket name or set DEADLINE_RESCUE_BUCKET in your shell. Never paste credentials into the project.

- Press Enter for dashboard only. Choose y to also upload existing and changed files in submissions/AutoBackup every 30 seconds. Stop any previous cloud watcher first. The offline watcher also uses this directory. Review its contents before opting in.
- Use a synthetic text file to test. Look for Backup successful, change the file, then refresh the dashboard. Select its earlier version under Recover File and compare the restored copy in recovered/ with the original. A startup message alone does not confirm an upload.
- Automatic scans ignore nested directories, symlinks and names starting with a dot or tilde. Files above 32 MiB are rejected. Deleting a local file does not delete its backups. Ctrl+C stops the launcher. Check the terminal for AWS errors.
- For a single scan with the bucket variable set, run `.venv/bin/python app/cloud_backup.py --once`. Run the simulated tests with `.venv/bin/python -m pip install 'moto[s3]>=5,<6'` and `.venv/bin/python app/test_cloud_backup.py`. The separate app/automation_test.py script writes to real S3.

## Author

Siddardha Kattepogu · Texas Tech University
