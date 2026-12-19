import unittest
from io import StringIO
from unittest.mock import patch

from deadline_private import check_private_deadlines


class TestDeadlineValidation(unittest.TestCase):

    def run_check(self, timestamp, deadline="2026-12-31 23:59"):
        receipts = [{
            "student_id": "TEST001",
            "file_name": "sample.pdf",
            "submitted_at": timestamp
        }]

        with patch("deadline_private.load_private_receipts",
                   return_value=receipts), \
             patch("builtins.input", return_value=deadline), \
             patch("sys.stdout", new_callable=StringIO) as output:
            check_private_deadlines()
            return output.getvalue()

    def test_before_deadline(self):
        result = self.run_check("2027-01-01T05:58:59+00:00")
        self.assertIn("Deadline Status: ON TIME", result)

    def test_exact_deadline(self):
        result = self.run_check("2027-01-01T05:59:00+00:00")
        self.assertIn("Deadline Status: ON TIME", result)

    def test_after_deadline(self):
        result = self.run_check("2027-01-01T05:59:01+00:00")
        self.assertIn("Deadline Status: LATE", result)

    def test_invalid_timestamp(self):
        result = self.run_check("invalid-time")
        self.assertIn("Invalid submission timestamp", result)

    def test_invalid_deadline(self):
        result = self.run_check(
            "2026-12-18T12:00:00+00:00",
            "invalid-date"
        )
        self.assertIn("Invalid deadline format", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)