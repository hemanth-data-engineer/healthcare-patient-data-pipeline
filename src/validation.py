from pyspark.sql.functions import col, sum as spark_sum

bronze = spark.table("workspace.healthcare_bronze.patient_admissions_bronze_lakeflow")
silver = spark.table("workspace.healthcare_silver.patient_admissions_silver_lakeflow")
gold_names = ["department_patient_summary_lakeflow", "diagnosis_patient_summary_lakeflow", "monthly_patient_summary_lakeflow", "payment_patient_summary_lakeflow"]

bronze_rows = bronze.count()
bronze_distinct = bronze.select("admission_id").distinct().count()
silver_rows = silver.count()
silver_distinct = silver.select("admission_id").distinct().count()
invalid = silver.filter((col("age") < 0) | (col("age") > 120) | (col("treatment_cost") < 0) | (col("discharge_date") < col("admission_date"))).count()
silver_cost = silver.agg(spark_sum("treatment_cost")).first()[0]

print(f"Bronze rows: {bronze_rows}")
print(f"Bronze distinct admissions: {bronze_distinct}")
print(f"Silver rows: {silver_rows}")
print(f"Distinct Silver admissions: {silver_distinct}")
print(f"Invalid Silver rows: {invalid}")
print(f"Original name/phone columns present: {'patient_name' in silver.columns or 'phone' in silver.columns}")
print(f"Silver total treatment cost: {silver_cost}")

for name in gold_names:
    gold = spark.table(f"workspace.healthcare_gold.{name}")
    totals = gold.agg(spark_sum("admission_count"), spark_sum("total_treatment_cost")).first()
    print(f"{name}: rows={gold.count()}, admissions={totals[0]}, cost={totals[1]}")
    assert totals[0] == silver_rows
    assert abs(totals[1] - silver_cost) < 0.01

assert bronze_rows > 0 and silver_rows > 0
assert silver_rows == silver_distinct
assert invalid == 0
assert "patient_name" not in silver.columns and "phone" not in silver.columns
print("Healthcare validation passed successfully")
