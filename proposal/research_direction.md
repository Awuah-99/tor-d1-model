# Research Direction: Uncertainty-Aware Mathematical Modelling of Refinery-Derived Immersion Coolants

## 1. Context and Motivation
Ghana's emerging AI infrastructure faces a critical thermal bottleneck: ambient temperatures exceed
30°C, rendering air cooling inefficient (PUE > 1.5). The Tema Oil Refinery (TOR) processes Bonny Light crude, producing high-quality, low-sulphur straight-run gas oil cuts. This research proposes a mathematical framework to identify optimal, low-cost hydrocarbon fractions from these refinery streams for single-phase immersion cooling.

## 2. Research Problem 
Which continuous distillation cut points $[T_{start}, T_{end}]$ on the True Boiling Point (TBP) assay curve minimise peak electronic component temperature while satisfying Open Compute Project (OCP)
immersion coolant safety and performance constraints?

## 3. Main Research Question
How can numerical modelling of natural convection and uncertainty-aware continuous optimization
identify refinery-derived hydrocarbon fractions with optimal thermal performance and safety properties for immersion cooling in tropical climates?

## 4. Research Objectives
1. **Property Estimation via Monotone Interpolation:** Estimate how arbitrary distillation cut points affects density, viscosity, specific heat, thermal conductivity and flash points by fitting the
cumulative TBP assay curve with a monotone interpolant.
2. **Thermal Modelling:** Model 2D laminar natural convection around a heated electronic component (GPU surrogate) immersed in the candidate fluid, solving the coupled Navier-Stokes and energy equations.
3. **Solver Verification and Surrogate Modelling:** Establish the numerical reliability of the PDE solver and develop a computationally cheap surrogate model (e.g, Response Surface Methodology) to approximate the thermal outputs during optimization.
4. **Uncertainty-Aware Optimization:** Identify candidate distillation cuts that balance thermal
performance, flash point constraints, and minimum useful yields, while quantifying the impact
of assay interpolation errors (modelled as stochastic variables $\xi$).

## 5. Proposed Mathematical Methods.
### Thermodynamics and  Interpolation
*   **Property model:** Fit the cumulative distillation curve (Volume % vs. Temperature) using a Piecewise Cubic Hermite Interpolation Polynomial (PCHIP) to guarantee strict monotonicity and avoid non-physical oscillations.
*   **Cut Integration:** Estimate bulk properties for any cut $[a, b]$ by integrating the interpolant and applying published empirical correlations.
*   **Uncertainty Quantification:** Represent the error in each estimated property as a random variable $\xi \sim \mathcal{N}(0, \sigma^2)$ to propagate assay uncertainty through the thermal model.

### Computational Fluid Dynamics (CFD) and Optimization
*   **Governing Equations:** 2D incompressible Navier-Stokes equations with the Boussinesq approximation for buoyancy-driven flow.
*   **Numerical Scheme:** Finite Difference or Finite Volume discretization, solved via iterative
methods.
*   **Optimization Loop:** Continuous optimization over the variables $(T_{start}, T_{end})$ using
gradient-based or derivative-free methods.

##  6. Scope and Limitations
*   **Assay Proxy:** The Bonny Light assay is used as a high-fidelity proxy; it does not describe
 TOR's exact real-time streams but provides a rigorous mathematical baseline.

*   **Refining Requirements:** The raw cut assumes downstream deep hydrotreating and dearomatisation
to achieve the necessary paraffinic/naphthenic composition for dielectric use.
*   **Excluded Physics:** Detailed molecular-level dielectric breakdown physics (electron avalanche modelling) and long-term material ageing are outside this study. However, empirical flash points and dielectric strength correlations are enforced as hard constraints.
*   **Geometry:** A 2D laminar model cannot capture all 3D turbulent tank behaviours or complex server rack geometries, serving instead as a rigorous first-principles baseline. 
