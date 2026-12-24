# Generate Day 1
import csv
from datetime import date, timedelta

path = "/Volumes/workspace/healthcare_bronze/landing_files/patients_day1.csv"
cities = ["Hyderabad", "Bangalore", "Chennai", "Mumbai", "Delhi", "Pune"]
branches = ["HYD001", "BLR001", "CHN001", "MUM001", "DEL001", "PUN001"]
departments = ["Cardiology", "Orthopedics", "Neurology", "Pediatrics", "General Medicine", "Oncology"]
diagnoses = ["Heart Disease", "Fracture", "Stroke", "Fever", "Diabetes", "Cancer Treatment"]
payments = ["Insurance", "Cash", "Card"]
rows = []

for i in range(1, 10001):
    admission = date(2026, 1, 1) + timedelta(days=i % 180)
    discharge = admission + timedelta(days=1 + i % 10)
    if i % 3333 == 0:
        discharge = admission - timedelta(days=1)
    row = [
        500000 + i,
        200000 + i,
        "" if i % 1000 == 0 else f"Patient {i}",
        f"+91-90000{i:05d}",
        -5 if i % 2000 == 0 else 1 + (i * 7) % 90,
        "Female" if i % 2 == 0 else "Male",
        "" if i % 1250 == 0 else cities[i % 6],
        departments[i % 6],
        "" if i % 1666 == 0 else diagnoses[i % 6],
        admission.isoformat(),
        discharge.isoformat(),
        -1000 if i % 2500 == 0 else 5000 + (i * 137) % 200000,
        payments[i % 3],
        branches[i % 6],
    ]
    rows.append(row)

rows.extend(rows[:100])
header = ["admission_id", "patient_id", "patient_name", "phone", "age", "gender", "city", "department", "diagnosis", "admission_date", "discharge_date", "treatment_cost", "payment_type", "hospital_branch"]

with open(path, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(header)
    writer.writerows(rows)

print(f"Patient file created: {path}")
print(f"Total rows written: {len(rows)}")
print("Admission IDs: 500001 to 510000")

# Generate Day 2
import csv
from datetime import date, timedelta

path = "/Volumes/workspace/healthcare_bronze/landing_files/patients_day2.csv"
cities = ["Hyderabad", "Bangalore", "Chennai", "Mumbai", "Delhi", "Pune"]
branches = ["HYD001", "BLR001", "CHN001", "MUM001", "DEL001", "PUN001"]
departments = ["Cardiology", "Orthopedics", "Neurology", "Pediatrics", "General Medicine", "Oncology"]
diagnoses = ["Heart Disease", "Fracture", "Stroke", "Fever", "Diabetes", "Cancer Treatment"]
payments = ["Insurance", "Cash", "Card"]
rows = []

for i in range(10001, 11001):
    admission = date(2026, 7, 1) + timedelta(days=i % 30)
    discharge = admission + timedelta(days=1 + i % 10)
    rows.append([
        500000 + i,
        200000 + i,
        f"Patient {i}",
        f"+91-90000{i:05d}",
        1 + (i * 7) % 90,
        "Female" if i % 2 == 0 else "Male",
        cities[i % 6],
        departments[i % 6],
        diagnoses[i % 6],
        admission.isoformat(),
        discharge.isoformat(),
        5000 + (i * 137) % 200000,
        payments[i % 3],
        branches[i % 6],
    ])

header = ["admission_id", "patient_id", "patient_name", "phone", "age", "gender", "city", "department", "diagnosis", "admission_date", "discharge_date", "treatment_cost", "payment_type", "hospital_branch"]

with open(path, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(header)
    writer.writerows(rows)

print(f"Patient file created: {path}")
print(f"Total rows written: {len(rows)}")
print("Admission IDs: 510001 to 511000")
