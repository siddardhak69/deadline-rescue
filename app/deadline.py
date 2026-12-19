from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from main import load_receipts

LOCAL_TIMEZONE = ZoneInfo("America/Chicago")


def validate_deadline(submitted_at, deadline):
    submission_time = datetime.fromisoformat(submitted_at)

    if submission_time.tzinfo is None:
        raise ValueError("Submission timezone is missing")

    if submission_time <= deadline:
        return "ON TIME"

    return "LATE"


def check_deadlines():
    receipts = load_receipts()

    if not receipts:
        print("No receipts found")
        return

    print("\n===== DEADLINE VALIDATION =====")

    user_input = input(
        "Enter deadline (YYYY-MM-DD HH:MM) or press Enter for demo: "
    ).strip()

    if user_input:
        deadline = datetime.strptime(
            user_input, "%Y-%m-%d %H:%M"
        ).replace(tzinfo=LOCAL_TIMEZONE)
    else:
        deadline = datetime(
            2026, 12, 31, 23, 59,
            tzinfo=LOCAL_TIMEZONE
        )

    print("\nDeadline:", deadline.isoformat())
    print("Timezone: America/Chicago")

    on_time = 0
    late = 0

    for receipt in receipts:
        status = validate_deadline(
            receipt["submitted_at"],
            deadline.astimezone(timezone.utc)
        )

        print("\n" + "=" * 50)
        print("Receipt ID:", receipt["receipt_id"])
        print("Student ID:", receipt["student_id"])
        print("File Name:", receipt["file_name"])
        print("Submitted At:", receipt["submitted_at"])
        print("Deadline Status:", status)

        if status == "ON TIME":
            on_time += 1
        else:
            late += 1

    print("\n===== SUMMARY =====")
    print("Total Submissions:", len(receipts))
    print("On Time:", on_time)
    print("Late:", late)


if __name__ == "__main__":
    try:
        check_deadlines()
    except (ValueError, KeyError, OSError) as error:
        print("Error:", error)