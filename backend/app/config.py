import os
from pathlib import Path

# Base directory of the project (SIH25159-Phishing-URL-Detection)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = BASE_DIR / "backend"
APP_DIR = BACKEND_DIR / "app"
MODELS_DIR = BACKEND_DIR / "models"
DATASETS_DIR = BASE_DIR / "datasets"

# Ensure critical directories exist
MODELS_DIR.mkdir(parents=True, exist_ok=True)
DATASETS_DIR.mkdir(parents=True, exist_ok=True)

# Database Configuration (Local SQLite for offline, local-first requirement)
DATABASE_URL = f"sqlite:///{BACKEND_DIR}/scan_history.db"

# ML Model File Paths
MODEL_PATH = MODELS_DIR / "phishing_model.pkl"
FEATURE_NAMES_PATH = MODELS_DIR / "feature_names.json"
METRICS_PATH = MODELS_DIR / "model_metrics.json"

# App Metadata
PROJECT_NAME = "SIH25159 Phishing URL Detection API"
VERSION = "1.0.0"