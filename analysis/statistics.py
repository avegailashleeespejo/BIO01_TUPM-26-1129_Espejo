import numpy as np
import pandas as pd
from scipy.stats import skew

def calculate_statistics(df):
    if len(df) < 2:
        raise ValueError("At least two valid recovery observations are required.")
    values = df["heart_rate"].dropna().to_numpy(dtype=float)
    if len(values) < 2:
        raise ValueError("At least two valid heart-rate values are required.")

    q1, q3 = np.percentile(values, [25, 75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outliers = int(((values < lower) | (values > upper)).sum())

    corr = None
    paired = df[["recovery_time", "heart_rate"]].dropna()
    if len(paired) >= 2 and paired["recovery_time"].nunique() > 1 and paired["heart_rate"].nunique() > 1:
        corr = float(paired["recovery_time"].corr(paired["heart_rate"]))

    summary = {
        "count": int(len(values)),
        "mean": float(np.mean(values)),
        "median": float(np.median(values)),
        "std_sample": float(np.std(values, ddof=1)),
        "variance_sample": float(np.var(values, ddof=1)),
        "minimum": float(np.min(values)),
        "maximum": float(np.max(values)),
        "range": float(np.ptp(values)),
        "skewness": float(skew(values, bias=False)) if len(values) >= 3 else None,
        "iqr": float(iqr),
        "outlier_count_iqr": outliers,
        "recovery_time_heart_rate_correlation": corr,
    }

    group_table = (
        df.groupby("participant")["heart_rate"]
        .agg(["count", "mean", "median", "std"])
        .reset_index()
        .rename(columns={"participant": "Participant"})
    )
    return summary, group_table
