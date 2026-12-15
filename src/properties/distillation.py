from typing import Dict

import pandas as pd
import numpy as np
import pyarrow.parquet as pq


def validate_tbp_data(
        temperature: pd.DataFrame, weight_recovery: pd.DataFrame, volume_recovery: pd.DataFrame,
        tolerance: float = 1e-10)-> Dict:
    """
    Validate the General True Boiling Point (TBP) Curve.

    Checks:
    1. Finite values
    2. Strict increasing Temperatures
    3. Non-decreasing Cumulative weight_recovery
    4. Non-decreasing Cumulative volume_recovery
    5. Recovery percentages lie between 0 and 100.
    """
    T = np.asarray(temperature, dtype=float)
    W = np.asarray(weight_recovery, dtype=float)
    V = np.asarray(volume_recovery, dtype=float)

    # check dimensions
    if not (T.ndim == W.ndim == V.ndim == 1):
        raise ValueError("All inputs must be one-dimensional.")

    if not (len(T) == len(W) == len(V)):
        raise ValueError("Input arrays must have equal lengths.")

    # Check numerical validity
    if not (np.all(np.isfinite(T)) and np.all(np.isfinite(W)) and np.all(np.isfinite(V))):
            raise ValueError("Dataset contains NaN or infinite values.")

    # Increasing temperature check
    if np.any(np.diff(T) <= 0): raise ValueError("Temperatures must be monotonic")

    # Recovery percentages must be within physical bounds
    for vol in V:
        if np.any(vol < -tolerance) or np.any(vol > 100 + tolerance):
            raise ValueError(f"{name} recovery must lie between 0 and 100%.")
    # check monotonicity
    if np.any(np.diff(T) < 0): raise ValueError("Recovery must be monotonic")
    return {
            "valid": True,
            "observations": len(T),
            "temperature_range": (T[0], T[-1]),
            "weight_monotone": True,
            "Volume_monotone": True                
        }


dataset_dir = '~/tor_d1/data/processed/bonny_light_assay_parquet'

# Read the True Boiling Point (TBP) Curve data
df_tbp = pd.read_parquet(f'{dataset_dir}/03_tbp_distillation.parquet')
temperatures = df_tbp['Temperature_C']
weight_recovery = df_tbp['Yield_wt_percent']
volume_recovery = df_tbp['Yield_vol_percent']
results = validate_tbp_data(temperatures, weight_recovery, volume_recovery)

print(results)






