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

heat capacity, Cragoe's correlations from density alone, with their accuracy Cragoe states
conductivity for them (5 % and 10 %).

The commercial fluids in data/raw/commercial_dielectric_fluids.csv are a benchmark:
they set no value and no uncertainty.

Uncertainty
-----------
Each fitted line gives the standard error of a new prediction,
s * sqrt(1 + 1/n + (x - mean(x))**2 / Sxx), which grows away from the calibration data.
Student's t with `dof` degrees of freedom is the right distribution for it, because n is
small. Heat capacity and conductivity carry fixed, assumed uncertainties.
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

#assumed: the gap between NBS C410 and API 11.1 for gas oils.
EXPANSION_RELATIVE_STD = 0.10

# accuracy stated by Cragoe (NBS Misc. Publ. 97, 1929), used as one standard uncertainty
CP_RELATIVE_STD = 0.05
K_RELATIVE_STD = 0.10

# temperature of the commercial fluid values
COMPARISON_TEMPERATURE_C = 40.0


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
    s: float            
    n: int
    x_mean: float
    sxx: float

    @classmethod
    def fit(cls, x: np.ndarray, y: np.ndarray) -> "LineFit":
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        n = x.size
        if n < 3:
            raise ValueError("need at least 3 points to estimate the error")
        slope, intercept = np.polyfit(x, y, 1)
        residual = y - (intercept + slope * x)
        s = np.sqrt(np.sum(residual**2) / (n - 2))
        x_mean = x.mean()
        sxx = np.sum((x - x_mean)**2)
        return cls(slope, intercept, s, n, x_mean, sxx)
        
    
    def predict(self, x: float) -> Estimate:
        value = self.intercept + self.slope * x
        std = self.s * np.sqrt(1 + 1/self.n + (x - self.x_mean)**2 / self.sxx)
        return Estimate(value, std, self.n - 2)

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
    expansion: Estimate            # 1/K

class CutModel:
    def __init__(self, curve: PCHIP, cuts: pd.DataFrame):
        self.curve =  curve
        self.cuts  = cuts

    @classmethod
    def from_assay(cls, dataset_dir: Path = DATASET_DIR) -> "CutModel":
        curve = PCHIP.from_curve(dataset_dir)
        low, high = curve.t_range
        table = pd.read_parquet(Path(dataset_dir) / "04_tbp_cuts.parquet")
        inside = table.Tmax_C.notna() & (table.Tmin_C >= low) & (table.Tmax_C <= high)
        return cls(curve, table[inside].reset_index(drop=True))

    def yield_validation(self) -> pd.DataFrame: 
        rows = []
        for r in self.cuts.itertuples():
            for basis, reported in (("vol", r.Yield_vol_percent), ("wt", r.Yield_wt_percent)):
                value = self.curve.yield_cut(r.Tmin_C, r.Tmax_C, basis)
                rows.append(dict(cut=r.Cut, range_c=r.Range_C, basis=basis, reported=reported,
                             interpolated=value, error_pp=value - reported))
        return pd.DataFrame(rows)

    def fit_flash_point(self, cuts: Optional[pd.DataFrame] = None) -> LineFit:
        cuts = self.cuts if cuts is None else cuts
        rows = []
        for _, r in cuts.iterrows():
            if r.Cut not in FLASH_CUTS:
                continue
            t10 = float(self.curve.t_at(r.Tmin_C, r.Tmax_C, 10))
            fp = float(r.Flash_Point)
            rows.append((t10, fp))
        return LineFit.fit(*zip(*rows))
    
    def fit_watson_k(self, cuts: Optional[pd.DataFrame] = None) -> LineFit:
        cuts = self.cuts if cuts is None else cuts
        rows = []
        for _, r in cuts.iterrows():
            if r.Cut not in DENSITY_CUTS:
                continue
            tm = float(self.curve.t_avg(r.Tmin_C, r.Tmax_C))
            k_ = float(corr.watson_k(tm, r.Density))
            rows.append((tm, k_))
        return LineFit.fit(*zip(*rows))

    def fit_viscosity(self, cuts: Optional[pd.DataFrame] = None) -> LineFit:
        cuts = self.cuts if cuts is None else cuts
        rows = []
        for _, r in cuts.iterrows():
            if r.Cut not in VISCOSITY_CUTS:
                continue
            tm = float(self.curve.t_avg(r.Tmin_C, r.Tmax_C))
            vis = np.log(float(r.Visc_50C))
            rows.append((tm, vis))
        return LineFit.fit(*zip(*rows))

    def walther_b(self) -> Estimate:
        g = self.cuts[self.cuts.Cut == "GASOIL"]
        b = np.array([corr.walther_slope(r.Visc_50C, VISCOSITY_ANCHOR_C,
                                         r.Visc_100C, VISCOSITY_SLOPE_ANCHOR)
                      for r in g.itertuples()])
        return Estimate(b.mean(), b.std(ddof=1) * np.sqrt(1 + 1/b.size), b.size - 1)
        


   
    def predict(self, a: float, b: float, temperature_c: float) -> CutProperties:
        yield_vol = self.curve.yield_cut(a, b, "vol")
        t_avg = self.curve.t_avg(a, b)
        t10 = self.curve.t_at(a, b, 10)

        flash = self.fit_flash_point().predict(t10)

        # density: K_W -> density at 15 C -> density at temperature_c
        k_w = self.fit_watson_k().predict(t_avg)
        rho_15 = float(corr.density_from_watson_k(t_avg, k_w.value))
        alpha = corr.expansion_coefficient(rho_15)
        rho = float(corr.density_at_temperature(rho_15, temperature_c, alpha))
        density = Estimate(rho, rho * k_w.relative_std, k_w.dof)

        # viscosity: ln(nu at 50 C), then Walther to temperature_c
        ln_nu = self.fit_viscosity().predict(t_avg)
        slope = self.walther_b()

        def nu_at(ln_nu_50: float, slope_b: float) -> float:
            return corr.walther_viscosity(np.exp(ln_nu_50), VISCOSITY_ANCHOR_C,
                                          temperature_c, slope_b )

        nu = nu_at(ln_nu.value, slope.value)
        from_fit = nu_at(ln_nu.value + ln_nu.std, slope.value) - nu
        from_slope = nu_at(ln_nu.value, slope.value + slope.std) - nu
        dof = ln_nu.dof if temperature_c == VISCOSITY_ANCHOR_C else min(ln_nu.dof, slope.dof)
        viscosity = Estimate(nu, float(np.hypot(from_fit, from_slope)), dof)

        # heat capacity and conductivity
        cp = float(corr.cragoe_specific_heat(rho_15, temperature_c))
        k = float(corr.cragoe_thermal_conductivity(rho_15, temperature_c))

        return CutProperties(
                a=a, b=b, temperature_c=temperature_c, yield_vol=yield_vol,
                flash_point=flash, density=density, viscosity=viscosity,
                specific_heat=Estimate(cp, cp * CP_RELATIVE_STD),
                thermal_conductivity=Estimate(k, k * K_RELATIVE_STD),
                expansion=Estimate(alpha, alpha * EXPANSION_RELATIVE_STD),
             )
        
    def compare_with_commercial(self, a:float, b:float) -> pd.DataFrame:
        """
        The cut beside the commercial fluids, all at 40 C. cooling_index is the laminar
        natural convection heat transfer relative to BioLife 4 at the same geometry and
        temperature difference: (k**3 * rho * cp * beta / nu) ** (1/4).
        """
        cut = self.predict(a, b, COMPARISON_TEMPERATURE_C)
        row = {
            "flash_point_c": cut.flash_point.value,
            "kinematic_viscosity_mm2_s": cut.viscosity.value,
            "density_kg_m3": cut.density.value,
            "specific_heat_kj_kg_k": cut.specific_heat.value,
            "thermal_conductivity_w_m_k": cut.thermal_conductivity.value,
            "expansion_rate_1_k": cut.expansion.value,
        }
        table = pd.read_csv(COMMERCIAL_CSV).set_index("name")[list(row)].astype(float)
        table.loc[f"cut {a:g}-{b:g}"] = pd.Series(row)
 
        h = (table.thermal_conductivity_w_m_k**3 * table.density_kg_m3
             * table.specific_heat_kj_kg_k * table.expansion_rate_1_k
             / table.kinematic_viscosity_mm2_s) ** 0.25
        table["cooling_index"] = h / h["BioLife 4"]
        return table
        

    def property_validation(self) -> pd.DataFrame:
        """
        Estimated density, viscosity and flash point of every reported cut against its
        reported value, in-sample and leave-one-out.
        """
        # property: (reported column, fit method, cuts in the fit, x of a cut, line -> property)
        def t_avg(r):
            return self.curve.t_avg(r.Tmin_C, r.Tmax_C)

        def t10(r):
            return self.curve.t_at(r.Tmin_C, r.Tmax_C, 10)
        
        specs = {
            "density": ("Density", self.fit_watson_k, DENSITY_CUTS, t_avg,
                        lambda x, y: float(corr.density_from_watson_k(x, y))),
            "viscosity": ("Visc_50C", self.fit_viscosity, VISCOSITY_CUTS, t_avg,
                          lambda x, y: float(np.exp(y))),
            "flash_point": ("Flash_Point", self.fit_flash_point, FLASH_CUTS, t10,
                            lambda x, y: float(y)),
        }
        rows = []
        for name, (column, fit, names, x_of, convert) in specs.items():
            full = fit()
            for i, r in self.cuts[self.cuts[column].notna()].iterrows():
                x = x_of(r)
                reported = float(r[column])
                in_fit = r.Cut in names
                in_sample = convert(x, full.predict(x).value)
                # a cut outside the fit is already left out
                held_out = fit(self.cuts.drop(index=i)) if in_fit else full
                loo = convert(x, held_out.predict(x).value)
                rows.append(dict(
                    property=name, cut=r.Cut, range_c=r.Range_C, in_fit=in_fit,
                    reported=reported, in_sample=in_sample, leave_one_out=loo,
                    in_sample_err_pct=100 * (in_sample / reported - 1),
                    loo_err_pct=100 * (loo / reported - 1)))
        return pd.DataFrame(rows)
    
        
if __name__ == "__main__":
    model = CutModel.from_assay()
    pprint(model.predict(280.0, 340.0, 40.0))
    
    comparison = model.compare_with_commercial(280.0, 340.0)
    print(comparison.T.to_string(float_format="{:.4g}".format))
 
    table = model.property_validation()
    print(table.round(2).to_string(index=False))
 
    rmse = table[table.in_fit].groupby("property")[["in_sample_err_pct", "loo_err_pct"]].agg(
        lambda e: np.sqrt(np.mean(e**2)))
    print(rmse.round(2))
  
