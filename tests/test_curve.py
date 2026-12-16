import numpy as np
import pytest

from properties.distillation import load_tbp_curve, validate_tbp_data

T = T = [80, 90, 100, 120]
WEIGHT = [7.4, 8.7, 10.2, 13.9]
VOLUME = [9.8, 11.3, 13.0, 17.1]

def test_assay_curve_is_valid():
    curve = load_tbp_curve()
    result = validate_tbp_data(
            curve["Temperature_C"],
            curve["Yield_wt_percent"],
            curve["Yield_vol_percent"]
            )
    assert result["valid"]
    assert result["observation"] == 27
    assert result["temperature_range"] == (80.0, 580.0)

def test_returns_plain_floats():
    low, high = validate_tbp_data(T, WEIGHT, VOLUME)["temperature_range"]
    assert type(low) is float and type(high) is float

@pytest.mark.parametrize("weight, volume, message", [
    ([7.4, 8.7, 5.0, 13.9], VOLUME, "Weight recovery must be non-decreasing"),
    (WEIGHT, [9.8, 11.3, 5.0, 17.1], "Volume recovery must be non-decreasing"),
    ([7.4, 8.7, 150.0, 160.0], VOLUME, "Weight recovery must lie between 0 and 100"),
    (WEIGHT, [9.8, 11.3, 150.0, 160.0], "Volume recovery must lie between 0 and 100"),
    ([-1.0, 8.7, 10.2, 13.9], VOLUME, "Weight recovery must lie between 0 and 100"),
])

def test_rejects_unphysical_recovery(weight, volume, message):
    with pytest.raises(ValueError, match=message):
        validate_tbp_data(T, weight, volume)

pytest.mark.parametrize("temperature",[
    [80, 100, 90, 120], # not sorted
    [80, 90, 90, 120],  # repeated temperature
])

def test_rejects_non_increasing_temperature(temperature):
    with pytest.raises(ValueError, match="strictly increasing"):
        validate_tbp_data(temperature, WEIGHT, VOLUME)

def test_rejects_bad_shapes_and_values():
    with pytest.raises(ValueError, match="equal lengths"):
        validate_tbp_data(T, WEIGHT[:3], VOLUME)
    with pytest.raises(ValueError, match="one-dimensional"):
        validate_tbp_data([T], [WEIGHT], [VOLUME])
    with pytest.raises(ValueError, match="NaN or infinite"):
        validate_tbp_data(T, [7.4, np.nan, 10.2, 13.9], VOLUME)

def test_equal_recoveries_are_allowed():
    """Non-decreasing, not strictly increasing: a flat stretch of the curve is legal."""
    validate_tbp_data(T, [7.4, 7.4, 10.2, 13.9], VOLUME)
