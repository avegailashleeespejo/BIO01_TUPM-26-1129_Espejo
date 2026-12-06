
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

# ==========================================
# BIO-01: STEP 5 - STATISTICAL ANALYSIS
# ==========================================

print("=" * 70)
print("BIO-01: HEART RATE RECOVERY")
print("STEP 5: STATISTICAL ANALYSIS")
print("=" * 70)

# ==========================================
# 1. LOAD CLEANED DATA
# ==========================================

data_path = Path("outputs/cleaned")
output_path = Path("outputs/tables")

output_path.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    data_path / "bio01_cleaned_recovery.csv"
)

sessions = pd.read_csv(
    data_path / "bio01_session_summary.csv"
)

print("\n1. DATASET INFORMATION")
print("Recovery measurements:", len(df))
print("Recovery sessions:", len(sessions))

# Convert numerical columns
numeric_columns = [
    "time_since_transition",
    "HR",
    "HR_at_transition",
    "HR_recovery",
    "HR_change"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove incomplete observations
df = df.dropna(subset=["HR", "HR_recovery"])

# Sort observations
df = df.sort_values(
    ["ID", "ID_test", "time_since_transition"]
).reset_index(drop=True)

# Number each observation within a session
df["observation_number"] = (
    df.groupby(["ID", "ID_test"]).cumcount() + 1
)

# ==========================================
# 2. DESCRIPTIVE STATISTICS
# ==========================================

print("\n2. DESCRIPTIVE STATISTICS")

variables = [
    "HR",
    "HR_at_transition",
    "HR_recovery",
    "time_since_transition"
]

descriptive = df[variables].describe().T

descriptive["variance"] = df[variables].var()
descriptive["skewness"] = df[variables].skew()
descriptive["kurtosis"] = df[variables].kurtosis()
descriptive["range"] = (
    df[variables].max() - df[variables].min()
)

descriptive["IQR"] = (
    df[variables].quantile(0.75) -
    df[variables].quantile(0.25)
)

print(descriptive.round(3))

descriptive.to_csv(
    output_path / "step5_descriptive_statistics.csv"
)

# ==========================================
# 3. SESSION-LEVEL RECOVERY STATISTICS
# ==========================================

print("\n3. SESSION-LEVEL RECOVERY STATISTICS")

session_stats = sessions[
    [
        "HR_at_transition",
        "HR_first",
        "HR_last",
        "minimum_HR",
        "maximum_HR",
        "mean_HR",
        "total_HR_decrease",
        "recovery_after_10_observations"
    ]
].describe().T

session_stats.to_csv(
    output_path / "step5_session_statistics.csv"
)

print(session_stats.round(3))

# ==========================================
# 4. RECOVERY PROGRESSION
# ==========================================

print("\n4. RECOVERY PROGRESSION")

progression = (
    df.groupby("observation_number")
    .agg(
        mean_HR=("HR", "mean"),
        median_HR=("HR", "median"),
        std_HR=("HR", "std"),
        mean_recovery=("HR_recovery", "mean"),
        mean_elapsed_time=("time_since_transition", "mean"),
        session_count=("ID_test", "nunique")
    )
    .reset_index()
)

print(progression.round(3).to_string(index=False))

progression.to_csv(
    output_path / "step5_recovery_progression.csv",
    index=False
)

# ==========================================
# 5. PERCENTAGE HR DECREASE
# ==========================================

print("\n5. PERCENTAGE HR DECREASE")

sessions["HR_decrease_percentage"] = (
    sessions["total_HR_decrease"] /
    sessions["HR_at_transition"]
) * 100

print(
    sessions[
        ["ID", "ID_test", "HR_decrease_percentage"]
    ].to_string(index=False)
)

sessions.to_csv(
    output_path / "step5_session_percentages.csv",
    index=False
)

print("\nAverage percentage decrease:",
      round(sessions["HR_decrease_percentage"].mean(), 3), "%")

# ==========================================
# 6. NORMALITY TEST
# ==========================================

print("\n6. NORMALITY TEST")

paired_difference = (
    sessions["HR_at_transition"] -
    sessions["HR_last"]
).dropna()

if 3 <= len(paired_difference) <= 5000:

    shapiro_result = stats.shapiro(paired_difference)

    print("Shapiro-Wilk statistic:",
          round(shapiro_result.statistic, 4))

    print("Shapiro-Wilk p-value:",
          round(shapiro_result.pvalue, 5))

    if shapiro_result.pvalue > 0.05:
        print("Interpretation: No significant evidence against normality.")
    else:
        print("Interpretation: Evidence against normality.")

# ==========================================
# 7. PAIRED STATISTICAL COMPARISON
# ==========================================

print("\n7. PAIRED STATISTICAL COMPARISON")

before = sessions["HR_at_transition"].dropna()
after = sessions["HR_last"].dropna()

# Align observations by session
paired = sessions[
    ["HR_at_transition", "HR_last"]
].dropna()

before = paired["HR_at_transition"]
after = paired["HR_last"]

difference = before - after

print("Mean initial HR:", round(before.mean(), 3))
print("Mean final HR:", round(after.mean(), 3))
print("Mean HR decrease:", round(difference.mean(), 3))

if len(difference) >= 2:

    # Paired t-test
    t_result = stats.ttest_rel(before, after)

    print("\nPaired t-test")
    print("T-statistic:", round(t_result.statistic, 4))
    print("P-value:", round(t_result.pvalue, 5))

    # Wilcoxon signed-rank test
    if not np.allclose(difference, 0):

        wilcoxon_result = stats.wilcoxon(
            before,
            after,
            alternative="two-sided"
        )

        print("\nWilcoxon signed-rank test")
        print("Statistic:", round(wilcoxon_result.statistic, 4))
        print("P-value:", round(wilcoxon_result.pvalue, 5))

    # Effect size: paired Cohen's dz
    if difference.std(ddof=1) > 0:
        cohens_dz = (
            difference.mean() /
            difference.std(ddof=1)
        )
    else:
        cohens_dz = np.nan

    print("\nCohen's dz:", round(cohens_dz, 4))

    # 95% confidence interval for mean difference
    confidence = stats.t.interval(
        0.95,
        df=len(difference) - 1,
        loc=difference.mean(),
        scale=stats.sem(difference)
    )

    print(
        "95% Confidence Interval:",
        tuple(round(x, 3) for x in confidence)
    )

# ==========================================
# 8. CORRELATION ANALYSIS
# ==========================================

print("\n8. CORRELATION ANALYSIS")

correlation_data = sessions[
    [
        "HR_at_transition",
        "HR_last",
        "total_HR_decrease",
        "last_elapsed_time"
    ]
].dropna()

correlation_results = []

pairs = [
    ("HR_at_transition", "total_HR_decrease"),
    ("HR_at_transition", "HR_last"),
    ("last_elapsed_time", "total_HR_decrease")
]

for x, y in pairs:

    if (
        correlation_data[x].nunique() > 1 and
        correlation_data[y].nunique() > 1
    ):

        pearson = stats.pearsonr(
            correlation_data[x],
            correlation_data[y]
        )

        spearman = stats.spearmanr(
            correlation_data[x],
            correlation_data[y]
        )

        correlation_results.append({
            "Variable_1": x,
            "Variable_2": y,
            "Pearson_r": pearson.statistic,
            "Pearson_p": pearson.pvalue,
            "Spearman_rho": spearman.statistic,
            "Spearman_p": spearman.pvalue
        })

correlation_df = pd.DataFrame(correlation_results)

print(correlation_df.round(4).to_string(index=False))

correlation_df.to_csv(
    output_path / "step5_correlation_analysis.csv",
    index=False
)

# ==========================================
# 9. OUTLIER DETECTION USING IQR
# ==========================================

print("\n9. OUTLIER DETECTION")

q1 = df["HR"].quantile(0.25)
q3 = df["HR"].quantile(0.75)

iqr = q3 - q1

lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr

outliers = df[
    (df["HR"] < lower_bound) |
    (df["HR"] > upper_bound)
]

print("Lower bound:", round(lower_bound, 3))
print("Upper bound:", round(upper_bound, 3))
print("Potential outliers:", len(outliers))

outliers.to_csv(
    output_path / "step5_potential_outliers.csv",
    index=False
)

# ==========================================
# 10. EXPORT STATISTICAL REPORT
# ==========================================

report = []

report.append("BIO-01: HEART RATE RECOVERY")
report.append("STEP 5: STATISTICAL ANALYSIS")
report.append("=" * 55)

report.append(
    f"Total measurements: {len(df)}"
)

report.append(
    f"Total sessions: {len(sessions)}"
)

report.append(
    f"Mean heart rate: {df['HR'].mean():.3f} BPM"
)

report.append(
    f"Median heart rate: {df['HR'].median():.3f} BPM"
)

report.append(
    f"Heart rate standard deviation: {df['HR'].std():.3f}"
)

report.append(
    f"Mean session HR decrease: {difference.mean():.3f} BPM"
)

report.append(
    f"Mean percentage decrease: "
    f"{sessions['HR_decrease_percentage'].mean():.3f}%"
)

if len(difference) >= 2:
    report.append(
        f"Paired t-test p-value: {t_result.pvalue:.5f}"
    )

report.append(
    f"Potential HR outliers: {len(outliers)}"
)

report.append("=" * 55)
report.append("END OF STATISTICAL REPORT")

with open(
    output_path / "step5_statistical_report.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write("\n".join(report))

# ==========================================
# 11. FINAL OUTPUT
# ==========================================

print("\n10. GENERATED FILES")

files = [
    "step5_descriptive_statistics.csv",
    "step5_session_statistics.csv",
    "step5_recovery_progression.csv",
    "step5_session_percentages.csv",
    "step5_correlation_analysis.csv",
    "step5_potential_outliers.csv",
    "step5_statistical_report.txt"
]

for filename in files:
    print(f"outputs/tables/{filename}")

print("\nSTEP 5 COMPLETED SUCCESSFULLY")
