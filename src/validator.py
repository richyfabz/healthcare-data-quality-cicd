import csv
import sys

from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


# --------------------------------------------------
# 1. Define business rules
# --------------------------------------------------

REQUIRED_COLUMNS = {
    "appointment_id",
    "patient_id",
    "practitioner_id",
    "appointment_date",
    "status",
    "fee"
}

VALID_STATUSES = {
    "completed",
    "scheduled",
    "cancelled",
    "no_show"
}


# --------------------------------------------------
# 2. Define the reusable validation function
# --------------------------------------------------

def validate_appointments(file_path):

    # Store all detected quality violations.
    errors = []

    # Track appointment IDs already encountered.
    seen_ids = set()

    with open(file_path, newline="", encoding="utf-8") as file:

        # Convert each CSV record into a dictionary.
        reader = csv.DictReader(file)

        # Check whether all required columns exist.
        missing_columns = (
            REQUIRED_COLUMNS - set(reader.fieldnames or [])
        )

        if missing_columns:
            return [
                f"Missing columns: {sorted(missing_columns)}"
            ]

        # Start at row 2 because row 1 contains headers.
        for row_number, row in enumerate(reader, start=2):

            # ------------------------------------------
            # Rule 1: Completeness
            # ------------------------------------------

            for column in (
                "appointment_id",
                "patient_id",
                "practitioner_id"
            ):
                if not (row.get(column) or "").strip():
                    errors.append(
                        f"Row {row_number}: Missing {column}"
                    )

            # ------------------------------------------
            # Rule 2: Uniqueness
            # ------------------------------------------

            appointment_id = (
                row.get("appointment_id") or ""
            ).strip()

            if appointment_id:

                # Detect previously encountered IDs.
                if appointment_id in seen_ids:
                    errors.append(
                        f"Row {row_number}: Duplicate appointment_id"
                    )

                # Register the ID for subsequent checks.
                seen_ids.add(appointment_id)

            # ------------------------------------------
            # Rule 3: Status validity
            # ------------------------------------------

            status = (row.get("status") or "").strip()

            if status not in VALID_STATUSES:
                errors.append(
                    f"Row {row_number}: Invalid status"
                )

            # ------------------------------------------
            # Rule 4: Date validity
            # ------------------------------------------

            try:
                date.fromisoformat(
                    row.get("appointment_date") or ""
                )

            except ValueError:
                errors.append(
                    f"Row {row_number}: Invalid appointment_date"
                )

            # ------------------------------------------
            # Rule 5: Fee validity
            # ------------------------------------------

            try:
                fee = Decimal(row.get("fee") or "")

                # Reject negative and non-finite values.
                if not fee.is_finite() or fee < 0:
                    errors.append(
                        f"Row {row_number}: Invalid fee"
                    )

            except InvalidOperation:
                errors.append(
                    f"Row {row_number}: Non-numeric fee"
                )

    # Return all detected quality violations.
    return errors


# --------------------------------------------------
# 3. Command-line execution
# --------------------------------------------------

if __name__ == "__main__":

    # Locate the dataset relative to the project root.
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "appointments.csv"
    )

    # Execute the data quality checks.
    errors = validate_appointments(file_path)

    if errors:

        # Display every detected violation.
        for error in errors:
            print(error)

        print(f"FAILED: {len(errors)} quality violations")

        # Notify GitHub Actions that validation failed.
        sys.exit(1)

    # Notify GitHub Actions that validation succeeded.
    print("PASSED: All data quality checks successful")
    sys.exit(0)
