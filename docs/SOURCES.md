# Sources

The numbers here are the ones used in the [README](../README.md) and the
[research direction](research_direction.md).

## Data

<a id="1"></a>**[1]** TotalEnergies. *Bonny Light* crude assay, assay date 18 June 2020, sheet dated June 2021.
[PDF](https://trading.totalenergies.com/wp-content/uploads/2025/11/BONNY-LIGHT.pdf)
- Used for: the TBP curve and all cut properties (`data/raw/BONNY-LIGHT.pdf`, `data/processed/`).

<a id="2"></a>**[2]** Ruichek, A., Hnayno, M., Chehade, A., Fardoun, F., Moussa, T., Polidori, G. and Maalouf, C. (2025).
"Immersion cooling fluid comparison using a single-phase immersion/liquid technique for data centers."
*Applied Thermal Engineering*, 280. [Article](https://www.sciencedirect.com/science/article/pii/S1359431125029473)
- Used for: Table 1, the four commercial fluids in `data/raw/commercial_dielectric_fluids.csv`.
  Properties are at 40 °C. No temperature or test method is given for flash point.
- Benchmark only. These values set no estimate and no uncertainty in the model.

## Requirements

<a id="3"></a>**[3]** Open Compute Project. *Immersion Requirements*, Revision 2.10, last updated 18 August 2023
(lead author R. Brink).
[Document](https://www.opencompute.org/documents/ocp-acs-immersion-requirements-rev-2-1-pdf/)
- Used for: the 150 °C minimum flash point (closed cup, ASTM D93 / ISO 2719) and the other fluid limits.
- Note: Revision 2.0 specified open cup (COC). Revision 2.10 changed it to closed cup.

## Methods

<a id="4"></a>**[4]** Fritsch, F. N. and Butland, J. (1984). "A method for constructing local monotone piecewise cubic
interpolants." *SIAM Journal on Scientific and Statistical Computing*, 5(2), 300–304.
[DOI](https://doi.org/10.1137/0905021)
- Used for: PCHIP, as implemented in SciPy's `PchipInterpolator`.

<a id="5"></a>**[5]** Watson, K. M. and Nelson, E. F. (1933). "Improved methods for approximating critical and thermal
properties of petroleum fractions." *Industrial & Engineering Chemistry*, 25(8), 880–887.
[DOI](https://doi.org/10.1021/ie50284a012)
- Used for: the characterisation factor that links boiling point and density.

<a id="6"></a>**[6]** National Bureau of Standards (1937). *Abridged Volume Correction Table for Petroleum Oils*,
Supplement to Circular C410, issued 20 April 1937.
[PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular410sup.pdf)
- Used for: thermal expansion coefficient by API gravity group.
- Note: intended for use "when extreme accuracy is not required".

<a id="7"></a>**[7]** API MPMS Chapter 11.1, with ASTM D1250. *Temperature and Pressure Volume Correction Factors for
Generalized Crude Oils, Refined Products, and Lubricating Oils.*
[ASTM D1250](https://store.astm.org/d1250-19e01.html)
- Used for: sizing the 10 % uncertainty on the expansion coefficient, by comparison with [6].
- To confirm: the constants were taken from a
  [secondary summary](https://en.wikipedia.org/wiki/Volume_correction_factor), not the standard.

<a id="8"></a>**[8]** Cragoe, C. S. (1929). *Thermal Properties of Petroleum Products*. National Bureau of Standards
Miscellaneous Publication 97.
[PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/MP/nbsmiscellaneouspub97.pdf)
- Used for: heat capacity and thermal conductivity, and their stated accuracy (about 5 % and 10 %).

<a id="9"></a>**[9]** ASTM D341. *Standard Practice for Viscosity-Temperature Equations and Charts for Liquid Petroleum
or Hydrocarbon Products.* [ASTM](https://store.astm.org/d0341-20e01.html)
- Used for: the Walther equation that moves viscosity between temperatures.

<a id="10"></a>**[10]** Manning, R. E. (1974). "Computational aids for kinematic viscosity conversions from 100 to 210 °F
to 40 and 100 °C." *Journal of Testing and Evaluation*, 2(6), 522–528.
[DOI](https://doi.org/10.1520/JTE11686J)
- Used for: the low-viscosity correction term in the Walther equation.

<a id="11"></a>**[11]** de Vahl Davis, G. (1983). "Natural convection of air in a square cavity: a bench mark numerical
solution." *International Journal for Numerical Methods in Fluids*, 3(3), 249–264.
[DOI](https://doi.org/10.1002/fld.1650030305)
- To be used for: verifying the thermal solver.

## Background

<a id="12"></a>**[12]** International Energy Agency (2025). *Energy and AI*, "Energy demand from AI".
[Page](https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai)
- Used for: cooling's share of data centre electricity (about 7 % to over 30 %).

<a id="13"></a>**[13]** "Tema Oil Refinery." *Wikipedia*. [Page](https://en.wikipedia.org/wiki/Tema_Oil_Refinery)
- Used for: the refinery's design crudes (Bonny Light, Brass River, Palanca Blend).
- To confirm: secondary source. Replace with a TOR or Ministry of Energy document if possible.

<a id="14"></a>**[14]** MyJoyOnline (8 June 2026). "TOR refining one million barrels of crude oil following operational
restart." [Article](https://www.myjoyonline.com/tor-refining-one-million-barrels-of-crude-oil-following-operational-restart-energy-minister/)
- Used for: the 2026 restart.

<a id="15"></a>**[15]** Mariami, I., Lecomte, L. and Dehon, C. "Evaluating immersion cooling fluids for data centers: a
comparative study between hydrocarbon oils and fluorinated fluids." Inventec white paper, uploaded 2024.
[PDF](https://www.inventec.dehon.com/wp-content/uploads/2024/11/Inventec_White_Paper_Evaluating_immersion_cooling_fluids.pdf)
- Background only. Written by a fluid vendor.

## Manufacturer data used as cross-checks

<a id="16"></a>**[16]** TotalEnergies. *DC Cooling BioLife* leaflet (December 2023).
[PDF](https://specialfluids.totalenergies.com/en/system/files/atoms/files/dc_cooling_biolife_a5_12-2023_1.pdf)
- States 2–5 mm²/s at 40 °C and a minimum flash point of 130 °C.

<a id="17"></a>**[17]** Motul. *EGEN DCC range* technical data sheet.
[PDF](https://cms.motul.com/images/EGEN_DCC_RANGE_TDS_11_06_2026_for_Viva_Tech_c5ac9fad0a.pdf)
- Gives a closed cup flash point of 159 °C for 100R8, against 166 °C in [2].
