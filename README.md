# Healthcare Data Quality CI/CD Pipeline

[![Healthcare Data Quality CI](https://github.com/richyfabz/healthcare-data-quality-cicd/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/richyfabz/healthcare-data-quality-cicd/actions/workflows/ci.yml)

## Project Overview

An automated healthcare data quality validation and continuous deployment pipeline built using Python, pytest, GitHub Actions and GitHub Pages.

The project demonstrates how data engineers can integrate automated testing, data quality enforcement, version control and continuous deployment into a reproducible engineering workflow.

## Live Dashboard

[View Healthcare Data Quality Dashboard](https://richyfabz.github.io/healthcare-data-quality-cicd/)

## Architecture

```mermaid
flowchart TD
    A[Synthetic Healthcare CSV] --> B[Python Validation Engine]
    C[Feature Branch] --> D[Pull Request]
    D --> E[GitHub Actions CI]
    B --> E
    E --> F[Python 3.10]
    E --> G[Python 3.11]
    E --> H[Python 3.12]
    F --> I[Data Quality Gate]
    G --> I
    H --> I
    I -->|Passed| J[Dashboard Build]
    I -->|Failed| K[Block Pipeline]
    J --> L[HTML Artifact]
    L --> M{Main Branch?}
    M -->|Yes| N[GitHub Pages Deployment]
    M -->|No| O[Build Verification Only]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data quality validation |
| CSV | Synthetic healthcare dataset |
| pytest | Automated unit testing |
| GitHub Actions | CI/CD orchestration |
| YAML | Workflow configuration |
| HTML and CSS | Data quality dashboard |
| GitHub Pages | Continuous deployment |
| Git | Version control |

## Data Quality Rules

- Required column validation
- Record completeness
- Appointment ID uniqueness
- Appointment status validity
- Appointment date validity
- Appointment fee validity
- Rejection of non-finite monetary values

## Continuous Integration

The CI workflow automatically performs:

- Multi-version Python testing across Python 3.10, 3.11 and 3.12.
- Dependency installation and pip caching.
- Execution of 11 automated unit tests per Python version.
- Synthetic healthcare dataset validation.
- JUnit XML test report generation.
- Test artifact preservation.
- Dashboard generation and build verification.

## Continuous Deployment

Following successful testing and dashboard generation, eligible executions on the main branch automatically deploy the dashboard to GitHub Pages.

Failed upstream jobs prevent downstream deployment.

## Repository Governance

- Feature branch development
- Pull request-based integration
- Required CI status checks
- Main branch protection
- Force-push prevention
- Branch deletion protection
- Restricted workflow permissions

## Repository Structure

```text
healthcare-data-quality-cicd/
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   └── appointments.csv
├── src/
│   ├── validator.py
│   └── generate_dashboard.py
├── tests/
│   └── test_validator.py
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## Local Execution

Clone the repository:

```bash
# Download the project repository.
git clone https://github.com/richyfabz/healthcare-data-quality-cicd.git

# Navigate into the project directory.
cd healthcare-data-quality-cicd

# Install project dependencies.
python -m pip install -r requirements.txt

# Execute automated unit tests.
python -m pytest tests/ -v

# Validate the healthcare dataset.
python -m src.validator

# Generate the healthcare dashboard.
python -m src.generate_dashboard
```

## Initial Deployment Results

| Metric | Result |
|---|---:|
| Total appointments | 15 |
| Valid records | 15 |
| Invalid records | 0 |
| Quality violations | 0 |
| Data quality score | 100% |
| Supported Python versions | 3 |
| Automated unit test cases | 11 |
| Successful CI/CD jobs | 5 |
| Deployment workflow duration | 38 seconds |

## Engineering Concepts Demonstrated

- Continuous integration and continuous deployment
- Data quality gates
- Matrix testing
- Dependency caching
- Artifact management
- Job dependencies
- Conditional workflow execution
- Least-privilege permissions
- Automated deployment
- CI/CD troubleshooting
- Repository governance

## Data Privacy

This project uses synthetic healthcare appointment records for educational and engineering demonstration purposes. It does not contain real patient information.

## Future Improvements

- Automated data quality regression testing
- Dashboard build checks as required merge checks
- Deployment smoke testing
- Data quality historical monitoring
- GitHub Actions dependency maintenance

## License

MIT License.

## Author

Richard Fabunmi — Data Engineering and Automation Engineering.
