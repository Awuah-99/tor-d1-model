"""
cut_model.py:   This module builds a small model from the assay's own cuts and carries an 
                uncertainty with every estimate.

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

from tor_d1.paths import DATASET_DIR
from tor_d1.assay.interpolation import PCHIP
# from tor_d1.properties import correlations as corr
# from tor_d1.properties.commercial_fluids import REFERENCE_TEMPERATURE_C, load_commercial_fluids

# cuts with a density and a K_W
DENSITY_CUTS = ("KEROSENE", "GASOIL", "VACUUM DISTILLATE")

# temperature at the recorded viscosities
VISCOSITY_ANCHOR_C = 50.0
# second reported temperature (gas oils)
VISCOSITY_SLOPE_ANCHOR = 100.0

@dataclass(frozen=True)
class Estimate:
    """
    A value with one standard uncertainty, and the degree of freedom of the
    fit behind it.
    """
    value: float
    std: float
    dof: Optional[int] = None

    @property
    def relative_std(self) -> float:
        return self.std / abs(self.value)

@dataclass(frozen=True)
class CutProperties:
    """
    Estimated properties of the cut [a, b] at `temperature_C`.

    Units: temperatures in C, yields in % of the crude, density kg/m3, viscosity mm2/s,
    flash point C, specific heat KJ/(kg K), thermal conductivity W/(m K), expansion 1/K.
    """
    def __init__(self, curve: PCHIP, cuts: pd.DataFrame):
        self.model =  curve
        self.cuts  = cuts

    def yield_validation(self) -> pd.DataFrame:
        """
        One row per reported cut inside the measured range and per basis (volume, weight):
        reported yield, interpolated yield and the error in percentage points.
        """
        rows = []
        for r in self.cuts.itertuples():
            for basis, reported in (("vol", r.Yield_vol_percent), ("wt", r.Yield_wt_percent)):
                interpolated = self.model.yield_cut(r.Tmin_C, r.Tmax_C, basis)
                rows.append(dict(cut=r.Cut, range_c=r.Range_C, basis=basis, reported=reported,
                             interpolated=interpolated, error_pp=interpolated - reported))

        return pd.DataFrame(rows)

    def property_validation(self) -> pd.DataFrame:
        """
        Estimated density, viscosity and flash point of every reported cut against its
        reported value, in-sample and leave-one-out.
        """
        pass
    def commercial_fluids_validation(self):
        """
        The cragoe heat capacity and conductivity against the four commercial fluids.
        """

    @classmethod
    def from_pchip(cls, dataset_dir: Path = DATASET_DIR) -> "CutProperties":
        model = PCHIP.from_curve()
        low, high = model.t_range[0], model.t_range[1]
        c_ = pd.read_parquet(Path(dataset_dir / "04_tbp_cuts.parquet"))
        cuts = c_[c_.Tmax_C.notna() & (c_.Tmin_C >= low) & (c_.Tmax_C <= high)]
        return cls(curve=model, cuts=cuts)

    _PROPERTIES = {
    "density_15c": ("Density", 15.0, lambda p: p.density.value),
    "viscosity_50c": ("Visc_50C", 50.0, lambda p: p.viscosity.value),
    "viscosity_100c": ("Visc_100C", 100.0, lambda p: p.viscosity.value),
    "flash_point": ("Flash_Point", REFERENCE_TEMPERATURE_C, lambda p: p.flash_point.value),
    }

    _MODEL_CUTS = {"density_15c": ("KEROSENE", "GASOIL", "VACUUM DISTILLATE"),
               "viscosity_50c": ("KEROSENE", "GASOIL"),
               "viscosity_100c": ("GASOIL",),
               "flash_point": ("KEROSENE", "GASOIL")}
        
if __name__ == "__main__":
    properties = CutProperties.from_pchip()
    print(" Validating interpolated yields against reported yields ...")
    results = properties.yield_validation()
    pprint(results)
