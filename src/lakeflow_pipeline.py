from pyspark import pipelines as dp
from pyspark.sql import Window
from pyspark.sql.functions import avg, col, concat, count, current_timestamp, datediff, lit, month, round as spark_round, row_number, substring, sum as spark_sum, trim, when, year
from pyspark.sql.types import DateType, DoubleType, IntegerType, LongType, StringType, StructField, StructType

patient_schema = StructType([
    StructField("admission_id", LongType(), True),
    StructField("patient_id", LongType(), True),
    StructField("patient_name", StringType(), True),
    StructField("phone", StringType(), True),
    StructField("age", IntegerType(), True),
    StructField("gender", StringType(), True),
    StructField("city", StringType(), True),
    StructField("department", StringType(), True),
    StructField("diagnosis", StringType(), True),
    StructField("admission_date", DateType(), True),
    StructField("discharge_date", DateType(), True),
    StructField("treatment_cost", DoubleType(), True),
    StructField("payment_type", StringType(), True),
    StructField("hospital_branch", StringType(), True),
])

@dp.table(name="workspace.healthcare_bronze.patient_admissions_bronze_lakeflow")
def patient_admissions_bronze_lakeflow():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("header", "true")
        .schema(patient_schema)
        .load("/Volumes/workspace/healthcare_bronze/landing_files/")
        .withColumn("source_file", col("_metadata.file_path"))
        .withColumn("ingested_at", current_timestamp())
    )

@dp.materialized_view(name="workspace.healthcare_silver.patient_admissions_silver_lakeflow")
@dp.expect_or_drop("valid_age", "age >= 0 AND age <= 120")
@dp.expect_or_drop("valid_cost", "treatment_cost >= 0")
@dp.expect_or_drop("valid_dates", "discharge_date >= admission_date")
@dp.expect_or_drop("valid_diagnosis", "diagnosis IS NOT NULL AND trim(diagnosis) <> ''")
def patient_admissions_silver_lakeflow():
    bronze = dp.read("workspace.healthcare_bronze.patient_admissions_bronze_lakeflow")
    window = Window.partitionBy("admission_id").orderBy(col("ingested_at").desc())
    return (
        bronze.withColumn("row_num", row_number().over(window))
        .filter(col("row_num") == 1)
        .filter(col("admission_id").isNotNull() & col("patient_id").isNotNull())
        .withColumn("city", when(col("city").isNull() | (trim(col("city")) == ""), lit("Unknown")).otherwise(trim(col("city"))))
        .withColumn("patient_name_masked", lit("***"))
        .withColumn("phone_masked", concat(lit("******"), substring(col("phone"), -4, 4)))
        .withColumn("stay_days", datediff(col("discharge_date"), col("admission_date")))
        .withColumn("age_group", when(col("age") < 18, "Child").when(col("age") < 60, "Adult").otherwise("Senior"))
        .withColumn("admission_year", year(col("admission_date")))
        .withColumn("admission_month", month(col("admission_date")))
        .drop("row_num", "patient_name", "phone", "source_file", "ingested_at")
    )

def patient_summary(group_columns):
    silver = dp.read("workspace.healthcare_silver.patient_admissions_silver_lakeflow")
    return (
        silver.groupBy(*group_columns)
        .agg(
            count("admission_id").alias("admission_count"),
            spark_round(spark_sum("treatment_cost"), 2).alias("total_treatment_cost"),
            spark_round(avg("treatment_cost"), 2).alias("average_treatment_cost"),
            spark_round(avg("stay_days"), 2).alias("average_stay_days"),
        )
        .orderBy(*group_columns)
    )

@dp.materialized_view(name="workspace.healthcare_gold.department_patient_summary_lakeflow")
def department_patient_summary_lakeflow():
    return patient_summary(["department"])

@dp.materialized_view(name="workspace.healthcare_gold.diagnosis_patient_summary_lakeflow")
def diagnosis_patient_summary_lakeflow():
    return patient_summary(["diagnosis"])

@dp.materialized_view(name="workspace.healthcare_gold.monthly_patient_summary_lakeflow")
def monthly_patient_summary_lakeflow():
    return patient_summary(["admission_year", "admission_month"])

@dp.materialized_view(name="workspace.healthcare_gold.payment_patient_summary_lakeflow")
def payment_patient_summary_lakeflow():
    return patient_summary(["payment_type"])
