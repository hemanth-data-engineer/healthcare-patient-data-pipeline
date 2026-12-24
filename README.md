# Healthcare Patient Data Pipeline

An end-to-end Databricks data engineering project that incrementally loads fake patient admission files, cleans and masks sensitive fields, and builds department, diagnosis, monthly, and payment reports.

> This project uses synthetic data only. No real patient data is included.

## Architecture

```text
Fake patient admission CSV files
              |
              v
Unity Catalog Volume (landing_files)
              |
              v
Auto Loader
              |
              v
Bronze: raw patient admissions
              |
              v
Silver: clean admissions + privacy masking
              |
              v
Gold: department / diagnosis / monthly / payment reports
              |
              v
Lakeflow Pipeline + Job + validation
```

## Technologies

- Databricks Free Edition
- Unity Catalog
- Delta Lake
- Auto Loader
- Lakeflow Declarative Pipelines
- PySpark
- Databricks Jobs
- GitHub

## Data Quality Rules

The Silver layer:

- Deduplicates by `admission_id`
- Removes invalid age values outside 0–120
- Removes negative treatment cost
- Removes discharge dates before admission dates
- Removes missing diagnosis records
- Replaces missing city with `Unknown`
- Masks patient name as `***`
- Masks phone number and keeps only the last 4 digits
- Drops original `patient_name` and `phone` columns
- Calculates stay days, age group, admission year, and admission month

## Verified Results

### Day 1

| Check | Result |
|---|---:|
| Bronze rows | 10,100 |
| Bronze distinct admissions | 10,000 |
| Silver rows | 9,983 |
| Invalid Silver rows | 0 |
| Silver treatment cost | 1,029,702,192.0 |
| Gold department rows | 6 |
| Gold diagnosis rows | 6 |
| Gold monthly rows | 6 |
| Gold payment rows | 3 |

### After Day 2 incremental load

| Check | Result |
|---|---:|
| Bronze rows | 11,100 |
| Bronze distinct admissions | 11,000 |
| Silver rows | 10,983 |
| Invalid Silver rows | 0 |
| Silver treatment cost | 1,116,870,692.0 |
| Gold department rows | 6 |
| Gold diagnosis rows | 6 |
| Gold monthly rows | 7 |
| Gold payment rows | 3 |

The Day 2 Pipeline run loaded only the new 1,000-row file into Bronze, proving incremental processing.

## Automation

Job: `healthcare_patient_daily_job`

Tasks:

1. `run_healthcare_patient_lakeflow`
2. `validate_healthcare_patient`

Triggers:

- Daily schedule at 09:00 Asia/Calcutta
- File-arrival trigger on `/Volumes/workspace/healthcare_bronze/landing_files/`

Reliability:

- Pipeline task retries: 5-minute delay, at most 2 retries
- Failure email notification: On failure
- Validation checks Bronze, Silver, privacy columns, and Gold totals

## Repository Structure

```text
healthcare-patient-data-pipeline/
├── assets/
│   └── architecture.mmd
├── docs/
│   ├── architecture.md
│   ├── interview_explanation.md
│   └── job_configuration.md
├── sample_data/
│   └── patients_sample.csv
├── src/
│   ├── generate_patient_data.py
│   ├── lakeflow_pipeline.py
│   └── validation.py
├── .gitignore
└── README.md
```

## Key Learning

- Incremental file ingestion with Auto Loader
- Bronze, Silver, and Gold medallion architecture
- Data-quality expectations in Lakeflow
- Privacy masking for sensitive healthcare fields
- Reusable validation after Pipeline execution
- Scheduling, file-arrival triggers, retries, and failure notifications
