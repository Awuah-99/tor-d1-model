# TOR-D1 Model: Refinery-Derived Immersion Cooling Optimisation

![Status](https://img.shields.io/badge/status-active_development-blue)
![License](https://img.shields.io/badge/License-MIT-green)

**From Refinery Stream to Compute Infrastructure.**

`tor-d1-model` is an open-source framework for finding hydrocarbon cuts, of the kind the Tema Oil Refinery
(TOR) could produce, for single-phase immersion cooling of data centres in tropical climates.

## The problem

Cooling takes from about 7 % to over 30 % of a data centre's electricity
[[12]](docs/SOURCES.md#12). Immersion cooling submerges the electronics in a dielectric liquid. TOR was
designed for light, sweet crudes including Bonny Light [[13]](docs/SOURCES.md#13), so this project uses the
Bonny Light assay [[1]](docs/SOURCES.md#1) as a proxy and asks:

> Which gas oil cut could, after hydrotreating, serve as a safe and effective coolant?

The question is posed as an **uncertainty-aware, constrained optimisation** over the cut points $[a, b]$ on the
True Boiling Point (TBP) curve: minimise the peak temperature of a heated component, with a minimum yield and a
flash point of at least 150 °C [[3]](docs/SOURCES.md#3) that holds with high probability.

## What works today

| Stage | Status |
|---|---|
| TBP curve: monotone interpolation and cut yields | Implemented |
| Cut properties with uncertainties | Implemented |
| Validation on assay cuts and comparison with commercial fluids | Implemented |
| 2D natural convection solver | Planned |
| Surrogate model and chance-constrained optimiser | Planned |

For any cut inside 80–580 °C the model estimates:

| Property | Method |
|---|---|
| Density | Watson factor fitted against mean boiling point [[5]](docs/SOURCES.md#5) |
| Thermal expansion | NBS value for the cut's gravity group [[6]](docs/SOURCES.md#6) |
| Viscosity | Fit at 50 °C, moved with the ASTM D341 equation [[9]](docs/SOURCES.md#9) |
| Flash point | Fit against the cut's 10 % boiling point |
| Heat capacity, thermal conductivity | Cragoe's correlations [[8]](docs/SOURCES.md#8) |

## Results so far

The current candidate is the **280–340 °C** cut (15.1 vol % yield). At 40 °C:

| Property | Cut 280–340 | BioLife 4 | Range of four commercial fluids [[2]](docs/SOURCES.md#2) |
|---|---|---|---|
| Flash point, °C | 128 | 145 | 145–265 |
| Viscosity, mm²/s | 5.4 | 4 | 4–43 |
| Density, kg/m³ | 862 | 771 | 771–813 |
| Heat capacity, kJ/(kg·K) | 1.94 | 2.24 | 2.00–2.25 |
| Conductivity, W/(m·K) | 0.131 | 0.138 | 0.134–0.140 |
| Cooling index | 0.89 | 1.00 | 0.53–1.00 |

The cooling index estimates natural convection heat transfer relative to BioLife 4.

- The cut **does not meet** the 150 °C flash point limit.
- Its flash point is an extrapolation beyond the calibration data.
- On current fits, meeting the limit with 95 % probability needs a cut starting near 330 °C and ending well
  above 340 °C. This needs measured data to confirm.
- Dielectric strength is not predicted, so these results do not show that a cut insulates adequately.

See the [research direction](docs/research_direction.md) for validation errors, uncertainties and limitations.

## Getting started

Requires Python 3.12 or newer.

```bash
git clone https://github.com/Awuah-99/tor-d1-model.git
cd tor-d1-model
python3 -m venv .venv
.venv/bin/pip install -e ".[dev,plots]"
make test
.venv/bin/python src/tor_d1/properties/cut_model.py
```

Use it from Python:

```python
from tor_d1.properties.cut_model import CutModel

model = CutModel.from_assay()
cut = model.predict(280.0, 340.0, temperature_c=40.0)
print(cut.flash_point)                          # value, std, degrees of freedom
print(model.compare_with_commercial(280.0, 340.0))
```

Other targets: `make data` rebuilds the assay tables. `make proposal` and `make paper` build the LaTeX documents
(they need `latexmk`).

## Repository layout

```text
src/tor_d1/assay/         TBP curve validation and interpolation
src/tor_d1/properties/    correlations and the cut property model
data/raw/                 assay PDF and commercial fluid values
data/processed/           assay tables (parquet)
docs/                     research direction and sources
scripts/                  data preparation
tests/                    unit tests
proposal/, paper/         LaTeX documents
```

## Documents

- [Research direction](docs/research_direction.md): problem statement, methods, preliminary results, limitations
- [Sources](docs/SOURCES.md): data, requirements and methods, with what each is used for

## Author and licence

Awuah Baffour Junior. Released under the [MIT Licence](LICENSE).
