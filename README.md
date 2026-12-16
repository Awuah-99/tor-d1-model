# TOR-D1 Model: Refinery-Derived Immersion Cooling Optimisation

![Status](https://img.shields.io/badge/status-active_development-blue)
![License](https://img.shields.io/badge/License-MIT-green)

**From Refinery Stream to Compute Infrastructure.**

The `tor-d1-model` is an open-source computational framework designed to identify optimal, low-cost
hydrocarbon fractions from the Tema Oil Refinery (TOR) for single-phase immersion cooling of AI datacenters in tropical climates.

## The Problem
Air cooling is energy-intensive at tropical ambient temperatures, and imported commercial dielectric
fluids are expensive [source]. Tema Oil Refinery (TOR) processes light, sweet crude; this project uses the Bonny Light assay as a proxy and asks: *which gas oil cut could, after hydrotreating, serve as a safe, high-performance coolant?*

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

