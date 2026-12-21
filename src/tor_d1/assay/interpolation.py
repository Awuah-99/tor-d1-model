"""
interpolation.py: Piecewise Cubic Hermite Interpolating Polynomial (PCHIP) of the Bonny Light
cumulative True Boiling Point (TBP) curve.

A cumulative recovery F(T), in percent of the crude, on a volume or weight basis.
A distillation cut [a, b] is the material that boils between a and b, so its

* yield is                          F(b) - F(a),
* mean boiling point is             the average of T over the cut, weighted by dF,
* p-percent point is                the temperature T_p at which p percent of the cut
                                    boiled off: F(T_p) = F(a) + p/100 * (F(b) - F(a)).

 Cut limits outside the measured range are rejected; the curve is never extrapolated.
"""
from __future__ import annotations

from pathlib import Path
from typing import Literal

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from tor_d1.assay.curve import TBPCurve 

Basis = Literal["vol", "wt"]

class PCHIP:
    """
    The cumulative TBP curve F(T) as a PCHIP interpolant, on a volume and a weight basis.

    The recoveries must be strictly monotone, so that F can be inverted (find T from a recovery)
    """
    
    def __init__(self, temperature, weight_recovery, volume_recovery,
                 temperature_range, observations): 
        self._t = temperature 
        self.t_range = temperature_range
        self.obs = observations
        data = {"wt": weight_recovery, "v": volume_recovery}
        self._f = {basis: PchipInterpolator(self._t, y) for basis, y in data.items()}
        # Exact antiderivative of each interpolant, used for mean boiling point.
        self._integral = {basis: f.antiderivative() for basis, f in self._f.items()}

    @classmethod
    def from_assay(cls):
        """
        Build the curve from the Bonny Light assay tables
        """
        tbp_curve = TBPCurve()
        summary = tbp_curve.validate_tbp_data()
        return cls(summary["temperature"], summary["weight_recovery"], summary["volume_recovery"],
                   summary["temperature_range"], summary["observations"])
   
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
       
