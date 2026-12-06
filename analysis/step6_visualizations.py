
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# BIO-01: STEP 6 - STATIC VISUALIZATIONS
# ==========================================

print("=" * 65)
print("BIO-01: HEART RATE RECOVERY")
print("STEP 6: STATIC VISUALIZATIONS")
print("=" * 65)

# ==========================================
# 1. LOAD DATA
# ==========================================

table_dir = Path("outputs/tables")
clean_dir = Path("outputs/cleaned")
graph_dir = Path("outputs/graphs")

graph_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    clean_dir / "bio01_cleaned_recovery.csv"
)

sessions = pd.read_csv(
    clean_dir / "bio01_session_summary.csv"
)

# Number observations within each session
df = df.sort_values(
    ["ID", "ID_test", "time_since_transition"]
).reset_index(drop=True)

df["observation_number"] = (
    df.groupby(["ID", "ID_test"]).cumcount() + 1
)

# ==========================================
# 2. GRAPH 1: HEART RATE RECOVERY CURVE
# ==========================================

print("\n1. GENERATING HEART RATE RECOVERY CURVE")

progression = (
    df.groupby("observation_number")
    .agg(
        mean_HR=("HR", "mean"),
        std_HR=("HR", "std"),
        mean_recovery=("HR_recovery", "mean")
    )
    .reset_index()
)

plt.figure(figsize=(10, 6))

plt.plot(
    progression["observation_number"],
    progression["mean_HR"],
    marker="o",
    linewidth=2,
    label="Mean Heart Rate"
)

plt.fill_between(
    progression["observation_number"],
    progression["mean_HR"] - progression["std_HR"],
    progression["mean_HR"] + progression["std_HR"],
    alpha=0.2,
    label="±1 Standard Deviation"
)

plt.title(
    "Heart Rate Recovery Progression",
    fontsize=15,
    fontweight="bold"
)

plt.xlabel("Recovery Observation Number")
plt.ylabel("Heart Rate (BPM)")

plt.xticks(range(1, 11))
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    graph_dir / "graph1_heart_rate_recovery.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 3. GRAPH 2: HEART RATE DISTRIBUTION
# ==========================================

print("2. GENERATING HEART RATE DISTRIBUTION")

plt.figure(figsize=(10, 6))

box_data = [
    df.loc[
        df["observation_number"] == number,
        "HR"
    ].dropna()
    for number in range(1, 11)
]

plt.boxplot(
    box_data,
    tick_labels=list(range(1, 11)),
    patch_artist=True,
    showmeans=True
)

plt.title(
    "Heart Rate Distribution During Recovery",
    fontsize=15,
    fontweight="bold"
)

plt.xlabel("Recovery Observation Number")
plt.ylabel("Heart Rate (BPM)")

plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    graph_dir / "graph2_heart_rate_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 4. GRAPH 3: PARTICIPANT RECOVERY COMPARISON
# ==========================================

print("3. GENERATING PARTICIPANT RECOVERY COMPARISON")

sessions["total_HR_decrease"] = (
    sessions["HR_at_transition"] -
    sessions["HR_last"]
)

plt.figure(figsize=(10, 6))

plt.scatter(
    sessions["HR_at_transition"],
    sessions["total_HR_decrease"],
    s=65,
    alpha=0.8,
    label="Participants"
)

# Regression line
x = sessions["HR_at_transition"].to_numpy()
y = sessions["total_HR_decrease"].to_numpy()

if len(x) >= 2 and np.unique(x).size >= 2:

    slope, intercept = np.polyfit(x, y, 1)

    line_x = np.linspace(x.min(), x.max(), 100)
    line_y = slope * line_x + intercept

    plt.plot(
        line_x,
        line_y,
        linestyle="--",
        linewidth=2,
        label="Linear Trend"
    )

plt.axhline(
    0,
    linestyle=":",
    alpha=0.7,
    label="No Net HR Decrease"
)

plt.title(
    "Participant Heart Rate Recovery Comparison",
    fontsize=15,
    fontweight="bold"
)

plt.xlabel("Initial Heart Rate (BPM)")
plt.ylabel("Total Heart Rate Decrease (BPM)")

plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    graph_dir / "graph3_participant_recovery.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 5. SAVE VISUALIZATION DATA
# ==========================================

progression.to_csv(
    table_dir / "step6_visualization_progression.csv",
    index=False
)

sessions.to_csv(
    table_dir / "step6_visualization_sessions.csv",
    index=False
)

# ==========================================
# 6. FINAL REPORT
# ==========================================

print("\n4. GENERATED GRAPH FILES")

print(
    "outputs/graphs/graph1_heart_rate_recovery.png"
)

print(
    "outputs/graphs/graph2_heart_rate_distribution.png"
)

print(
    "outputs/graphs/graph3_participant_recovery.png"
)

print("\nSTEP 6 COMPLETED SUCCESSFULLY")
