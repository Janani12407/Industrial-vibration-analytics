import numpy as np

def detect_anomalies(values, z_threshold=3):
    mean = np.mean(values)
    std = np.std(values)

    anomalies = []
    for i, v in enumerate(values):
        if std == 0:
            continue
        z = abs((v - mean) / std)
        if z > z_threshold:
            anomalies.append({
                "index": i,
                "value": v,
                "z_score": round(z, 2),
                "severity": "Critical" if z > 4 else "Warning"
            })

    return anomalies

def failure_metrics(anomalies, total_points):
    count = len(anomalies)
    return {
        "anomaly_count": count,
        "failure_rate": round(count / total_points, 4) if total_points else 0,
        "mtbf": round(total_points / count, 2) if count else None
    }
