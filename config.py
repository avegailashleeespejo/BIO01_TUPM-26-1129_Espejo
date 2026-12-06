import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is missing. Create a .env file; see README.md.")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + str(BASE_DIR / "instance" / "users.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_TIME_LIMIT = 3600

# BIO-01 dataset column mapping. Change these values to match your approved CSV headers.
DATASET_PATH = BASE_DIR / "data" / "original" / "bio01_dataset.csv"
COLUMN_MAP = {
    "participant": "participant_id",
    "timestamp": "timestamp",
    "heart_rate": "heart_rate",
    "activity": "activity",
    "recovery_time": "recovery_time_seconds",
    "recovery_marker": "recovery_marker",
}
# Set this to the exact activity label used by your dataset after inspecting its values.
RECOVERY_ACTIVITY_VALUE = "recovery"
# Set True only if the dataset has a reliable marker column identifying recovery observations.
REQUIRE_RECOVERY_MARKER = False
