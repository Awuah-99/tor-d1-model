"""
cut_model.py:   properties of a distillation cut [a, b], each with a standard uncertainty.


Properties estimated
---------------------
The module depends on two computed numbers from the interpolated TBP curve: the cut's
mean boiling point T_avg and its 10% point T_10 (tor_d1.assay.interpolation).

density         Watson factor K_W = T_b**(1/3) / SG. K_W of the assay's kerosene, gas oil and
                vacuum cuts rises slowly with T_avg, so it is fitted as a straight line in T_avg;
                density at 15 C follows from K_W, then is moved to the working temperature with 
                a thermal expansion coefficient.

viscosity       ln(viscosity at 50 C) is fitted as a straight line in T_avg, using the kerosene
                and gas oil cuts. The ASTM D341 (Walther) equation, with the slope B averaged over
                the three gas oils, moves it to other temperatures.

flash point     Fitted as a straight line in T_10: the flash point is set by the lightest
                tenth of the cut, as in the API correlation, not by its initial cut point.

heat capacity, Cragoe's correlations from density alone, with their error measured conductivity
against the four commercial fluids in data/raw/commercial_dielectric_fluids.csv.

Uncertainty
-----------
Each fitted line gives the standard error of a new prediction,
s * sqrt(1 + 1/n + (x - mean(x))**2 / Sxx), which grows away from the calibration data.
Student's t with `dof` degrees of freedom is the right distribution for it, because n is
small. Heat capacity and conductivity carry the root-mean-squre error against the commercial
fluids.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from pathlib import Path
from pprint import pprint

import numpy as np
import pandas as pd

from tor_d1.paths import DATASET_DIR, RAW_DATA_DIR
from tor_d1.assay.interpolation import PCHIP
from tor_d1.properties import correlations as corr

COMMERCIAL_CSV = RAW_DATA_DIR / "commercial_dielectric_fluids.csv"

# cuts with a density and a K_W
DENSITY_CUTS = ("KEROSENE", "GASOIL", "VACUUM DISTILLATE")
VISCOSITY_CUTS = ("KEROSENE", "GASOIL")
FLASH_CUTS = ("KEROSENE", "GASOIL")

# temperature at the recorded viscosities
VISCOSITY_ANCHOR_C = 50.0

# second reported temperature (gas oils)
VISCOSITY_SLOPE_ANCHOR = 100.0

@dataclass(frozen=True)
class Estimate:
    """A value, one standard uncertainty and the degrees of freedom behind it."""
    value: float
    std: float
    dof: Optional[int] = None

    @property
    def relative_std(self) -> float:
        return self.std / abs(self.value)

@dataclass(frozen=True)
class LineFit:
    """Least-squares line y = intercept + slope * x."""
    slope: float
    intercept: float
    s: float             # residual standard deviation, n - 2 in the denominator
    n: int
    x_mean: float
    sxx: float

    @classmethod
    def fit(cls, x: np.ndarray, y: np.ndarray) -> "LineFit":
        pass
    
    def predict(self, x: float) -> Estimate:
        pass

@dataclass(frozen=True)
class CutProperties:
    """Estimated properties of the cut [a, b] at temperature_c."""
    a: float
    b: float
    temperature_c: float
    yield_vol: float                # % of crude
    flash_point: Estimate           # C
    density: Estimate               # kg/m3, at temperature_c
    viscosity: Estimate             # mm2/s, at temperature_c
    specific_heat: Estimate         # kJ/(kg K)
    thermal_conductivity: Estimate  # W/(m K)
    expansion: Estimated            # 1/K


@dataclass(frozen=True)
class CutModel:
    def __init__(self, curve: PCHIP, cuts: pd.DataFrame):
        self.curve =  curve
        self.cuts  = cuts

    @classmethod
    def from_assay(cls, dataset_dir: Path = DATASET_DIR) -> "CutModel":
        curve = PCHIP.from_curve(dataset_dir)
        low, high = curve.t_range
        table = pd.read_parquet(Path(dataset_dir / "04_tbp_cuts.parquet"))
        inside = table.Tmax_C.notna() & (table.Tmin_C >= low) & (table.Tmax_C <= high)]
        return cls(curve, table[inside].reset_index(drop=True))

    def yield_validation(self) -> pd.DataFrame: 
        rows = []
        for r in self.cuts.itertuples():
            for basis, reported in (("vol", r.Yield_vol_percent), ("wt", r.Yield_wt_percent)):
                value = self.curve.yield_cut(r.Tmin_C, r.Tmax_C, basis)
                rows.append(dict(cut=r.Cut, range_c=r.Range_C, basis=basis, reported=reported,
                             interpolated=value, error_pp=value - reported))
        return pd.DataFrame(rows)

    def fit_flash_point(self, cuts: pd.DataFrame) -> LineFit:
        

        pass
    
    def fit_watson_k(self, cuts: pd.DataFrame) -> LineFit:
        pass

    def fit_viscosity(self, cuts: pd.DataFrame) -> LineFit:
        pass

    def walther_b(self, cuts: pd.DataFrame) -> Estimate:
        pass 

    def commercial_errors(self) -> tuple[float, float]:
        """
        Relative errors of Cragoe heat capacity and conductivity against the four commercial
        fluids (40 C).
        """
        fluids = pd.read_csv(COMMERCIAL_CSV)
        fluids["density_at_15_C"] = corr.density_15_from_density_at(fluids["density_kg_m3"],
                                40.0, expansion_rate_1_k)
        fluids["cp_est"] = corr.cragoe_specific_heat(fluids["density_at_15_C"], 40.0)
        fluids["k_est"] = corr.cragoe_thermal_conductivity(fluids["density_at_15_C"], 40.0)
        fluids["cp_err_%"] = 100 * (fluids.cp_est / fluids.specific_heat_kj_kg_k - 1)
        fluids["k_err_%"] = 100 * (fluids.k_est / fluids.thermal_conductivity_w_m_k - 1)
        # TODO: RMSPE %, AAPE %, Parity plot +/- 5%&10% lines, percentage deviation


    def predict(self, a: float, b: float, temperature_c: float) -> CutProperties:


    def property_validation(self) -> pd.DataFrame:
        """
        Estimated density, viscosity and flash point of every reported cut against its
        reported value, in-sample and leave-one-out.
        """
        pass
        
if __name__ == "__main__":
