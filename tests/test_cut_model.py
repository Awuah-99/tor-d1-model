import pytest

from tor_d1.properties import correlations as corr
from tor_d1.properties.cut_model import CutModel


@pytest.fixture(scope="module")
def model() -> CutModel:
   return CutModel.from_assay()


@pytest.mark.parametrize("density_15, per_f", [
   (990.0, 0.00035),   # about 11 API
   (878.0, 0.00040),   # about 29 API
   (818.0, 0.00050),   # about 41 API
   (750.0, 0.00060),   # about 57 API
])
def test_expansion_coefficient_groups(density_15, per_f):
    assert corr.expansion_coefficient(density_15) == pytest.approx(per_f * 1.8)

@pytest.mark.parametrize("cut", [(280.0, 340.0), (175.0, 250.0)])
def test_predict_uses_the_cut_expansion_coefficient(model, cut):
    at_15 = model.predict(*cut, 15.0)
    at_40 = model.predict(*cut, 40.0)
    alpha = corr.expansion_coefficient(at_15.density.value)
    assert at_40.expansion.value == pytest.approx(alpha)
    assert at_40.density.value == pytest.approx(at_15.density.value * (1 - alpha * 25.0))

def test_property_validation_runs(model):
    table = model.property_validation()
    assert set(table["property"]) == {"density", "viscosity", "flash_point"}
    assert table[["in_sample", "leave_one_out"]].notna().all().all()
