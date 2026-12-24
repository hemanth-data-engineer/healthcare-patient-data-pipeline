# Healthcare Patient Data Pipeline Architecture

## Business Problem

A hospital receives patient admission files every day. The data team must load new files automatically, remove bad records, protect patient privacy, and prepare reports for departments and management.

This project uses fake patient data only.

## Architecture Flow

```text
Patient admission CSV files
          |
          v
Unity Catalog Volume
/Volumes/workspace/healthcare_bronze/landing_files/
          |
          v
Auto Loader
          |
          v
Bronze
workspace.healthcare_bronze.patient_admissions_bronze_lakeflow
          |
          v
Silver
workspace.healthcare_silver.patient_admissions_silver_lakeflow
          |
          v
Gold reports
department / diagnosis / monthly / payment
```

## Bronze Layer

Bronze stores raw patient admission data exactly as received.

It also adds:

- `source_file`
- `ingested_at`

Auto Loader checkpointing ensures old files are not loaded again.

## Silver Layer

Silver creates clean and privacy-safe patient admissions.

Rules:

- One latest record per `admission_id`
- Age must be between 0 and 120
- Treatment cost cannot be negative
- Discharge date cannot be before admission date
- Diagnosis is required
- Missing city becomes `Unknown`
- Patient name is masked as `***`
- Phone is masked except last 4 digits
- Original name and phone columns are dropped
- Stay days and age group are calculated

## Gold Layer

Gold contains business-ready reports:

- Department patient summary
- Diagnosis patient summary
- Monthly patient summary
- Payment patient summary

Each report contains admission count, total cost, average cost, and average stay days.

## Lakeflow Pipeline

Pipeline: `healthcare_patient_lakeflow_pipeline`

- Mode: Triggered
- Compute: Serverless
- Default catalog: `workspace`
- Default schema: `healthcare_bronze`
- Data-quality rules use `expect_or_drop`

## Incremental Processing

Day 1 loaded 10,100 Bronze rows.

Day 2 added one 1,000-row file. The next Pipeline run loaded only that new file, increasing Bronze to 11,100 rows and Silver to 10,983 rows.

## Validation

Validation checks:

- Bronze and Silver are not empty
- Silver has one row per admission
- Invalid Silver rows equal 0
- Original name and phone columns are absent
- Every Gold report matches Silver admission count and treatment cost
