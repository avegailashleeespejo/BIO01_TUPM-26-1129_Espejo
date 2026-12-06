from config import RECOVERY_ACTIVITY_VALUE, REQUIRE_RECOVERY_MARKER

def apply_recovery_filter(df):
    """Retain recovery observations; confirm the activity label against the real dataset."""
    filtered = df.copy()
    if RECOVERY_ACTIVITY_VALUE:
        filtered = filtered[
            filtered["activity"].astype(str).str.strip().str.lower()
            == str(RECOVERY_ACTIVITY_VALUE).strip().lower()
        ]
    if REQUIRE_RECOVERY_MARKER:
        marker = filtered["recovery_marker"].astype(str).str.strip().str.lower()
        filtered = filtered[marker.isin(["1", "true", "yes", "recovery"])]
    return filtered
