# Research Direction: Uncertainty-Aware Optimisation of Distillation Cuts for Immersion Cooling Fluids

**Status, December 2026:** the distillation curve and property model are implemented. The thermal model,
surrogate and optimiser are not. Reference numbers refer to [SOURCES.md](SOURCES.md).

## 1. Context and motivation

Cooling takes from about 7 % of a data centre's electricity in efficient hyperscale sites to over 30 % in
less efficient enterprise sites [[12]](SOURCES.md#12). Warm climates leave air cooling less temperature margin.
Single-phase immersion cooling instead submerges the electronics in a dielectric liquid, whose density,
viscosity, heat capacity, thermal conductivity, thermal expansion and flash point decide how well and how
safely it works.

A refinery separates crude oil into cuts by boiling range, so the cut points are a design variable that changes
all of these properties at once. Tema Oil Refinery (TOR) was designed for light, sweet crudes including Bonny
Light [[13]](SOURCES.md#13) and resumed refining in June 2026 [[14]](SOURCES.md#14). This project uses the Bonny
Light assay [[1]](SOURCES.md#1) as a proxy for its streams and asks which gas oil cut could, after
hydrotreating, serve as a safe coolant.

## 2. Research problem

Which cut points $[a, b]$ (°C) on the True Boiling Point (TBP) curve minimise the peak temperature of a heated
component in single-phase immersion cooling, while meeting a flash point of at least 150 °C with high
probability and a minimum yield, when the fluid properties are uncertain?

With $F$ the cumulative TBP curve, $\xi$ the uncertain property errors and $T_{\max}$ the peak component
temperature:

$$
\min_{a<b} \ \mathbb{E}\left[T_{\max}(a,b,\xi)\right]
$$

subject to

$$
\mathbb{P}\left(\mathrm{FP}(a,b,\xi)\geq 150\ {}^\circ\mathrm{C}\right)\geq 1-\varepsilon
$$

$$
F(b)-F(a)\geq Y_{\min}, \qquad a_{\min}\leq a<b\leq b_{\max}
$$

The 150 °C limit is the closed cup minimum in the Open Compute Project requirements [[3]](SOURCES.md#3).
$\varepsilon$, $Y_{\min}$, $a_{\min}$ and $b_{\max}$ are design choices. The problem is nonlinear and no
convexity is assumed.

**The flash point constraint has a closed form.** The fitted line gives a Student $t$ predictive distribution
for the flash point with mean $\mu_{\mathrm{FP}}$, scale $\sigma_{\mathrm{FP}}$ and 4 degrees of freedom, so the
chance constraint is equivalent to

$$
\mu_{\mathrm{FP}}(a,b) - t_{4,1-\varepsilon}\ \sigma_{\mathrm{FP}}(a,b) \geq 150
$$

with $t_{4,0.95} = 2.13$. This holds only as far as the straight line model itself does.

## 3. Hypothesis

Raising the initial cut point raises the flash point but also the viscosity, which weakens natural convection.
The flash point constraint is therefore expected to be active at the optimum, and uncertainty in the flash
point pushes the robust cut to be heavier than the nominal one. If no admissible cut meets the constraints with
the required probability, the size of the shortfall is itself a result.

## 4. Objectives

| Objective | Status |
|---|---|
| 1. Yield and property model for any cut, validated against the assay | Implemented |
| 2. 2D laminar natural convection around a heated block (a stand-in for a GPU) | Not started |
| 3. Solver verification [[11]](SOURCES.md#11) and a cheap surrogate checked on held-out runs | Not started |
| 4. Chance-constrained optimisation and Sobol sensitivity indices | Property uncertainties done; optimiser not started |
| 5. Benchmark against commercial fluids | Properties compared; thermal comparison at equal heat load pending |

## 5. Methods

### 5.1 Distillation curve

The cumulative curve $F(T)$ (volume %) is a monotone piecewise cubic Hermite interpolant (PCHIP)
[[4]](SOURCES.md#4) through 27 assay points from 80 to 580 °C. The property model does not extrapolate the
curve. For a cut $[a,b]$:

- yield: $Y = F(b)-F(a)$
- mean boiling point: $T_{\mathrm{avg}} = \frac{1}{Y}\int_a^b T\ \mathrm{d}F(T)$
- 10 % point: $T_{10}$ solves $F(T_{10}) = F(a) + 0.1 Y$

### 5.2 Property model

The curve gives $T_{\mathrm{avg}}$ and $T_{10}$ for any cut. Lines fitted by least squares to the measured
assay cuts, and published correlations, then give the properties.

| Property | Method | Calibration data |
|---|---|---|
| Density at 15 °C | Watson factor $K_W$ [[5]](SOURCES.md#5), linear in $T_{\mathrm{avg}}$ | 10 kerosene, gas oil and vacuum distillate cuts |
| Expansion coefficient $\beta$ | Value for the cut's API gravity group [[6]](SOURCES.md#6) | Published table |
| Viscosity at 50 °C | $\ln\nu$ linear in $T_{\mathrm{avg}}$ | 6 kerosene and gas oil cuts |
| Viscosity at other temperatures | Walther equation [[9]](SOURCES.md#9), [[10]](SOURCES.md#10) | Slope $B$ averaged over 3 gas oils |
| Flash point | Linear in $T_{10}$ | 6 kerosene and gas oil cuts |
| Heat capacity, conductivity | Cragoe's correlations from density [[8]](SOURCES.md#8) | Published correlations |

With $T_b$ the mean boiling point in degrees Rankine and $\mathrm{SG} = \rho_{15}/999$:

$$
K_W = \frac{T_b^{1/3}}{\mathrm{SG}}, \qquad \rho(T) = \rho_{15}\left[1-\beta (T-15)\right]
$$

$$
\log_{10}\log_{10} Z = A - B\log_{10} T_{\mathrm{K}}, \qquad Z = \nu + 0.7 + \exp(-1.47 - 1.84\nu - 0.51\nu^2)
$$

### 5.3 Uncertainty

For each fitted line, the standard uncertainty of a new prediction at $x$ is

$$
\sigma(x) = s\sqrt{1 + \frac{1}{n} + \frac{(x-\bar{x})^2}{S_{xx}}}, \qquad s^2 = \frac{\sum_i e_i^2}{n-2}
$$

where the $e_i$ are the residuals. It follows a Student $t$ distribution with $n-2$ degrees of freedom if the
errors are independent and normal with constant variance.

| Quantity | Standard uncertainty |
|---|---|
| Flash point, density | From the fitted line |
| Viscosity | Fitted line and spread of $B$, added in quadrature |
| Heat capacity | 5 % (Cragoe's stated accuracy) |
| Thermal conductivity | 10 % (Cragoe's stated accuracy) |
| Expansion coefficient | 10 % (assumed, from the gap between [[6]](SOURCES.md#6) and [[7]](SOURCES.md#7) for gas oils) |

The density uncertainty does not yet include the uncertainty in $\beta$.

### 5.4 Comparison with commercial fluids

The four fluids in [[2]](SOURCES.md#2) are a benchmark only. Their compositions differ from a petroleum cut, so
they set no estimate and no uncertainty. Cuts are compared with them at 40 °C.

As a screen ahead of the thermal model, take laminar natural convection with $\mathrm{Pr} \gg 1$, where
$\mathrm{Nu} \propto \mathrm{Ra}^{1/4}$. At the same geometry and temperature difference, the heat transfer
coefficient then scales as

$$
h \propto \left(\frac{k^3 \rho c_p \beta}{\nu}\right)^{1/4}
$$

The **cooling index** is $h$ divided by its value for BioLife 4.

### 5.5 Thermal model (planned)

Incompressible flow with the Boussinesq approximation:

$$
\nabla \cdot \mathbf{u} = 0
$$

$$
\partial_t \mathbf{u} + (\mathbf{u} \cdot \nabla) \mathbf{u} = -\frac{1}{\rho_0} \nabla p + \nu \nabla^2 \mathbf{u} + g \beta (T - T_0) \hat{\mathbf{j}}
$$

$$
\partial_t T + \mathbf{u} \cdot \nabla T = \alpha \nabla^2 T
$$

Here $\mathbf{u}$ is velocity, $p$ pressure, $T$ temperature, $T_0$ the reference temperature,
$\hat{\mathbf{j}}$ the upward unit vector and $\alpha = k/(\rho c_p)$. The property model supplies $\rho_0$,
$\nu$, $\beta$ and $\alpha$. The flow is governed by $\mathrm{Ra} = g \beta \Delta T L^3 / (\nu \alpha)$ and
$\mathrm{Pr} = \nu / \alpha$. Heat conduction with a source term is solved inside the block. Discretisation:
finite volumes on a staggered grid with a projection method.

### 5.6 Surrogate and optimisation (planned)

A Gaussian process or polynomial response surface will be fitted to solver runs. The decision space is two
dimensional, so a dense grid can check any optimiser. $\mathbb{E}[T_{\max}]$ will be estimated by Monte Carlo
sampling on the surrogate, with the flash point handled in closed form. $\beta$ jumps between API gravity
groups, so a gradient-based method such as SLSQP needs care there.

## 6. Preliminary results

### 6.1 Validation on the assay cuts

| Property | RMS error, in-sample | RMS error, leave-one-out |
|---|---|---|
| Density | 0.10 % | 0.13 % |
| Flash point | 1.3 °C | 1.8 °C |
| Viscosity at 50 °C | 2.9 % | 4.5 % |

The 13 assay cut yields inside the curve's range are reproduced to within 0.11 percentage points.

Leave-one-out is optimistic here because the assay cuts overlap. A harder test refits the viscosity line
without one whole family: without the kerosene cuts it predicts them 21–30 % too low, and without the gas oils
35–45 % too low. The viscosity uncertainty is therefore probably understated.

### 6.2 Current candidate: 280–340 °C

Yield 15.1 vol %. Values at 40 °C, with one standard uncertainty:

| Property | Cut 280–340 | BioLife 4 | EGEN 100R8 | FES 822-6542 | SL 3568 |
|---|---|---|---|---|---|
| Flash point, °C | 128 ± 2 | 145 | 166 | 204 | 265 |
| Viscosity, mm²/s | 5.4 ± 0.3 | 4 | 8.1 | 11.5 | 43 |
| Density, kg/m³ | 862 ± 1 | 771 | 787 | 813 | 811 |
| Heat capacity, kJ/(kg·K) | 1.94 ± 0.10 | 2.24 | 2.24 | 2.25 | 2.00 |
| Conductivity, W/(m·K) | 0.131 ± 0.013 | 0.138 | 0.140 | 0.134 | 0.139 |
| Expansion, 1/K | 0.00072 ± 0.00007 | 0.00071 | 0.0009 | 0.0008 | 0.00065 |
| Cooling index | 0.89 | 1.00 | 0.90 | 0.79 | 0.53 |

- The cooling index of the cut has an uncertainty of about ±0.07, treating the property errors as
  independent, so small differences between fluids are not resolved.
- The cut does not meet the 150 °C flash point limit.
- The flash point is an extrapolation: $T_{10}$ is 286 °C, and the calibration data span 157–247 °C.

### 6.3 Meeting the flash point limit

At $\varepsilon = 0.05$ the model requires $T_{10}$ of about 338 °C, some 90 °C beyond the calibration data.

| End point $b$ | Lowest admissible $a$ | Yield, vol % | Viscosity at 40 °C, mm²/s |
|---|---|---|---|
| 340 °C | 337.5 °C | 0.6 | 8.1 |
| 400 °C | 332 °C | 13.1 | 11.4 |
| 450 °C | 329 °C | 20.6 | 14.8 |

Within a 280–340 °C feed there is effectively no usable admissible cut. A heavier end point is needed, and the
flash point model must first be checked against measurements on heavy cuts.

## 7. Scope and limitations

- **Assay proxy.** One sample of one crude. TOR's streams may differ.
- **Calibration range.** The flash point data stop at $T_{10} = 247$ °C, and the viscosity data at
  $T_{\mathrm{avg}} = 309$ °C.
- **Flash point method.** The assay does not state its method. The limit in [[3]](SOURCES.md#3) is closed cup.
- **Refining.** The 230–375 °C assay gas oil has about 1,400 ppm sulphur, against a limit below 10 ppm, so deep
  hydrotreating and dearomatisation are assumed. Their effect on the properties is not modelled.
- **Requirements not modelled.** Dielectric strength (at least 6 kV/mm over the fluid's life), volume
  resistivity, acidity and auto-ignition temperature [[3]](SOURCES.md#3).
- **Pour point.** Not constrained. The assay gas oils pour at −14 to −6 °C but the vacuum distillates at
  39 to 45 °C, so heavier cuts may wax.
- **Excluded.** Long-term ageing, material compatibility and cost.
- **Geometry.** A 2D laminar model does not capture 3D or turbulent flow or a realistic rack.

## 8. Next steps

1. Obtain flash point and viscosity measurements for cuts boiling above 320 °C.
2. Add the uncertainty in $\beta$ to the density uncertainty.
3. Add a pour point constraint.
4. Build and verify the thermal solver.
5. Fit the surrogate and solve the chance-constrained problem.

## 9. Expected outputs

- An open-source solver, verified against the benchmark.
- A trade-off curve between peak temperature and flash point probability.
- A comparison with commercial fluids at the same heat load.
- A ranked list of the measurements most worth making.
