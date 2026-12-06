import pandas as pd

def clean_dataset(df):
    data = df.copy()
    before = len(data)
    data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce")
    data["heart_rate"] = pd.to_numeric(data["heart_rate"], errors="coerce")
    data["recovery_time"] = pd.to_numeric(data["recovery_time"], errors="coerce")

    missing_before = data.isna().sum().to_dict()
    invalid_hr = (data["heart_rate"].notna()) & ((data["heart_rate"] <= 0) | (data["heart_rate"] > 250))
    invalid_rows = int(invalid_hr.sum())
    data = data.loc[~invalid_hr].copy()

    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates()
    data = data.dropna(subset=["participant", "timestamp", "heart_rate", "recovery_time"])
    data = data.sort_values(["participant", "recovery_time", "timestamp"]).reset_index(drop=True)

    summary = {
        "input_rows": before,
        "missing_values_before": {k: int(v) for k, v in missing_before.items()},
        "invalid_heart_rate_rows_excluded": invalid_rows,
        "duplicate_rows_removed": duplicates,
        "final_rows": len(data),
        "rows_excluded_total": before - len(data),
    }
    return data, summary
