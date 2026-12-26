"""
Published correlations for the physical properties of liquid petroleum fractions.

They are empirical: each is only as accurate as the survey of oils it was fitted to,
Sources
-------
* Watson characterisation factor: K_W = T_b**(1/3) / SG, with T_b the mean boiling point
in degrees Rankine and SG the specific gravity (watson and Nelson, 1933).
* Heat capacity and thermal conductivity: Cragoe, C. S. (1929), "Thermal properties of petroleum products", U.S. Bureau of Standards Miscellaneous Publication 97.
* Viscosity against temperature: ASTM D341, the Walther equation
  log10 log10 Z = A - B log10 T, with Z = nu + 0.7 + exp(-1.47 - 1.84 nu - 0.51 nu**2).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

# Density of water at 60 F (15.56 degrees C), the reference for specific gravity 60/60 F, in kg/m3.
# The assay densities are at 15 degrees C; the 0.04% difference is far below the accuracy of the 
# correlations and is ignored.

WATER_DENSITY = 999.0

_kJ_PER_KG_K_PER_BTU_PER_LB_F = 4.1868
_W_PER_M_K_PER_BTU_IN_PER_H_FT2_F = 0.14422789

def _rankine(temperature_c):
    return (np.asarray(temperature_c, dtype=float) + 273.15) * 1.8

def _fahrenheit(temperature_c):
    return np.asarray(temperature_c, dtype=float) * 1.8 + 32.0

def specific_gravity(density_15: float) -> float:
    """Specific gravity from the density in kg/m3 at 15 degrees C."""
    return density_15 / WATER_DENSITY 

def watson_k(mean_boiling_point_c, density_15):
    """
    Watson characterisation factor K_W of a fraction.
    About 12.5 for a paraffinic oil and about 10 for an aromatic one.
    """
    return _rankine(mean_boiling_point_c) ** (1.0 / 3.0) / (np.asarray(density_15, dtype=float) / WATER_DENSITY)

def desity_from_watson_k(mean_boiling_point_c, k_w):
    """Density in kg/m3 at 15 degrees C from the mean boiling point and K_W."""
    return WATER_DENSITY * _rankine(mean_boiling_point_c) ** (1.0 / 3.0) / np.asarray(k_w, dtype=float)

def density_at_temperature(density_15, temperature_c, expansion_coefficient):
    return np.asarray(density_15, dtype=float) * (1.0 - expansion_coefficient * (np.asarray(
        temperature_c, dtype=float) - 15.0))

def density_15_from_density_at(density, temperature_c, expansion_coefficient):
    return np.asarray(density, dtype=float) / (1.0 - expansion_coefficient * (
        np.asarray(temperature_c, dtype=float) - 15.0))

def cragoe_specific_heat(density_15, temperature_c):
    """
    Specific heat capacity in KJ/(kg K) of a liquid petroleum fraction.
    c = (0.388 + 0.00045 t) / sqrt(SG) in Btu/(ib F), with t in F; converted here.
    """
