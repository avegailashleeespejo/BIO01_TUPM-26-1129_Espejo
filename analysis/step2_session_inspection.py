
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BIO-01: STEP 2 - SESSION INSPECTION
# ==========================================

print("=" * 60)
print("BIO-01: HEART RATE RECOVERY")
print("STEP 2: SESSION INSPECTION")
print("=" * 60)

# Load original dataset
measure = pd.read_csv("data/original/test_measure.csv")

# Create output directory
output_dir = Path("outputs/tables")
output_dir.mkdir(parents=True, exist_ok=True)

# Convert numerical columns
numeric_columns = ["time", "Speed", "HR", "VO2", "VCO2", "RR", "VE"]

for col in numeric_columns:
    measure[col] = pd.to_numeric(measure[col], errors="coerce")

# Remove rows without essential identifiers
measure = measure.dropna(subset=["ID", "ID_test"])

# ==========================================
# 1. GENERAL DATASET INFORMATION
# ==========================================

print("\n1. DATASET INFORMATION")
print("Total observations:", len(measure))
print("Participants:", measure["ID"].nunique())
print("Test sessions:", measure["ID_test"].nunique())

# ==========================================
# 2. SESSION SUMMARY
# ==========================================

session_summary = (
    measure.groupby(["ID", "ID_test"])
    .agg(
        observations=("HR", "count"),
        start_time=("time", "min"),
        end_time=("time", "max"),
        minimum_HR=("HR", "min"),
        maximum_HR=("HR", "max"),
        average_HR=("HR", "mean"),
        minimum_speed=("Speed", "min"),
        maximum_speed=("Speed", "max"),
        zero_speed_records=("Speed", lambda x: (x == 0).sum())
    )
    .reset_index()
)

print("\n2. SESSION SUMMARY")
print(session_summary.to_string(index=False))

session_summary.to_csv(
    output_dir / "step2_session_summary.csv",
    index=False
)

# ==========================================
# 3. TIME ORDER VALIDATION
# ==========================================

print("\n3. TIME ORDER VALIDATION")

time_results = []

for (participant, session), group in measure.groupby(
    ["ID", "ID_test"]
):
    group = group.sort_index().copy()

    original_time = group["time"].dropna()

    decreases = (
        original_time.diff() < 0
    ).sum()

    sorted_group = group.sort_values("time")

    time_results.append({
        "ID": participant,
        "ID_test": session,
        "original_time_decreases": decreases,
        "minimum_time": original_time.min(),
        "maximum_time": original_time.max(),
        "sorted_records": len(sorted_group)
    })

time_report = pd.DataFrame(time_results)

print(time_report.to_string(index=False))

time_report.to_csv(
    output_dir / "step2_time_validation.csv",
    index=False
)

# ==========================================
# 4. SPEED TRANSITIONS
# ==========================================

print("\n4. SPEED TRANSITIONS")

transition_results = []

for (participant, session), group in measure.groupby(
    ["ID", "ID_test"]
):
    group = group.sort_values("time").copy()

    group["previous_speed"] = group["Speed"].shift(1)

    transitions = group[
        group["Speed"].ne(group["previous_speed"])
    ]

    for _, row in transitions.iterrows():
        transition_results.append({
            "ID": participant,
            "ID_test": session,
            "time": row["time"],
            "previous_speed": row["previous_speed"],
            "current_speed": row["Speed"],
            "HR": row["HR"]
        })

transition_df = pd.DataFrame(transition_results)

print(transition_df.head(50).to_string(index=False))

transition_df.to_csv(
    output_dir / "step2_speed_transitions.csv",
    index=False
)

# ==========================================
# 5. RECOVERY CANDIDATE INSPECTION
# ==========================================

print("\n5. POSSIBLE RECOVERY PERIODS")

recovery_candidates = []

for (participant, session), group in measure.groupby(
    ["ID", "ID_test"]
):
    group = group.sort_values("time").copy()

    # Look for a transition from positive speed to zero
    group["previous_speed"] = group["Speed"].shift(1)

    candidates = group[
        (group["previous_speed"] > 0) &
        (group["Speed"] == 0)
    ]

    for _, row in candidates.iterrows():
        recovery_candidates.append({
            "ID": participant,
            "ID_test": session,
            "time": row["time"],
            "HR_at_transition": row["HR"],
            "previous_speed": row["previous_speed"],
            "current_speed": row["Speed"]
        })

recovery_df = pd.DataFrame(recovery_candidates)

if recovery_df.empty:
    print("No positive-to-zero speed transitions found.")
else:
    print(recovery_df.to_string(index=False))

recovery_df.to_csv(
    output_dir / "step2_recovery_candidates.csv",
    index=False
)

# ==========================================
# 6. FINAL REPORT
# ==========================================

print("\n6. GENERATED FILES")

print("outputs/tables/step2_session_summary.csv")
print("outputs/tables/step2_time_validation.csv")
print("outputs/tables/step2_speed_transitions.csv")
print("outputs/tables/step2_recovery_candidates.csv")

print("\nSTEP 2 INSPECTION COMPLETED")
