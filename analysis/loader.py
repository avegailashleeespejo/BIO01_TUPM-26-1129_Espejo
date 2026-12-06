from pathlib import Path
import pandas as pd
from config import DATASET_PATH, COLUMN_MAP

class AnalysisError(Exception):
    pass

def load_dataset():
    path = Path(DATASET_PATH)
    if not path.exists():
        raise AnalysisError(
            f"Dataset not found: {path}. Add your instructor-approved CSV to data/original "
            "and update DATASET_PATH in config.py."
        )
    try:
        raw = pd.read_csv(path)
    except Exception as exc:
        raise AnalysisError(f"Could not read the CSV dataset: {exc}") from exc

    missing = [source for source in COLUMN_MAP.values() if source not in raw.columns]
    if missing:
        raise AnalysisError(
            "Dataset columns do not match config.py. Missing column(s): "
            + ", ".join(missing)
            + ". Inspect your CSV headers and update COLUMN_MAP."
        )
    rename = {source: canonical for canonical, source in COLUMN_MAP.items()}
    return raw.rename(columns=rename), len(raw)
