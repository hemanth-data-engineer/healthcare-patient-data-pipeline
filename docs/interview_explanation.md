# Interview Explanation

## Simple Explanation

I built a healthcare patient data pipeline in Databricks using fake patient data.

Patient admission CSV files arrive in a Unity Catalog Volume. Auto Loader loads only new files incrementally into the Bronze layer.

In Silver, I removed duplicate admissions and invalid records. I checked age, treatment cost, discharge date, and diagnosis. For privacy, I masked patient name and phone number and removed the original columns.

In Gold, I created department, diagnosis, monthly, and payment reports.

I used a Lakeflow Declarative Pipeline for Bronze, Silver, and Gold processing. Data-quality rules use `expect_or_drop`.

A Databricks Job runs the Pipeline first and a validation Notebook second. The Job has a daily 09:00 Asia/Calcutta schedule, a file-arrival trigger, retries, and failure notification.

After Day 2 incremental processing, Bronze had 11,100 rows and Silver had 10,983 clean admissions. Invalid Silver rows were 0, and every Gold report matched Silver admission count and treatment cost.

## Key Words

- Auto Loader: loads new files automatically
- Bronze: raw data
- Silver: clean and privacy-safe data
- Gold: business reports
- Masking: hiding sensitive values
- Validation: checking data quality
- Incremental: processing only new data
