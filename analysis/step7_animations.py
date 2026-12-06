
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from pathlib import Path

# ==========================================
# BIO-01: STEP 7 - DATA ANIMATIONS
# ==========================================

print("=" * 65)
print("BIO-01: HEART RATE RECOVERY")
print("STEP 7: DATA ANIMATIONS")
print("=" * 65)

# ==========================================
# 1. LOAD CLEANED DATA
# ==========================================

clean_dir = Path("outputs/cleaned")
output_dir = Path("outputs/animations")

output_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    clean_dir / "bio01_cleaned_recovery.csv"
)

sessions = pd.read_csv(
    clean_dir / "bio01_session_summary.csv"
)

# Convert numerical columns
df["HR"] = pd.to_numeric(df["HR"], errors="coerce")
df["time_since_transition"] = pd.to_numeric(
    df["time_since_transition"], errors="coerce"
)

df = df.dropna(
    subset=["HR", "time_since_transition"]
)

# Sort recovery measurements
df = df.sort_values(
    ["ID", "ID_test", "time_since_transition"]
).reset_index(drop=True)

# Number observations within each session
df["observation_number"] = (
    df.groupby(["ID", "ID_test"]).cumcount() + 1
)

print("\n1. DATASET INFORMATION")
print("Measurements:", len(df))
print("Recovery sessions:", df["ID_test"].nunique())

# ==========================================
# 2. PREPARE SESSION DATA
# ==========================================

print("\n2. PREPARING SESSION DATA")

session_records = []

for (participant, test), group in df.groupby(
    ["ID", "ID_test"]
):

    group = group.sort_values("observation_number")

    initial_hr = group["HR_at_transition"].iloc[0]
    final_hr = group["HR"].iloc[-1]

    session_records.append({
        "ID": participant,
        "ID_test": test,
        "HR_at_transition": initial_hr,
        "HR_last": final_hr,
        "total_HR_decrease": initial_hr - final_hr
    })

session_data = pd.DataFrame(session_records)

session_data = session_data.sort_values(
    "ID_test"
).reset_index(drop=True)

print("Prepared sessions:", len(session_data))

# ==========================================
# 3. ANIMATION 1:
# HEART RATE RECOVERY PROGRESSION
# ==========================================

print("\n3. CREATING ANIMATION 1")

fig, ax = plt.subplots(figsize=(10, 6))

observation_numbers = sorted(
    df["observation_number"].unique()
)

def animate_recovery(frame):

    ax.clear()

    current_observation = observation_numbers[frame]

    # Plot individual recovery sessions
    for (participant, test), group in df.groupby(
        ["ID", "ID_test"]
    ):

        group = group.sort_values("observation_number")

        visible_data = group[
            group["observation_number"] <= current_observation
        ]

        ax.plot(
            visible_data["observation_number"],
            visible_data["HR"],
            alpha=0.25,
            linewidth=1
        )

    # Calculate and display mean HR
    progression = (
        df.groupby("observation_number")["HR"]
        .mean()
        .reset_index()
    )

    visible_mean = progression[
        progression["observation_number"] <= current_observation
    ]

    ax.plot(
        visible_mean["observation_number"],
        visible_mean["HR"],
        marker="o",
        linewidth=3,
        label="Average Heart Rate"
    )

    ax.set_title(
        "BIO-01: Heart Rate Recovery Progression\n"
        f"Observation {current_observation} of "
        f"{len(observation_numbers)}",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Recovery Observation Number")
    ax.set_ylabel("Heart Rate (BPM)")

    ax.set_xlim(1, max(observation_numbers))
    ax.set_ylim(
        df["HR"].min() - 10,
        df["HR"].max() + 10
    )

    ax.set_xticks(observation_numbers)
    ax.grid(alpha=0.3)
    ax.legend()

    fig.tight_layout()

animation1 = FuncAnimation(
    fig,
    animate_recovery,
    frames=len(observation_numbers),
    interval=700,
    repeat=True
)

animation1.save(
    output_dir / "animation1_heart_rate_recovery.gif",
    writer=PillowWriter(fps=2)
)

plt.close(fig)

print("Animation 1 saved successfully.")

# ==========================================
# 4. ANIMATION 2:
# PARTICIPANT RECOVERY COMPARISON
# ==========================================

print("\n4. CREATING ANIMATION 2")

fig, ax = plt.subplots(figsize=(10, 6))

# Set fixed axis limits
x_min = session_data["HR_at_transition"].min() - 10
x_max = session_data["HR_at_transition"].max() + 10

y_min = session_data["total_HR_decrease"].min() - 3
y_max = session_data["total_HR_decrease"].max() + 3

def animate_comparison(frame):

    ax.clear()

    visible = session_data.iloc[:frame + 1]

    # Separate decreased and increased HR sessions
    decreased = visible[
        visible["total_HR_decrease"] > 0
    ]

    increased = visible[
        visible["total_HR_decrease"] < 0
    ]

    unchanged = visible[
        visible["total_HR_decrease"] == 0
    ]

    if not decreased.empty:
        ax.scatter(
            decreased["HR_at_transition"],
            decreased["total_HR_decrease"],
            s=85,
            alpha=0.8,
            label="Heart Rate Decreased"
        )

    if not increased.empty:
        ax.scatter(
            increased["HR_at_transition"],
            increased["total_HR_decrease"],
            s=85,
            alpha=0.8,
            label="Heart Rate Increased"
        )

    if not unchanged.empty:
        ax.scatter(
            unchanged["HR_at_transition"],
            unchanged["total_HR_decrease"],
            s=85,
            alpha=0.8,
            label="No Net Change"
        )

    # Add participant labels
    for _, row in visible.iterrows():

        ax.annotate(
            str(row["ID_test"]),
            (
                row["HR_at_transition"],
                row["total_HR_decrease"]
            ),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=7
        )

    # Zero reference line
    ax.axhline(
        0,
        linestyle="--",
        linewidth=1.5,
        label="No Net HR Decrease"
    )

    ax.set_title(
        "BIO-01: Participant Recovery Comparison\n"
        f"Sessions displayed: {frame + 1} "
        f"of {len(session_data)}",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Initial Heart Rate (BPM)")
    ax.set_ylabel("Total Heart Rate Decrease (BPM)")

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

    fig.tight_layout()

animation2 = FuncAnimation(
    fig,
    animate_comparison,
    frames=len(session_data),
    interval=500,
    repeat=True
)

animation2.save(
    output_dir / "animation2_participant_comparison.gif",
    writer=PillowWriter(fps=2)
)

plt.close(fig)

# ==========================================
# 5. SAVE ANIMATION DATA
# ==========================================

session_data.to_csv(
    "outputs/tables/step7_animation_session_data.csv",
    index=False
)

# ==========================================
# 6. FINAL OUTPUT
# ==========================================

print("\n5. GENERATED FILES")

print(
    "outputs/animations/"
    "animation1_heart_rate_recovery.gif"
)

print(
    "outputs/animations/"
    "animation2_participant_comparison.gif"
)

print(
    "outputs/tables/"
    "step7_animation_session_data.csv"
)

print("\nSTEP 7 COMPLETED SUCCESSFULLY")
