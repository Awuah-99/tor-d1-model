"""
Published correlations for the physical properties of liquid petroleum fractions.

Functions return SI-based units. They are empirical: each is only as accurate as the survey of oils it was fitted to.
Sources
-------
* Watson characterisation factor: K_W = T_b**(1/3) / SG, with T_b the mean boiling point
in degrees Rankine and SG the specific gravity (watson and Nelson, 1933).
* Heat capacity and thermal conductivity: Cragoe, C. S. (1929), "Thermal properties of petroleum products", U.S. Bureau of Standards Miscellaneous Publication 97.
* Viscosity against temperature: ASTM D341, the Walther equation
  log10 log10 Z = A - B log10 T, with Z = nu + 0.7 + exp(-1.47 - 1.84 nu - 0.51 nu**2).

Thermal expansion: NBS abridged volume correction tables (supplement to Circular C410,
1937). The coefficient depends on the API gravity group.

"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

WATER_DENSITY = 999.0

# conversion for specific heat capacity from Btu / lb.F to kJ / Kg.K
_kJ_PER_KG_K_PER_BTU_PER_LB_F = 4.1868

# conversion for thermal conductivity from Btu.in / (h.ft^2.F) to W / (m.K)
_W_PER_M_K_PER_BTU_IN_PER_H_FT2_F = 0.14422789


def _rankine(temperature_c):
    """From degrees celsius to kelvins then to rankine."""
    return (np.asarray(temperature_c, dtype=float) + 273.15) * 1.8

def _fahrenheit(temperature_c):
    """From degrees celsius to fahrenheit."""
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

def density_from_watson_k(mean_boiling_point_c, k_w):
    """Density in kg/m3 at 15 degrees C from the mean boiling point and K_W."""
    return WATER_DENSITY * _rankine(mean_boiling_point_c) ** (1.0 / 3.0) / np.asarray(k_w, dtype=float)

def density_at_temperature(density_15, temperature_c, coefficient=None):
    """
    Density in kg/m3 at temperature_c. Without a measured coefficient (1/K), the NBS
    value for the oil's gravity group is used (scalar density_15 only).
    """
    if coefficient is None:
        coefficient = expansion_coefficient(float(density_15))
    return np.asarray(density_15, dtype=float) * (
            1.0 - coefficient * (np.asarray(temperature_c, dtype=float) - 15.0))

def density_15_from_density_at(density, temperature_c, coefficient):
    return np.asarray(density, dtype=float) / (1.0 - coefficient * (
        np.asarray(temperature_c, dtype=float) - 15.0))

def cragoe_specific_heat(density_15, temperature_c):
    """Specific heat capacity in KJ/(kg K) of a liquid petroleum fraction."""
    sg = specific_gravity(density_15)
    temp = _fahrenheit(temperature_c)
    return ((0.388 + 0.00045*temp) / np.sqrt(sg) * _kJ_PER_KG_K_PER_BTU_PER_LB_F)

def cragoe_thermal_conductivity(density_15, temperature_c):
    """Thermal conductivity in W/m.K of a liquid petroleum fractions"""
    sg = specific_gravity(density_15)
    temp = _fahrenheit(temperature_c)
    return (0.813 / sg) * (1.0 - 0.0003 * (temp - 32.0)) * _W_PER_M_K_PER_BTU_IN_PER_H_FT2_F

def _walther_w(viscosity):
    """log10 log10 Z of ASTM D341, for a kinematic Viscosity in mm2/s."""
    nu = np.asarray(viscosity, dtype=float)
    z = nu + 0.7 + np.exp(-1.47 - 1.84 * nu - 0.51 * nu**2)
    return np.log10(np.log10(z))

def walther_slope(viscosity_1, temperature_1_c, viscosity_2, temperature_2_c):
    """The slope B of the Walther equation through two measured viscosities."""
    x1 = np.log10(np.asarray(temperature_1_c, dtype=float) + 273.15)
    x2 = np.log10(np.asarray(temperature_2_c, dtype=float) + 273.15)
    return (_walther_w(viscosity_1) - _walther_w(viscosity_2)) / (x2 - x1)

def walther_viscosity(viscosity_ref, temperature_ref_c, temperature_c, slope_b):
    """
    Kinematic viscosity in mm2/s at `temperature_c` (scalar), from one reference
    viscosity and the slope B. Valid for results between 0.2 and 1e6 mm2/s.
    """
    a = _walther_w(viscosity_ref) + slope_b * np.log10(temperature_ref_c + 273.15)
    target = a - slope_b * np.log10(temperature_c + 273.15)
    return brentq(lambda nu: _walther_w(nu) - target, 0.2, 1.0e6, xtol=1e-10)

def expansion_coefficient(density_15):
    """NBS C410 supplement (1937) coefficient, 1/K, for groups 0 to 3."""
    api = 141.5 / specific_gravity(density_15) - 131.5
    if api < 15.0:
        per_f = 0.00035
    elif api < 35.0:
        per_f = 0.00040
    elif api < 51.0:
        per_f = 0.00050
    elif api < 64.0:
        per_f = 0.00060
    else:
        raise ValueError("lighter than group 3: outside this function's range")
    return per_f * 1.8



