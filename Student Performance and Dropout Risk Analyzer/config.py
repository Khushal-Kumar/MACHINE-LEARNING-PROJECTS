"""Application settings for local development."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = Path(os.environ.get("STUDENT_DATASET", BASE_DIR / "data" / "student_dataset.csv"))
MODEL_PATH = BASE_DIR / "ml" / "saved_model.joblib"
DB_PATH = Path(os.environ.get("STUDENT_DB", BASE_DIR / "instance" / "application.db"))
SECRET_KEY = os.environ.get("SECRET_KEY", "local-development-key-change-before-deployment")
# These defaults were checked against the supplied Kaggle CSV. Override via env
# when using a different dataset schema.
TARGET_COLUMN = os.environ.get("TARGET_COLUMN", "dropout")
STUDENT_ID_COLUMN = os.environ.get("STUDENT_ID_COLUMN", "person_id")
HIGH_RISK_LABEL = os.environ.get("HIGH_RISK_LABEL", "1")
LOW_RISK_LABEL = os.environ.get("LOW_RISK_LABEL", "0")

# Student-facing variable allowlist for this dataset. `dropout` stays as the
# internal prediction target, but is not part of the student attribute view.
STUDENT_COLUMNS = (
    "person_id", "age", "gender", "nationality", "disability_status",
    "family_income_level", "scholarship_holder", "part_time_job",
    "weekly_work_hours", "course_type", "study_mode", "semester",
    "units_enrolled", "units_passed", "units_failed", "attendance_rate",
    "assignments_submitted_rate", "library_visits_per_month",
    "extracurricular_activities", "missed_deadlines", "stress_level", "sleep_hours",
)
MODEL_FEATURE_COLUMNS = (
    "age", "weekly_work_hours", "course_type", "study_mode", "semester",
    "units_enrolled", "attendance_rate", "assignments_submitted_rate",
    "library_visits_per_month", "extracurricular_activities",
    "missed_deadlines", "stress_level", "sleep_hours",
)
FLAG_COLUMNS = (
    "disability_status", "scholarship_holder", "part_time_job",
    "extracurricular_activities",
)

