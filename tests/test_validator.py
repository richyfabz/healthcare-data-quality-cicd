import csv
import pytest

from src.validator import validate_appointments


# ==================================================
# SECTION 1: REUSABLE TEST DATA
# ==================================================

# Define the expected healthcare dataset schema.
COLUMNS = [
    "appointment_id",
    "patient_id",
    "practitioner_id",
    "appointment_date",
    "status",
    "fee"
]


@pytest.fixture
def valid_record():

    # Return a fresh, valid synthetic appointment
    # for each test that requests this fixture.
    return {
        "appointment_id": "A001",
        "patient_id": "P001",
        "practitioner_id": "PR001",
        "appointment_date": "2026-01-15",
        "status": "completed",
        "fee": "15000"
    }


# ==================================================
# SECTION 2: REUSABLE CSV GENERATOR
# ==================================================

def create_test_csv(tmp_path, records, columns=None):

    # Use the default schema unless a test supplies
    # a different schema.
    if columns is None:
        columns = COLUMNS

    # Create an isolated temporary CSV file.
    file_path = tmp_path / "appointments.csv"

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        # Convert dictionaries into CSV records.
        writer = csv.DictWriter(
            file,
            fieldnames=columns,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(records)

    # Return the file location to the test.
    return file_path


# ==================================================
# SECTION 3: POSITIVE TEST
# ==================================================

def test_valid_appointment(tmp_path, valid_record):

    # Generate a CSV containing a valid appointment.
    file_path = create_test_csv(
        tmp_path,
        [valid_record]
    )

    # Execute the validation engine.
    errors = validate_appointments(file_path)

    # A valid dataset should return no errors.
    assert errors == []


# ==================================================
# SECTION 4: SCHEMA VALIDATION
# ==================================================

def test_missing_required_column(tmp_path, valid_record):

    # Deliberately remove the fee column.
    incomplete_columns = [
        column for column in COLUMNS
        if column != "fee"
    ]

    file_path = create_test_csv(
        tmp_path,
        [valid_record],
        incomplete_columns
    )

    errors = validate_appointments(file_path)

    # Confirm that the missing column was detected.
    assert any(
        "Missing columns" in error and "fee" in error
        for error in errors
    )


# ==================================================
# SECTION 5: COMPLETENESS VALIDATION
# ==================================================

def test_missing_patient_id(tmp_path, valid_record):

    # Introduce a missing patient identifier.
    valid_record["patient_id"] = ""

    file_path = create_test_csv(
        tmp_path,
        [valid_record]
    )

    errors = validate_appointments(file_path)

    # Confirm that completeness validation works.
    assert any(
        "Missing patient_id" in error
        for error in errors
    )


# ==================================================
# SECTION 6: UNIQUENESS VALIDATION
# ==================================================

def test_duplicate_appointment(tmp_path, valid_record):

    # Create a second record with the same business key.
    duplicate_record = valid_record.copy()

    # Change the status while retaining appointment_id.
    duplicate_record["status"] = "scheduled"

    file_path = create_test_csv(
        tmp_path,
        [valid_record, duplicate_record]
    )

    errors = validate_appointments(file_path)

    # Confirm duplicates are detected by appointment ID,
    # even when other attributes are different.
    assert any(
        "Duplicate appointment_id" in error
        for error in errors
    )


# ==================================================
# SECTION 7: PARAMETERIZED VALIDATION
# ==================================================

@pytest.mark.parametrize(
    "column, invalid_value, expected_error",
    [
        ("status", "unknown", "Invalid status"),
        (
            "appointment_date",
            "2026-02-30",
            "Invalid appointment_date"
        ),
        ("fee", "-500", "Invalid fee"),
        ("fee", "abc", "Non-numeric fee"),
        ("fee", "NaN", "Invalid fee"),
        ("fee", "Infinity", "Invalid fee")
    ]
)
def test_invalid_values(
    tmp_path,
    valid_record,
    column,
    invalid_value,
    expected_error
):

    # Introduce one invalid value per test execution.
    valid_record[column] = invalid_value

    file_path = create_test_csv(
        tmp_path,
        [valid_record]
    )

    errors = validate_appointments(file_path)

    # Verify that the expected violation was detected.
    assert any(
        expected_error in error
        for error in errors
    )


# ==================================================
# SECTION 8: MULTIPLE QUALITY VIOLATIONS
# ==================================================

def test_multiple_violations(tmp_path, valid_record):

    # Introduce three independent quality violations.
    valid_record["patient_id"] = ""
    valid_record["status"] = "unknown"
    valid_record["fee"] = "-100"

    file_path = create_test_csv(
        tmp_path,
        [valid_record]
    )

    errors = validate_appointments(file_path)

    # Confirm that the validator reports all violations
    # rather than stopping after the first error.
    assert len(errors) == 3

    assert any(
        "Missing patient_id" in error
        for error in errors
    )

    assert any(
        "Invalid status" in error
        for error in errors
    )

    assert any(
        "Invalid fee" in error
        for error in errors
    )
