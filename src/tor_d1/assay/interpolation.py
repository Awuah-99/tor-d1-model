"""
Monotone (PCHIP) interpolation of the cumulative True Boiling Point (TBP) curve.

The assay reports, at 27 temperatures between 80 and 580 degrees C, how much of the
crude has distilled off. Call that cumulative recovery F(T), in percent of the crude,
on a volume or weight basis. A distillation cut [a, b] is the material that boils
between a and b, so its

* yield is                          F(b) - F(a),
* mean boiling point is             the average of T over the cut, weighted by dF,
* p-percent point is                the temperature T_p at which p percent of the cut
                                    boiled off: F(T_p) = F(a) + p/100 * (F(b) - F(a)).

F is a Piecewise Cubic Hermite Interpolating Polynomial (PCHIP). It passes through
every data point, and it is monotone wherever the data are, so it cannot overshoot
or oscillate between points the way an ordinary cubic spline can. Cut limits outside
the measured range are rejected; the curve is never extrapolated.
"""
from __future__ import annotations

from pathlib import Path
from typing import Literal

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from tor_d1.assay.curve import load_tbp_curve, validate_tbp_data
from tor_d1.paths import DATASET_DIR

Basis = Literal["vol", "wt"]

class TBPCurve:
    """
    The cumulative TBP curve F(T) as a PCHIP interpolant, on a volume and a weight basis.

    Temperatures are in degrees C and recoveries in percent of the crude. The recoveries
    must be strictly increasing, so that F can be inverted (find T from a recovery)
    """
    
    def __init__(self, temperature, weight_recovery, volume_recovery):
        validate_tbp_data(temperature, weight_recovery, volume_recovery)
        self._t = np.asarray(temperature, dtype=float)
        data = {"wt": np.asarray(weight_recovery, dtype=float),
                "vol": np.asarray(volume_recovery, dtype=float)}
        for basis, recovery in data.items():
            if np.any(np.diff(recovery)<= 0):
                raise ValueError(f"{basis} recovery must be strictly increasing so the curve can be inverted.")
        
        self._f = {basis: PchipInterpolator(self._t, y) for basis, y in data.items()}
        # Exact antiderivative of each interpolant, used for mean boiling point.
        self._integral = {basis: f.antiderivative() for basis, f in self._f.items()}

    @classmethod
    def from_assay(cls, dataset_dir: Path = DATASET_DIR) -> "TBPCurve":
        """
        Build the curve from the Bonny Light assay tables,
        """
        curve = load_tbp_curve(dataset_dir)
        return cls(curve["Temperature_C"], curve["Yield_wt_percent"], curve["Yield_vol_percent"])

    @property
    def temperature_range(self) -> tuple[float, float]:
        """
        Lowest and highest measured temperature, in degrees C.
        """
        return float(self._t[0]), float(self._t[-1]))

    @property
    def knots(self) -> np.ndarray:
        """
        The measured temperatures, in degrees C.
        """
        return self._t.copy()

    def recovery(self, temperature, basis: Basis = "vol"):
        """
        F(T): percent of the crude distilled off by temperature
        """
        t = np.asarray(temperature, dtype=float)
        low, high = self.temperature_range

