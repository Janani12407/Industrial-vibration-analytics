import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis

def compute_features(df: pd.DataFrame) -> dict:
    if len(df) < 10:
        return None
    
    v = df["Vibration Value"].to_numpy()          # faster than series ops
    v_abs = np.abs(v)
    
    mean_abs = np.mean(v_abs)
    rms = np.sqrt(np.mean(v**2)) if len(v) > 0 else 0
    peak = np.max(v_abs) if len(v_abs) > 0 else 0
    
    features = {
        "Count": len(v),
        "Mean": np.mean(v),
        "Std": np.std(v),
        "RMS": rms,
        "Peak": peak,
        "Peak_to_Peak": np.ptp(v),
        "Crest Factor": peak / rms if rms > 1e-6 else 0,
        "Kurtosis": kurtosis(v, fisher=True),      # >3 = spikier than normal
        "Skewness": skew(v),
        "Shape Factor": rms / mean_abs if mean_abs > 0 else 0,
        "Impulse Factor": peak / mean_abs if mean_abs > 0 else 0,
    }
    
    # Optional: simple linear trend slope
    if len(v) > 20:
        x = np.arange(len(v))
        slope, _ = np.polyfit(x, v, 1)
        features["Trend Slope"] = slope
    
    return features