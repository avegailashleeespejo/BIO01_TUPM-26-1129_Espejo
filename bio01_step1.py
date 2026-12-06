
import pandas as pd
import numpy as np

# Load datasets
measure = pd.read_csv("data/original/test_measure.csv")
subjects = pd.read_csv("data/original/subject-info.csv")

print("=" * 60)
print("BIO-01: HEART RATE RECOVERY")
print("STEP 1: DATASET INSPECTION")
print("=" * 60)

# 1. Dataset dimensions
print("\n1. DATASET DIMENSIONS")
print("Measurement records:", measure.shape)
print("Subject records:", subjects.shape)

# 2. Check columns
print("\n2. AVAILABLE COLUMNS")
print("Measurement:", list(measure.columns))
print("Subject info:", list(subjects.columns))

# 3. Check missing values
print("\n3. MISSING VALUES")
print(measure.isnull().sum())

# 4. Check duplicate records
print("\n4. DUPLICATE RECORDS")
print("Measurement duplicates:", measure.duplicated().sum())
print("Subject duplicates:", subjects.duplicated().sum())

# 5. Convert numerical variables
for col in ["HR", "Speed", "VO2", "VCO2", "RR", "VE"]:
    measure[col] = pd.to_numeric(measure[col], errors="coerce")

# 6. Heart rate summary
print("\n5. HEART RATE SUMMARY")
print(measure["HR"].describe())

# 7. Participant information
print("\n6. PARTICIPANT COUNTS")
print("Participants:", measure["ID"].nunique())
print("Test sessions:", measure["ID_test"].nunique())

# 8. Heart rate and speed by session
print("\n7. SESSION SUMMARY")
print(
    measure.groupby("ID_test")
    .agg(
        records=("HR", "count"),
        minimum_HR=("HR", "min"),
        maximum_HR=("HR", "max"),
        average_HR=("HR", "mean"),
        minimum_speed=("Speed", "min"),
        maximum_speed=("Speed", "max")
    )
)

# 9. Inspect first and last observations
print("\n8. FIRST 15 OBSERVATIONS")
print(measure.head(15).to_string(index=False))

print("\n9. LAST 30 OBSERVATIONS")
print(measure.tail(30).to_string(index=False))

# 10. Check changes in exercise speed
print("\n10. SPEED TRANSITIONS")
for session, group in measure.groupby("ID_test"):
    group = group.copy()

    print(f"\nSession: {session}")

    group["previous_speed"] = group["Speed"].shift(1)

    transitions = group[
        group["Speed"] != group["previous_speed"]
    ]

    print(transitions[["time", "Speed", "HR"]].tail(20).to_string(index=False))

print("\nSTEP 1 INSPECTION COMPLETE")
