# TOR-D1 Model: Refinery-Derived Immersion Cooling Optimisation

![Status](https://img.shields.io/badge/status-active_development-blue)
![License](https://img.shields.io/badge/License-MIT-green)

**From Refinery Stream to Compute Infrastructure.**

The `tor-d1-model` is an open-source computational framework designed to identify optimal, low-cost
hydrocarbon fractions from the Tema Oil Refinery (TOR) for single-phase immersion cooling of AI datacenters in tropical climates.

## The Problem
Air cooling is energy-intensive at tropical ambient temperatures, and imported commercial dielectric
fluids are expensive [source]. Tema Oil Refinery (TOR) processes light, sweet crude such as Jubilee, salt-pond and Bonny Light crude oils [source]; this project uses the Bonny Light assay as a proxy and asks: *which gas oil cut could, after hydrotreating, serve as a safe, high-performance coolant?*

## The Mathematical Approach
The Problem is posed as an **uncertainty-aware, constrained optimisation** over distillation cut points $[T_{start}, T_{end}]$ on the True Boiling Point (TBP) curve:

* **Monotone interpolation:** PCHIP preserves the monotonicity of the TBP data and avoids oscillation.
* **Constrained Optimisation:** choose cut points that minimise peak component temperature,
  subject to a flash-point limit and a minimum yield.
* **Surrogate modelling:** cheap surrogates approximate 2D Boussinesq natural-convection simulations.
* **Uncertainty quantification:** property errors are random variables, so the flash-point limit
  is a probabilistic constraint.

 ## Getting started
 ```bash
    pip install -r requirements.txt
    make test
```

# REFERENCES

<a id="1">[1]</a>
Open Compute Project (OCP). (2021). *Advanced Cooling Solutions (ACS) Project: Immersion Cooling Fluid Requirements*. (Specifies safety thresholds, including flash point > 150 °C for Class IIIB combustible liquids, aligning with NFPA 30 standards).

<a id="2">[2]</a>
TotalEnergies. (2023). *BioLife 4: High-Performance Dielectric Fluid for Immersion Cooling – Technical Datasheet*. (Used as the commercial benchmark for thermophysical properties and performance).

<a id="3">[3]</a>
Appenteng, M. K., et al. (2013). "Physiochemical characterization of the Jubilee crude oil." *Elixir Applied Chemistry*, 54, 12513-12517. (Source for west african sweet ligth crude characterization).

<a id="4">[4]</a>
Collins, D. (2023). "Immersion Cooling Fluids in the AI Era: Cost and Performance Trade-offs." *Soltex Inc. Technical Brief*. (Highlights the high cost and supply-chain constraints of imported commercial dielectric fluids).

<a id="5">[5]</a>
de Vahl Davis, G. (1983). "Natural convection of air in a square cavity: a bench mark numerical solution." *International Journal for Numerical Methods in Fluids*, 3(3), 249-264. (The gold-standard analytical benchmark for verifying 2D laminar natural convection solvers).

<a id="6">[6]</a>
Mariami, I. (2024). *Evaluating Immersion Cooling Fluids: A Comparative Analysis*. Inventec White Paper. (Supplementary industry perspective on dielectric fluid performance metrics).

# Documents:

## The decision variables a, b
## The Objective function
## The physical constraints
## The uncertainty variables
## The governing heat-transfer equations.
## The assumptions behind the initial 2D model
