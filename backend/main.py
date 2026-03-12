from fastapi import FastAPI, HTTPException
from dataset_manager import list_datasets, load_dataset
from analytics import detect_anomalies, failure_metrics

app = FastAPI(title="Industrial Vibration Analytics API")

@app.get("/datasets")
def get_datasets():
    return list_datasets()

@app.get("/dataset/{dataset_name}")
def get_dataset(dataset_name: str):
    df = load_dataset(dataset_name)
    if df is None:
        raise HTTPException(400, f"Dataset '{dataset_name}' not found")

    vibration = df["vibration"].tolist()
    anomalies = detect_anomalies(vibration)
    metrics = failure_metrics(anomalies, len(vibration))

    return {
        "time": df["time"].astype(str).tolist(),
        "vibration": vibration,
        "anomalies": anomalies,
        "metrics": metrics
    }


