
import csv
import re

from datetime import datetime, timezone
from pathlib import Path

# Import the existing validation function and business rules.
# This avoids duplicating validation logic.
from src.validator import validate_appointments, REQUIRED_COLUMNS


# --------------------------------------------------
# 1. Configure project paths
# --------------------------------------------------

# Locate the project root independently of the working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Locate the synthetic healthcare dataset.
DATA_FILE = PROJECT_ROOT / "data" / "appointments.csv"

# Define where the generated website will be stored.
OUTPUT_DIR = PROJECT_ROOT / "site"

OUTPUT_FILE = OUTPUT_DIR / "index.html"


# --------------------------------------------------
# 2. Calculate data quality metrics
# --------------------------------------------------

def calculate_metrics(file_path):

    # Execute the existing reusable validator.
    errors = validate_appointments(file_path)

    # Read the CSV to determine the total record count.
    with open(file_path, newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        # Identify dataset-level schema violations.
        missing_columns = (
            REQUIRED_COLUMNS - set(reader.fieldnames or [])
        )

        # Count data records without counting the header.
        total_records = sum(1 for row in reader)

    # Store unique row numbers containing quality violations.
    invalid_rows = set()

    for error in errors:

        # Extract the row number from messages such as:
        # "Row 2: Missing patient_id"
        match = re.match(r"^Row (\d+):", error)

        if match:

            # A set prevents multiple violations on the
            # same record from inflating the invalid count.
            invalid_rows.add(int(match.group(1)))

    # Handle dataset-level failures separately.
    if missing_columns:

        # Records cannot be reliably validated without
        # the required schema.
        invalid_records = total_records

    else:

        # Count unique records affected by violations.
        invalid_records = len(invalid_rows)

    # Calculate the number of valid records.
    valid_records = total_records - invalid_records

    # Avoid division by zero for an empty dataset.
    quality_score = (
        round(valid_records / total_records * 100, 2)
        if total_records > 0
        else 0.0
    )

    # An empty dataset is treated as a failed validation.
    validation_passed = (
        not errors
        and not missing_columns
        and total_records > 0
    )

    # Return metrics in a reusable dictionary.
    return {
        "total_records": total_records,
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "total_violations": len(errors),
        "quality_score": quality_score,
        "status": "PASSED" if validation_passed else "FAILED"
    }


# --------------------------------------------------
# 3. Generate the HTML dashboard
# --------------------------------------------------

def generate_dashboard(metrics):

    # Assign a visual indicator based on validation status.
    status_color = (
        "#15803d"
        if metrics["status"] == "PASSED"
        else "#dc2626"
    )

    # Record when the dashboard was generated.
    generated_at = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )

    # Build the static HTML document dynamically.
    # Double braces escape CSS braces inside the f-string.
    html = f"""
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <title>Healthcare Data Quality Dashboard</title>

    <style>
        * {{
            box-sizing: border-box;
        }}

        body {{
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
            margin: 0;
            padding: 40px 20px;
        }}

        .container {{
            max-width: 1000px;
            margin: auto;
        }}

        header {{
            background: #0f172a;
            color: white;
            padding: 30px;
            border-radius: 12px;
        }}

        .grid {{
            display: grid;
            grid-template-columns:
                repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-top: 25px;
        }}

        .card {{
            background: white;
            padding: 24px;
            border-radius: 12px;
            border: 1px solid #e2e8f0;
        }}

        .card h3 {{
            font-size: 15px;
            color: #64748b;
        }}

        .value {{
            font-size: 32px;
            font-weight: bold;
        }}

        .status {{
            color: {status_color};
            font-weight: bold;
        }}

        .progress {{
            background: #e2e8f0;
            height: 14px;
            border-radius: 8px;
            overflow: hidden;
        }}

        .progress-fill {{
            width: {metrics["quality_score"]}%;
            height: 100%;
            background: {status_color};
        }}

        footer {{
            margin-top: 30px;
            color: #64748b;
            font-size: 14px;
        }}
    </style>
</head>

<body>

<div class="container">

    <header>
        <h1>Healthcare Data Quality Dashboard</h1>
        <p>Automated validation and continuous deployment</p>
        <p>Synthetic healthcare appointment dataset</p>
    </header>

    <section class="grid">

        <div class="card">
            <h3>Total Appointments</h3>
            <div class="value">
                {metrics["total_records"]}
            </div>
        </div>

        <div class="card">
            <h3>Valid Records</h3>
            <div class="value">
                {metrics["valid_records"]}
            </div>
        </div>

        <div class="card">
            <h3>Invalid Records</h3>
            <div class="value">
                {metrics["invalid_records"]}
            </div>
        </div>

        <div class="card">
            <h3>Quality Violations</h3>
            <div class="value">
                {metrics["total_violations"]}
            </div>
        </div>

        <div class="card">
            <h3>Data Quality Score</h3>
            <div class="value">
                {metrics["quality_score"]}%
            </div>

            <div class="progress">
                <div class="progress-fill"></div>
            </div>
        </div>

        <div class="card">
            <h3>Validation Status</h3>
            <div class="value status">
                {metrics["status"]}
            </div>
        </div>

    </section>

    <section class="card" style="margin-top: 25px;">

        <h2>Validation Rules</h2>

        <ul>
            <li>Required column validation</li>
            <li>Record completeness</li>
            <li>Appointment ID uniqueness</li>
            <li>Appointment status validity</li>
            <li>Appointment date validity</li>
            <li>Appointment fee validity</li>
        </ul>

    </section>

    <footer>
        <p>Generated at: {generated_at}</p>
        <p>Powered by Python and GitHub Actions.</p>
        <p>Demonstration project using synthetic data only.</p>
    </footer>

</div>

</body>
</html>
"""

    # Create the output directory if it does not exist.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Write the generated HTML to the deployment directory.
    OUTPUT_FILE.write_text(html, encoding="utf-8")

    print(f"Dashboard generated: {OUTPUT_FILE}")


# --------------------------------------------------
# 4. Execute the dashboard generation pipeline
# --------------------------------------------------

if __name__ == "__main__":

    # Calculate metrics from the current dataset.
    metrics = calculate_metrics(DATA_FILE)

    # Display metrics in the GitHub Actions execution logs.
    for metric, value in metrics.items():
        print(f"{metric}: {value}")

    # Generate the HTML dashboard.
    generate_dashboard(metrics)

    # Prevent deployment when validation fails.
    if metrics["status"] != "PASSED":
        raise SystemExit(1)
