# config.py
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR.parent / "datasets"

ALLOWED_EXTENSIONS = {".xlsx"}
