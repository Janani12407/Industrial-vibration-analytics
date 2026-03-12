import pandas as pd
from pathlib import Path

DATASET_DIR = Path("datasets")

def list_datasets():
    return [f.name for f in DATASET_DIR.glob("*.xlsx")]

def load_dataset(dataset_name: str):
    file_path = DATASET_DIR / dataset_name
    if not file_path.exists():
        return None

    df = pd.read_excel(file_path)

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower()

    if "timestamp" not in df.columns or "vibration value" not in df.columns:
        raise ValueError(f"Expected columns not found. Found: {list(df.columns)}")

    df = df[["timestamp", "vibration value"]].dropna()
    df.columns = ["time", "vibration"]

    return df


