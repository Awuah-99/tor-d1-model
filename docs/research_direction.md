# Research Direction: Uncertainty-Aware Optimisation of Distillation Cuts for Immersion Cooling Fluids

## 1. Context and Motivation
Air cooling is energy-intensive at tropical ambient temperatures, and imported commercial dielectric
fluids are expensive [add sources]. Single-phase immersion cooling removes heat by submerging
electronics in a dielectric liquid. The fluid's density, viscosity, specific heat, thermal conductivity
and flash point together decide how well and how safely it works. A refinery separates crude oil into
cuts by boiling range, so the choice of cut points is a design variable that changes all of these
properties at once.

Tema Oil Refinery (TOR) processes light, sweet crude. This project uses the Bonny Light assay as a
proxy for its streams and asks which gas oil cut could, after hydrotreating, serve as a safe,
high-performance immersion coolant. Commercial hydrocarbon fluids such as TotalEnergies BioLife 4
provide the benchmark [add source].

## 2. Research Problem
Which distillation cut points $[a, b]$ (in °C) on the True Boiling Point (TBP) curve minimise the peak
temperature of a heated component in single-phase immersion cooling, while meeting a flash point of at
least 150 °C with high probability and a minimum yield, when the fluid properties are uncertain?

In symbols, with $F$ the cumulative TBP curve, $\xi$ the uncertain property errors and $T_{\max}$ the peak
component temperature from the thermal model:


In symbols, with \(F\) the cumulative TBP curve, \(\xi\) the uncertain property errors and \(T_{\max}\) the peak component temperature from the thermal model:

$$
\min_{a<b} \mathbb{E}[T_{\max}(a,b,\xi)]
$$

subject to:

$$
\mathbb{P}(\mathrm{FP}(a,b,\xi)\geq 150\,^\circ\mathrm{C})\geq 1-\varepsilon
$$

$$
F(b)-F(a)\geq Y_{\min}
$$

$$
a_{\min}\leq a<b\leq b_{\max}
$$


The 150 °C limit comes from the Open Compute Project (OCP) immersion-fluid requirements [add source].
$\varepsilon$ (for example 0.05) and $Y_{\min}$ are design choices, and the results will be reported for
a range of both. The problem is nonlinear and chance-constrained. No convexity is assumed.

## 3. Hypothesis
Raising the initial cut point raises the flash point but also the viscosity, which weakens natural
convection. A cut that balances the two exists and can be found by optimisation. Because the property
estimates are uncertain, the best cut under uncertainty differs from the best cut computed with nominal
values. If no admissible cut meets the constraints with the required probability, the size of the
shortfall is itself a result.

## 4. Research Objectives
1. **Yield and property model.** Fit the cumulative TBP curve with a monotone interpolant. Compute the
   yield of any cut as $F(b)-F(a)$, and estimate density, viscosity, specific heat, thermal
   conductivity and flash point from published correlations and blending rules. Validate against the
   assay: reproduce the 13 reported cut yields inside the 80–580 °C range to within 0.2 percentage
   points, and compare estimated density, viscosity and flash point with the reported cut properties.
2. **Thermal model.** Solve 2D laminar natural convection around a heated block (a stand-in for a GPU)
   in the candidate fluid, coupling conduction in the block to the Boussinesq flow in the liquid.
3. **Verification and surrogate.** Verify the solver on the differentially heated cavity benchmark
   [add reference], reporting mesh convergence and the observed order of accuracy. Then build a cheap
   surrogate (a Gaussian process or polynomial response surface) from solver runs, with its error
   checked on held-out cases.
4. **Uncertainty and optimisation.** Model the errors in the estimated properties as random variables,
   solve the chance-constrained problem in Section 2, and rank the uncertain inputs by their effect on
   the result (Sobol sensitivity indices).
5. **Benchmark.** Compare the optimal cut with BioLife 4 at the same heat load, and list the laboratory
   measurements that would most reduce the uncertainty.

## 5. Proposed Mathematical Methods

### 5.1 Distillation curve and yield
* Fit the cumulative curve $F(T)$ (volume % against temperature) with a Piecewise Cubic Hermite
  Interpolating Polynomial (PCHIP). PCHIP preserves the monotonicity of the data and avoids
  non-physical oscillations.
* The yield of a cut $[a,b]$ is $F(b)-F(a)$. Inputs outside the measured range (80–580 °C) are rejected,
  not extrapolated.

### 5.2 Property model and uncertainty
* The yield tells us how much of the crude falls in a cut. Its properties come from property-versus-
  temperature correlations and blending rules applied across $[a,b]$ [correlations to be selected and
  cited].
* Each estimated property carries a relative error $\xi$, initially Gaussian and truncated to physically
  admissible values. Its standard deviation is taken from the published accuracy of the correlation and
  from the discrepancy between estimated and reported properties of the assay cuts.

### 5.3 Thermal model
* Incompressible flow with the Boussinesq approximation, with $\mathbf{u}$ the velocity, $p$ the
  pressure, $T$ the temperature, $T_0$ the reference temperature, $\hat{\mathbf{j}}$ the upward unit
  vector and $g$ the gravitational acceleration:

$$
\nabla\!\cdot\mathbf{u}=0,\qquad
\partial_t\mathbf{u}+(\mathbf{u}\!\cdot\!\nabla)\mathbf{u}=-\tfrac{1}{\rho_0}\nabla p+\nu\nabla^2\mathbf{u}+g\beta\,(T-T_0)\,\hat{\mathbf{j}},\qquad
\partial_t T+\mathbf{u}\!\cdot\!\nabla T=\alpha\nabla^2 T .
$$

* The flow is governed by the Rayleigh number $\mathrm{Ra}=g\beta\Delta T L^3/(\nu\alpha)$ and the Prandtl
  number $\mathrm{Pr}=\nu/\alpha$. Heat conduction with a source term is solved inside the block.
* Discretisation: finite volumes on a staggered grid with a projection (fractional-step) method. This
  is to be confirmed in `docs/mathematical_formulation.md` before coding starts.

### 5.4 Surrogate and optimisation
* Because the decision space $(a,b)$ is only two-dimensional, a dense grid over the admissible region
  can check any optimiser's answer directly. Local refinement can use a derivative-free method or
  SLSQP.
* The chance constraint is estimated by Monte Carlo sampling on the surrogate.
* The result is a trade-off curve between peak temperature and flash-point probability.

## 6. Scope and Limitations
* **Assay proxy.** The Bonny Light assay is one sample of one crude. It stands in for TOR's streams and
  does not describe them exactly.
* **Refining.** The raw 230–375 °C gas oil in the assay contains about 1,400 ppm sulphur, against a
  target below 0.01 ppm, so deep hydrotreating and dearomatisation are assumed. Their effect on the
  properties is a major source of uncertainty. It is represented through $\xi$, not modelled.
* **Missing data.** The assay gives no thermal conductivity, specific heat, aromatics content for gas
  oil, or dielectric strength. These are estimated, and dielectric strength is not modelled at all.
* **Excluded.** Dielectric breakdown, long-term ageing, material compatibility and cost are outside this
  study. Flash point is enforced as a probabilistic constraint, not a hard one.
* **Geometry.** A 2D laminar model does not capture 3D or turbulent tank behaviour or realistic rack
  geometry. It is a first-principles baseline.

## 7. Expected Outputs
* An open-source solver, verified against the benchmark.
* A trade-off curve between peak temperature and flash-point probability.
* A comparison with BioLife 4 at the same heat load.
* A ranked list of the measurements most worth making.

A result showing that no cut in the admissible range qualifies would still be a valid finding.
