"""Local version history for Deadline Rescue. No network or third-party dependencies.

python3 app/offline_history.py test
python3 app/offline_history.py watch
python3 app/offline_history.py list
python3 app/offline_history.py recover 1

Watch reads regular, non-hidden files directly in submissions/AutoBackup.
Stop with Ctrl+C. Copies stay on this computer and consume disk space.
This personal utility is independent of portal users and submission records.
"""
import argparse
import hashlib
import os
import sqlite3
import stat
import tempfile
import time
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIMIT = 32 * 1024 * 1024


def open_db(folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(folder / "history.sqlite3")
    db.execute("""CREATE TABLE IF NOT EXISTS versions(
        id INTEGER PRIMARY KEY, name TEXT NOT NULL,
        saved TEXT DEFAULT CURRENT_TIMESTAMP,
        digest TEXT NOT NULL, content BLOB NOT NULL)""")
    db.execute("CREATE INDEX IF NOT EXISTS by_name ON versions(name, id)")
    return db


def snapshot(db, path):
    if path.name.startswith((".", "~")) or not stat.S_ISREG(path.lstat().st_mode):
        return
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        before = os.fstat(f.fileno())
        if not stat.S_ISREG(before.st_mode):
            return
        data = f.read(LIMIT + 1)
        after = os.fstat(f.fileno())
    if len(data) > LIMIT:
        raise ValueError("32 MiB limit exceeded")
    if before.st_mtime_ns != after.st_mtime_ns or len(data) != after.st_size:
        return
    digest = hashlib.sha256(data).hexdigest()
    with db:
        db.execute("BEGIN IMMEDIATE")
        last = db.execute("SELECT digest FROM versions WHERE name=? ORDER BY id DESC LIMIT 1",
                          (path.name,)).fetchone()
        if last == (digest,):
            return
        return db.execute("INSERT INTO versions(name,digest,content) VALUES(?,?,?)",
                          (path.name, digest, data)).lastrowid


def recover(db, number, folder):
    row = db.execute("SELECT name,digest,content FROM versions WHERE id=?", (number,)).fetchone()
    if not row:
        raise ValueError("Unknown version")
    name, digest, data = row
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Integrity check failed")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix=f"version-{number}-", dir=folder)) / Path(name).name
    with out.open("xb") as f:
        f.write(data)
    return out


def test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        file = root / "sample.txt"
        with closing(open_db(root)) as db:
            file.write_bytes(b"draft")
            first = snapshot(db, file)
            assert first and snapshot(db, file) is None
            file.write_bytes(b"final")
            second = snapshot(db, file)
            assert second != first
            assert recover(db, first, root).read_bytes() == b"draft"
            assert file.read_bytes() == b"final"
            link = root / "link"
            link.symlink_to(file)
            assert snapshot(db, link) is None
        with closing(open_db(root)) as db:
            assert recover(db, second, root).read_bytes() == b"final"
            with db:
                db.execute("UPDATE versions SET content=? WHERE id=?", (b"changed", first))
            try:
                recover(db, first, root)
            except ValueError:
                pass
            else:
                raise AssertionError("Damaged copy accepted")
    print("Offline checks passed")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("watch", "list", "test"):
        commands.add_parser(name)
    commands.add_parser("recover").add_argument("version", type=int)
    args = parser.parse_args()
    if args.command == "test":
        return test()
    with closing(open_db(Path.home() / ".deadline-rescue")) as db:
        if args.command == "list":
            print("ID | UTC | Bytes | File")
            for number, stamp, size, name in db.execute(
                "SELECT id,saved,length(content),name FROM versions ORDER BY id DESC"
            ):
                print(f"{number} | {stamp} | {size} | {name!r}")
        elif args.command == "recover":
            print(recover(db, args.version, ROOT / "recovered"))
        else:
            folder = ROOT / "submissions" / "AutoBackup"
            folder.mkdir(parents=True, exist_ok=True)
            print("Local backup active. Stop any old S3 watcher separately.", flush=True)
            while True:
                if folder.resolve() != folder:
                    raise ValueError("Watch folder must not be a symbolic link")
                for path in folder.iterdir():
                    try:
                        number = snapshot(db, path)
                        if number:
                            print(f"Saved version {number} of {path.name!r}", flush=True)
                    except (OSError, ValueError, sqlite3.Error) as exc:
                        print(f"Skipped {path.name!r}: {exc}", flush=True)
                time.sleep(30)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Backup stopped")
