# Healthcare Patient Job Configuration

## Job

Name: `healthcare_patient_daily_job`

The Job runs the Lakeflow Pipeline first and validation second.

## Tasks

### Task 1: Pipeline

- Task name: `run_healthcare_patient_lakeflow`
- Type: Pipeline
- Pipeline: `healthcare_patient_lakeflow_pipeline`
- Full refresh: Off
- Retries: 5-minute delay, at most 2 retries
- Total attempts: 3
- Retry on timeout: Off

### Task 2: Validation

- Task name: `validate_healthcare_patient`
- Type: Notebook
- Notebook: `healthcare_patient_validation`
- Source: Workspace
- Compute: Serverless
- Depends on: `run_healthcare_patient_lakeflow`
- Run if dependencies: All succeeded

## Triggers

### Daily Schedule

- Time: 09:00
- Time zone: Asia/Calcutta
- Purpose: backup daily processing

### File Arrival

- Path: `/Volumes/workspace/healthcare_bronze/landing_files/`
- Purpose: process a new patient file quickly when it arrives

Using both triggers gives fast processing and a daily safety check. Auto Loader checkpointing prevents the same file from loading again.

## Notifications

- Job notifications: On failure
- Start notification: Off
- Success notification: Off
- Skipped runs: muted
- Canceled runs: muted

## Manual Test Result

The complete Job was run manually and succeeded in 1 minute 3 seconds.

Both tasks succeeded:

1. `run_healthcare_patient_lakeflow`
2. `validate_healthcare_patient`

## Validation Result After Day 2

- Bronze rows: 11,100
- Silver rows: 10,983
- Invalid Silver rows: 0
- Silver treatment cost: 1,116,870,692.0
- Gold department/diagnosis/monthly/payment rows: 6/6/7/3
