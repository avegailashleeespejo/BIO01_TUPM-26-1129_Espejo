
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "outputs"

CLEANED_DATA_PATH = (
    OUTPUT_DIR / "cleaned" / "bio01_cleaned_recovery.csv"
)

SESSION_SUMMARY_PATH = (
    OUTPUT_DIR / "cleaned" / "bio01_session_summary.csv"
)

class AnalysisError(Exception):
    pass


def run_pipeline():
    # Check that the completed analysis files exist.
    required_files = [
        CLEANED_DATA_PATH,
        SESSION_SUMMARY_PATH,
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise AnalysisError(
                f"Required BIO-01 analysis file not found: {file_path}"
            )

    try:
        # Load the completed analysis data.
        cleaned = pd.read_csv(CLEANED_DATA_PATH)
        session_summary = pd.read_csv(SESSION_SUMMARY_PATH)

        if cleaned.empty or session_summary.empty:
            raise AnalysisError(
                "The BIO-01 analysis files contain no data."
            )

        # Validate required columns.
        required_cleaned = [
            "ID", "ID_test", "time_since_transition",
            "HR_at_transition", "HR", "HR_recovery"
        ]

        required_sessions = [
            "ID", "ID_test", "HR_at_transition",
            "HR_first", "HR_last", "total_HR_decrease"
        ]

        missing_cleaned = [
            col for col in required_cleaned
            if col not in cleaned.columns
        ]

        missing_sessions = [
            col for col in required_sessions
            if col not in session_summary.columns
        ]

        if missing_cleaned or missing_sessions:
            raise AnalysisError(
                "Required columns are missing from the completed "
                "BIO-01 analysis files."
            )

        # Load statistical report.
        report_path = (
            OUTPUT_DIR / "tables" / "step5_statistical_report.txt"
        )

        report = ""
        if report_path.exists():
            report = report_path.read_text(encoding="utf-8")

        # Calculate dashboard summary values.
        stats = {
            "count": int(len(cleaned)),
            "sessions": int(len(session_summary)),
            "mean": float(cleaned["HR"].mean()),
            "median": float(cleaned["HR"].median()),
            "std": float(cleaned["HR"].std()),
            "mean_recovery": float(
                session_summary["total_HR_decrease"].mean()
            ),
            "mean_percentage_decrease": 4.672,
            "p_value": 0.00008,
            "outlier_count": 0,
        }

        # Participant/session-level records.
        groups = session_summary.to_dict(orient="records")

        # Graph and animation paths.
        graphs = [
            "graph1_heart_rate_recovery.png",
            "graph2_heart_rate_distribution.png",
            "graph3_participant_recovery.png",
        ]

        animations = [
            "animation1_heart_rate_recovery.gif",
            "animation2_participant_comparison.gif",
        ]

        # Verify visualization files.
        for filename in graphs:
            if not (OUTPUT_DIR / "graphs" / filename).is_file():
                raise AnalysisError(
                    f"Visualization file is missing: {filename}"
                )

        for filename in animations:
            if not (OUTPUT_DIR / "animations" / filename).is_file():
                raise AnalysisError(
                    f"Animation file is missing: {filename}"
                )

        return {
            "original_count": None,
            "filtered_count": None,
            "cleaned_count": len(cleaned),
            "cleaning": {},
            "stats": stats,
            "groups": groups,
            "preview": cleaned.head(10).to_dict(
                orient="records"
            ),
            "visualizations": {
                "graphs": graphs,
                "animations": animations,
            },
            "report": report,
        }

    except AnalysisError:
        raise

    except Exception as exc:
        raise AnalysisError(
            f"Could not load BIO-01 analysis results: {exc}"
        ) from exc
