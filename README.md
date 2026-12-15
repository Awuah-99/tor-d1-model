# TOR-D1 Model: Refinery-Derived Immersion Cooling Optimization

![Status](https://img.shields.io/badge/status-active_development-blue)
![License](https://img.shields.io/badge/License-MIT-green)

**From Refinery Stream to Compute Infrastructure.**

The `tor-d1-model` is an open-source computational framework designed to identify optimal, low-cost
hydrocarbon fractions from the Tema Oil Refinery (TOR) for single-phase immersion Cooling of AI datacenters in tropical climates.

##  🇬🇭The Problem
Ghana cannot build cost-effective AI infrastructure because:
1. **Thermal Bottleneck:** Ambient temperatures exceed 30°C, making air cooling highly inefficient (PUE > 1.5).
2. **Economic Barrier:** Imported commercial dielectric fluids cost $40–$80 per litre.

TOR processes Bonny Light crude, producing high-quality, low-sulfur straight-run kerosene and gas oil cuts. This project asks: *Can we mathematically optimize these local refinery streams to create a safe, high-performance, low-cost immersion coolant?*

## 🧮 The Mathematical Approach
Unlike traditional trial-and-error blending, this project formulates the problem as a **continuous, uncertainty-aware optimization** over the True Boiling Point (TBP) assay curve:

## Overview
This repository contains
The tor-d1-model is still under construction and will be undergoing several structural changes.
Description is left open for now.

*   **Monotone Interpolation:** The TBP curve is fitted using Piecewise Cubic Hermite Interpolating Polynomials (PCHIP) to guarantee strict physical monotonicity.
*   **Continuous Optimization:** Instead of discrete blend ratios, we optimize continuous cut points $[T_{start}, T_{end}]$ to minimize peak GPU temperature.
*   **Surrogate Modelling:** To make the optimization computationally tractable, cheap mathematical surrogates approximate the outputs of 2D Navier-Stokes natural convection simulations.
*   **Uncertainty Quantification (UQ):** Assay interpolation errors are modelled as stochastic variables, ensuring the identified cut points are robust to real-world refinery fluctuations.

## 📂 Repository Structure

```text
tor-d1-model/
├── data/                  # Raw and processed Bonny Light assay data (Parquet)
│   ├── raw/               # Original PDF assay documents
│   └── processed/         # Cleaned TBP curves and property tables
├── docs/                  # Mathematical formulations and derivations
├── notebooks/             # Exploratory data analysis and visualizations
├── paper/                 # LaTeX source for the upcoming arXiv preprint
├── proposal/              # LaTeX source for the MSc proposal
├── src/                   # Core Python modules
│   └── properties/        # TBP interpolation, property estimation, and UQ
└── tests/                 # Unit tests for monotonicity and property checks

