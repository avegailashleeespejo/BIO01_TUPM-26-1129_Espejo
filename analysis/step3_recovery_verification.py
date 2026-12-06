
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BIO-01: STEP 3 - RECOVERY VERIFICATION
# ==========================================

print("=" * 65)
print("BIO-01: HEART RATE RECOVERY")
print("STEP 3: VERIFYING RECOVERY MEASUREMENTS")
print("=" * 65)

# Load original dataset
df = pd.read_csv("data/original/test_measure.csv")

# Output directory
output_dir = Path("outputs/tables")
output_dir.mkdir(parents=True, exist_ok=True)

# Convert numerical columns
for col in ["time", "Speed", "HR"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove invalid essential measurements
df = df.dropna(subset=["ID", "ID_test", "time", "Speed", "HR"])

# Sort measurements chronologically within each session
df = df.sort_values(
    ["ID", "ID_test", "time"]
).reset_index(drop=True)

# ==========================================
# 1. IDENTIFY RECOVERY TRANSITIONS
# ==========================================

print("\n1. IDENTIFYING RECOVERY TRANSITIONS")

transitions = []

for (participant, session), group in df.groupby(["ID", "ID_test"]):

    group = group.sort_values("time").reset_index(drop=True)

    previous_speed = group["Speed"].shift(1)

    candidates = group[
        (previous_speed > 0) &
        (group["Speed"] == 0)
    ]

    for _, row in candidates.iterrows():

        transitions.append({
            "ID": participant,
            "ID_test": session,
            "transition_time": row["time"],
            "HR_at_transition": row["HR"],
            "previous_speed": previous_speed.loc[row.name]
        })

transition_df = pd.DataFrame(transitions)

print("Recovery candidates:", len(transition_df))

# ==========================================
# 2. INSPECT FOLLOWING MEASUREMENTS
# ==========================================

print("\n2. FOLLOWING MEASUREMENTS")

recovery_records = []
summary_records = []

for _, candidate in transition_df.iterrows():

    participant = candidate["ID"]
    session = candidate["ID_test"]
    transition_time = candidate["transition_time"]

    group = df[
        (df["ID"] == participant) &
        (df["ID_test"] == session)
    ].sort_values("time")

    # Measurements strictly after transition
    following = group[
        group["time"] > transition_time
    ].head(10).copy()

    print("\n" + "-" * 55)
    print(f"Participant: {participant}")
    print(f"Session: {session}")
    print(f"Transition time: {transition_time}")
    print(f"HR at transition: {candidate['HR_at_transition']} BPM")

    if following.empty:
        print("No measurements after transition.")
        continue

    following["time_since_transition"] = (
        following["time"] - transition_time
    )

    following["HR_change"] = (
        following["HR"] - candidate["HR_at_transition"]
    )

    print("\nNext 10 measurements:")
    print(
        following[
            ["time", "time_since_transition", "Speed", "HR", "HR_change"]
        ].to_string(index=False)
    )

    # Store individual measurements
    for _, row in following.iterrows():

        recovery_records.append({
            "ID": participant,
            "ID_test": session,
            "transition_time": transition_time,
            "time": row["time"],
            "time_since_transition": row["time_since_transition"],
            "Speed": row["Speed"],
            "HR_at_transition": candidate["HR_at_transition"],
            "HR": row["HR"],
            "HR_change": row["HR_change"]
        })

    # Calculate preliminary recovery indicators
    summary_records.append({
        "ID": participant,
        "ID_test": session,
        "transition_time": transition_time,
        "HR_at_transition": candidate["HR_at_transition"],
        "following_records": len(following),
        "first_following_HR": following["HR"].iloc[0],
        "last_following_HR": following["HR"].iloc[-1],
        "minimum_following_HR": following["HR"].min(),
        "maximum_following_HR": following["HR"].max(),
        "last_elapsed_time": following["time_since_transition"].iloc[-1],
        "HR_change_first": (
            following["HR"].iloc[0] -
            candidate["HR_at_transition"]
        ),
        "HR_change_last": (
            following["HR"].iloc[-1] -
            candidate["HR_at_transition"]
        ),
        "all_following_speeds_zero": (
            following["Speed"] == 0
        ).all()
    })

# ==========================================
# 3. SAVE RESULTS
# ==========================================

recovery_data = pd.DataFrame(recovery_records)
recovery_summary = pd.DataFrame(summary_records)

recovery_data.to_csv(
    output_dir / "step3_recovery_measurements.csv",
    index=False
)

recovery_summary.to_csv(
    output_dir / "step3_recovery_summary.csv",
    index=False
)

# ==========================================
# 4. TIME INTERVAL ANALYSIS
# ==========================================

print("\n3. TIME INTERVAL ANALYSIS")

intervals = []

for (participant, session), group in df.groupby(["ID", "ID_test"]):

    differences = group["time"].diff().dropna()

    positive_differences = differences[differences > 0]

    if not positive_differences.empty:

        intervals.append({
            "ID": participant,
            "ID_test": session,
            "median_time_interval": positive_differences.median(),
            "minimum_time_interval": positive_differences.min(),
            "maximum_time_interval": positive_differences.max()
        })

interval_df = pd.DataFrame(intervals)

print(interval_df.describe().to_string())

interval_df.to_csv(
    output_dir / "step3_time_intervals.csv",
    index=False
)

# ==========================================
# 5. FINAL REPORT
# ==========================================

print("\n4. RECOVERY VERIFICATION SUMMARY")

if not recovery_summary.empty:

    print("Sessions with following measurements:",
          len(recovery_summary))

    print(
        "Sessions where all next 10 speeds remain zero:",
        recovery_summary["all_following_speeds_zero"].sum()
    )

    print("\nHeart rate changes:")
    print(
        recovery_summary[
            ["HR_change_first", "HR_change_last"]
        ].describe()
    )

else:
    print("No following measurements were identified.")

print("\nGENERATED FILES:")
print("outputs/tables/step3_recovery_measurements.csv")
print("outputs/tables/step3_recovery_summary.csv")
print("outputs/tables/step3_time_intervals.csv")

print("\nSTEP 3 COMPLETED")
