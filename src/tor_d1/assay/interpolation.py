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
from typing import Literal

import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from tor_d1.paths import DATASET_DIR, FIGURES_DIR
from tor_d1.assay.curve import TBPCurve 

Basis = Literal["vol", "wt"]

class PCHIP:
    """
    The cumulative TBP curve F(T) as a PCHIP interpolant, on a volume and a weight basis.
    The recoveries must be strictly monotone, so that F can be inverted.
    """
    
    def __init__(self, temperature: np.ndarray, weight_recovery: np. ndarray,
                 volume_recovery: np.ndarray, temperature_range: tuple,
                 observations: int): 
        self._t = np.asarray(temperature, dtype=float) 
        self.t_range = temperature_range
        self.obs = observations
        self.data = {"wt":np.asarray(weight_recovery), "vol": np.asarray(volume_recovery)}

        # Create PCHIP interpolants for both weight and volume
        self._f = {basis: PchipInterpolator(self._t, y) for basis, y in self.data.items()}

        # Exact antiderivative of each interpolant, used for mean boiling point.
        self._integral = {basis: f.antiderivative() for basis, f in self._f.items()}

    @classmethod
    def from_curve(cls, dataset_dir: str | None = None) -> "PCHIP":
        """Build the curve from the validated Bonny Light assay tables"""
        tbp_curve = TBPCurve.from_assay(dataset_dir or DATASET_DIR)
        summary = tbp_curve.validate_tbp_data()

        return cls(
                temperature=summary["temperature"],
                weight_recovery=summary["weight_recovery"],
                volume_recovery=summary["volume_recovery"],
                temperature_range=summary["temperature_range"],
                observations=summary["observations"]
            )
    
    def t_avg(self, a: float, b: float, basis: Basis = "vol") -> float:
        """Calculate the mean-boiling point for a cut."""
        if a < self.t_range[0] or b > self.t_range[1] or a >= b:
            raise ValueError(
                    f"Cut limits [{a}, {b}] are outside the measured temperature range."
                    f"{self.t_range}. Extrapolation is not allowed."
                  )
        F = self._f[basis]
        I = self._integral[basis]
        denom = F(b) - F(a)
        if denom <= 0:
            raise ValueError("Zero or negative yield")
        return float((b*F(b) - a*F(a) - (I(b) - I(a))) / denom)
    
    def t_at(self, a: float, b: float, p: float, basis: Basis = "vol") -> float:
        """Temperature at which p % of the cut [a,b] has boiled off."""
        Fa = self._f[basis](a)
        Fb = self._f[basis](b)
        target = Fa + (p/100.0) * (Fb - Fa)
        return brentq(lambda t: self._f[basis](t) - target, a, b)


    def yield_cut(self, a: float, b: float, basis: Basis = "vol") -> float:
        """
        Compute the yield of a distillation cut [a, b] as F(b) - F(a).
        Rejects inputs outside the measured range to prevent extrapolation.
        """
        if a < self.t_range[0] or b > self.t_range[1]:
            raise ValueError(
                    f"Cut limits [{a}, {b}] are outside the measured temperature range."
                    f"{self.t_range}. Extrapolation is not allowed."
                )
        if a >= b:
            f_b = self._f[basis](a)
            f_a = self._f[basis](b)
        else:
            f_b = self._f[basis](b)
            f_a = self._f[basis](a)
        return float(f_b - f_a)

    def curve_estimate_plot(self) -> None:
        """Visualize the smooth interpolant against raw assay data."""
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)
        xx = np.linspace(self.t_range[0], self.t_range[1], 2001)

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.scatter(self._t, self.data["vol"], color="red", label="Raw assay data")
        ax.plot(xx, self._f["vol"](xx), color="black", label="PCHIP interpolation")

        ax.legend()
        ax.set_xlabel("Temperature (°C)")
        ax.set_ylabel("Cumulative Volume Yield (%)")
        ax.set_title("Bonny Light TBP Curve (Volume Basis)")

        plt.savefig(FIGURES_DIR / "pchip_curve.png", dpi=300, bbox_inches="tight")
        plt.close(fig)

if __name__ == "__main__":
    print("Loading and Interpolating assay data....")
    model = PCHIP.from_curve()

    print(f"Temperature range: {model.t_range[0]}°C to {model.t_range[1]}°C")
    print(f"Observations: {model.obs}")

    print(f"Yield for 80 C to 150 C:  {model.yield_cut(80.0, 150.0)} %")

    model.curve_estimate_plot()
    print("Plot saved to figures/pchip_curve.png")
       
