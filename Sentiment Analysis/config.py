"""Application configuration."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.getenv("SECRET_KEY", "local-dev-key-change-me")
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "database" / "sentiment.db"))
MODEL_PATH = BASE_DIR / "models" / "saved_model" / "sentiment_pipeline.joblib"
UPLOAD_FOLDER = BASE_DIR / "uploads"
MAX_CONTENT_LENGTH = 8 * 1024 * 1024
MAX_REVIEWS = 5000
