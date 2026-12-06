
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BIO-01: STEP 4 - DATA CLEANING
# ==========================================

print("=" * 65)
print("BIO-01: HEART RATE RECOVERY")
print("STEP 4: DATA CLEANING AND PREPARATION")
print("=" * 65)

# File paths
input_measurements = Path(
    "outputs/tables/step3_recovery_measurements.csv"
)

input_summary = Path(
    "outputs/tables/step3_recovery_summary.csv"
)

output_dir = Path("outputs/cleaned")
output_dir.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. LOAD STEP 3 RESULTS
# ==========================================

measurements = pd.read_csv(input_measurements)
summary = pd.read_csv(input_summary)

print("\n1. ORIGINAL RECOVERY DATA")
print("Measurement records:", len(measurements))
print("Recovery sessions:", len(summary))

# ==========================================
# 2. REMOVE DUPLICATES
# ==========================================

measurements = measurements.drop_duplicates(
    subset=["ID", "ID_test", "time"]
)

summary = summary.drop_duplicates(
    subset=["ID", "ID_test"]
)

print("\n2. DUPLICATE REMOVAL")
print("Remaining measurements:", len(measurements))
print("Remaining sessions:", len(summary))

# ==========================================
# 3. HANDLE INVALID VALUES
# ==========================================

numeric_columns = [
    "time",
    "time_since_transition",
    "Speed",
    "HR",
    "HR_at_transition",
    "HR_change"
]

for col in numeric_columns:
    measurements[col] = pd.to_numeric(
        measurements[col],
        errors="coerce"
    )

measurements = measurements.dropna(
    subset=[
        "ID",
        "ID_test",
        "time",
        "time_since_transition",
        "Speed",
        "HR",
        "HR_at_transition"
    ]
)

# Keep physiologically plausible heart rates.
# These are broad data-quality screening bounds,
# not clinical diagnostic limits.

measurements = measurements[
    measurements["HR"].between(30, 250)
    &
    measurements["HR_at_transition"].between(30, 250)
]

# ==========================================
# 4. SELECT VERIFIED RECOVERY SESSIONS
# ==========================================

verified_sessions = summary[
    (summary["following_records"] == 10)
    &
    (summary["all_following_speeds_zero"] == True)
].copy()

print("\n3. VERIFIED SESSION SELECTION")
print("Verified sessions:", len(verified_sessions))

# Select only measurements belonging to verified sessions.
cleaned = measurements.merge(
    verified_sessions[["ID", "ID_test"]],
    on=["ID", "ID_test"],
    how="inner"
)

# Confirm that all selected records have zero speed.
cleaned = cleaned[cleaned["Speed"] == 0].copy()

# Recalculate heart rate change.
cleaned["HR_change"] = (
    cleaned["HR"] - cleaned["HR_at_transition"]
)

# Calculate recovery magnitude.
# Positive values indicate a decrease in HR.
cleaned["HR_recovery"] = (
    cleaned["HR_at_transition"] - cleaned["HR"]
)

# Sort records
cleaned = cleaned.sort_values(
    ["ID", "ID_test", "time_since_transition"]
).reset_index(drop=True)

# ==========================================
# 5. VALIDATE RECOVERY OBSERVATIONS
# ==========================================

session_counts = (
    cleaned.groupby(["ID", "ID_test"])
    .size()
    .reset_index(name="measurement_count")
)

valid_session_keys = session_counts[
    session_counts["measurement_count"] == 10
][["ID", "ID_test"]]

cleaned = cleaned.merge(
    valid_session_keys,
    on=["ID", "ID_test"],
    how="inner"
)

print("\n4. FINAL DATA VALIDATION")
print("Final sessions:", len(valid_session_keys))
print("Final measurement records:", len(cleaned))

# ==========================================
# 6. CREATE SESSION-LEVEL DATASET
# ==========================================

session_data = (
    cleaned.groupby(["ID", "ID_test"])
    .agg(
        HR_at_transition=("HR_at_transition", "first"),
        HR_first=("HR", "first"),
        HR_last=("HR", "last"),
        minimum_HR=("HR", "min"),
        maximum_HR=("HR", "max"),
        mean_HR=("HR", "mean"),
        first_elapsed_time=("time_since_transition", "first"),
        last_elapsed_time=("time_since_transition", "last"),
        recovery_after_10_observations=("HR_recovery", "last")
    )
    .reset_index()
)

session_data["total_HR_decrease"] = (
    session_data["HR_at_transition"] -
    session_data["HR_last"]
)

# ==========================================
# 7. QUALITY REPORT
# ==========================================

print("\n5. DATA QUALITY REPORT")

print("\nMissing values:")
print(cleaned.isnull().sum())

print("\nHeart rate statistics:")
print(cleaned["HR"].describe())

print("\nRecovery magnitude statistics:")
print(cleaned["HR_recovery"].describe())

print("\nSession-level recovery statistics:")
print(
    session_data[
        ["HR_at_transition", "HR_last",
         "total_HR_decrease"]
    ].describe()
)

# ==========================================
# 8. SAVE CLEANED DATASETS
# ==========================================

cleaned.to_csv(
    output_dir / "bio01_cleaned_recovery.csv",
    index=False
)

session_data.to_csv(
    output_dir / "bio01_session_summary.csv",
    index=False
)

print("\n6. SAVED FILES")

print("outputs/cleaned/bio01_cleaned_recovery.csv")
print("outputs/cleaned/bio01_session_summary.csv")

print("\nSTEP 4 COMPLETED SUCCESSFULLY")
