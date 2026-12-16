from typing import Dict
from pathlib import Path

import numpy as np
import pandas as pd

DATASET_DIR = (Path(__file__).resolve().parents[2]
               / "data" / "processed" / "bonny_light_assay_parquet")

def load_tbp_curve(dataset_dir: Path = DATASET_DIR) -> pd.DataFrame:
    """Read the Cumulative IBP curve (temperature, weight % and vollume % recovered). """
    return pd.read_parquet(Path(dataset_dir) / "03_tbp_distillation.parquet")

def _check_recovery(name: str, values: np.ndarray, tolerance: float) -> None:
    """A cumulative recovery lies in [0, 100] % and never decrease with temperature."""
    if np.any(values < -tolerance) or np.any(values > 100 + tolerance):
        raise ValueError(f"{name} recovery must lie between 0 and 100%")
    if np.any(np.diff(values) < -tolerance):
        raise ValueError(f"{name} recovery must be non-decreasing with temperature.")

def validate_tbp_data(temperature, weight_recovery, volume_recovery,
                      tolerance: float = 1e-10)-> Dict:
    """
    Validate the True Boiling Point (TBP) curve.

    Checks:
    1. The inputs are one-dimensional, of equal length, and finite.
    2. Temperatures are strictly increasing.
    3. Cumulative weight_recovery lies in [0, 100] % and is non-decreasing.
    4. Cumulative volume recovery lies in [0, 100] % and is non-decreasing.
    """
    T = np.asarray(temperature, dtype=float)
    W = np.asarray(weight_recovery, dtype=float)
    V = np.asarray(volume_recovery, dtype=float)

    if not (T.ndim == W.ndim == V.ndim == 1):
        raise ValueError("All inputs must be one-dimensional.")
    if not (len(T) == len(W) == len(V)):
        raise ValueError("Input arrays must have equal lengths.")
    if not (np.all(np.isfinite(T)) and np.all(np.isfinite(W)) and np.all(np.isfinite(V))):
        raise ValueError("Dataset contains NaN or infinite values")
    if np.any(np.diff(T) <= 0):
        raise ValueError("Temperatures must be strictly increasing.")
    _check_recovery("Weight", W, tolerance)
    _check_recovery("Volume", V, tolerance)
    
    return {
            "valid": True,
            "observations": len(T),
            "temperature_range": (float(T[0]), float(T[-1])),
            "weight_monotone": True,
            "volume_monotone": True,
            }

if __name__ == "__main__":
    curve = load_tbp_curve()
    print(validate_tbp_data(curve["Temperature_C"],
                            curve["Yield_wt_percent"],
                            curve["Yield_vol_percent"]))

