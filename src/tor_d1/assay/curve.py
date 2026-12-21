"""
curve.py: Data loading and physical validation for crude oil True Boiling Point (TBP) curve.

The Bonny Light assay reports, at 27 temperatures between 80 and 580 degrees celsius, how much
of the crude has distilled off on a cumulative weight and volume basis. 

SOURCE: https://trading.totalenergies.com/wp-content/uploads/2025/11/BONNY-LIGHT.pdf
"""
from typing import Dict
from pathlib import Path

import numpy as np
import pandas as pd

from tor_d1.paths import DATASET_DIR


class TBPCurve:
    """
    Temperatures are in degrees C and recoveries in percent of the crude. The recoveries
    must be strictly increasing. 
    """

    def __init__(self, temperature, weight_recovery, volume_recovery):
        self._t = temperature
        self._v = volume_recovery
        self._w = weight_recovery

    @classmethod    
    def from_assay(cls, dataset_dir: Path = DATASET_DIR) -> "TBPCurve":
        """ Build the curve from the Bonny Light table."""
        curve = pd.read_parquet(Path(dataset_dir) / "03_tbp_distillation.parquet")
        return cls(
                curve["Temperature_C"],
                curve["Yield_wt_percent"],
                curve["Yield_vol_percent"]
        )

    def _check_recovery(self, name: str, values: np.ndarray, tolerance: float) -> None:
        """A cumulative recovery lies in [0, 100] % and never decrease with temperature."""
        if np.any(values < -tolerance) or np.any(values > 100 + tolerance):
            raise ValueError(f"{name} recovery must lie between 0 and 100%")
        if np.any(np.diff(values) < -tolerance):
            raise ValueError(f"{name} recovery must be non-decreasing with temperature.")

    def validate_tbp_data(self, tolerance: float = 1e-10)-> Dict:
        """
        Validate the True Boiling Point (TBP) curve.

        Checks:
        1. The inputs are one-dimensional, of equal length, and finite.
        2. Temperatures are strictly increasing.
        3. Cumulative weight_recovery lies in [0, 100] % and is non-decreasing.
        4. Cumulative volume recovery lies in [0, 100] % and is non-decreasing.
        """
        T = np.asarray(self._t, dtype=float)
        W = np.asarray(self._w, dtype=float)
        V = np.asarray(self._v, dtype=float)
        if not (T.ndim == W.ndim == V.ndim == 1):
            raise ValueError("All inputs must be one-dimensional.")
        if not (len(T) == len(W) == len(V)):
            raise ValueError("Input arrays must have equal lengths.")
        if not (np.all(np.isfinite(T)) and np.all(np.isfinite(W)) and np.all(np.isfinite(V))):
            raise ValueError("Dataset contains NaN or infinite values")
        if np.any(np.diff(T) <= 0):
            raise ValueError("Temperatures must be strictly increasing.")
        self._check_recovery("Weight", W, tolerance)
        self._check_recovery("Volume", V, tolerance)
    
        return { 
                "temperature": T,
                "weight_recovery": W,
                "volume_recovery": V,
                "observations": len(T),
                "temperature_range": (float(T[0]), float(T[-1]))
             }
    
