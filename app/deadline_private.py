from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from main import load_private_receipts

CHICAGO = ZoneInfo("America/Chicago")


def check_private_deadlines():
    receipts = load_private_receipts()

    if not receipts:
        print("No private receipts found")
        return

    value = input("Enter deadline (YYYY-MM-DD HH:MM): ").strip()

    if not value:
        value = "2026-12-31 23:59"

    try:
        deadline = datetime.strptime(
            value, "%Y-%m-%d %H:%M"
        ).replace(tzinfo=CHICAGO)
    except ValueError:
        print("Invalid deadline format")
        return

    on_time = 0
    late = 0
    invalid = 0

    for receipt in receipts:
        try:
            submitted = datetime.fromisoformat(
                receipt["submitted_at"]
            )

            if submitted.utcoffset() is None:
                raise ValueError

        except (KeyError, ValueError, TypeError):
            invalid += 1
            print("Invalid submission timestamp")
            continue

        if submitted.astimezone(timezone.utc) <= deadline.astimezone(timezone.utc):
            status = "ON TIME"
            on_time += 1
        else:
            status = "LATE"
            late += 1

        print("\nStudent ID:", receipt.get("student_id"))
        print("File Name:", receipt.get("file_name"))
        print("Submitted At:", submitted.astimezone(CHICAGO))
        print("Deadline:", deadline)
        print("Deadline Status:", status)

    print("\nSUBMISSION SUMMARY")
    print("Total Submissions:", len(receipts))
    print("On Time:", on_time)
    print("Late:", late)
    print("Invalid:", invalid)


if __name__ == "__main__":
    check_private_deadlines()