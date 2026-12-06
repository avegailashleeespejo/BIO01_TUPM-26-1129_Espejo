
# BIO-01 Engineering Data Analytics Web Application

## Important status
This is a clean starter implementation for BIO-01 (Heart Rate Recovery). It is not ready for final research submission until an instructor-approved real dataset is added, its column mapping and filter are verified, and the resulting analysis is checked against the research question.

## Requirements
- Python 3.10+
- VS Code
- A real, instructor-approved dataset with documented heart-rate recovery observations

## Setup on Windows
1. Open this folder in VS Code.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Create `.env` in the project root:
   ```text
   SECRET_KEY=replace-with-a-long-random-secret
   ```
5. Put your approved CSV at `data/original/bio01_dataset.csv`.
6. Inspect the CSV headers and actual activity/recovery labels.
7. Update `COLUMN_MAP`, `RECOVERY_ACTIVITY_VALUE`, and `REQUIRE_RECOVERY_MARKER` in `config.py`.
8. Run:
   ```bash
   python app.py
   ```
9. Open http://127.0.0.1:5000 and create an account.

## Dataset configuration
The pipeline uses canonical internal fields:
- participant
- timestamp
- heart_rate
- activity
- recovery_time
- recovery_marker

Map each canonical field to the exact source CSV column in `config.py`. If the source does not contain valid recovery markers or recovery-time information, do not invent them. Find a suitable dataset or obtain instructor approval for a justified method.

The default filter retains rows whose activity value equals `recovery` (case-insensitive). Change this to the exact documented label in your data. The filter is a placeholder until verified.

## Outputs
The pipeline creates:
- `data/processed/cleaned_bio01.csv`
- `outputs/static/` (three PNG graphs)
- `outputs/animations/` (two self-contained Plotly HTML animations)
- `outputs/tables/` (CSV statistics and JSON cleaning summary)

## Statistical conventions
Standard deviation and variance are sample statistics (ddof=1). Outliers are flagged with the 1.5 × IQR rule; flagged observations are not automatically removed. Correlation is Pearson correlation and is reported only when both variables vary.

## Security
Passwords are hashed. Flask-WTF CSRF protection is enabled. Research dashboard and output routes require login. Keep `.env`, the SQLite database, and the virtual environment out of GitHub. Use a production WSGI server and disable debug mode before deployment.

## Research limitations
This application is for academic analysis, not diagnosis or clinical decision-making. Association does not establish causation. Validate the dataset, sampling intervals, participant labels, units, and event markers before interpreting results.
