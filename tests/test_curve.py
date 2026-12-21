import numpy as np
import pytest

from tor_d1.assay.curve import  TBPCurve

T = [80, 90, 100, 120]
WEIGHT = [7.4, 8.7, 10.2, 13.9]
VOLUME = [9.8, 11.3, 13.0, 17.1]

def test_assay_tbp_curve_is_valid(tbp_curve):
    curve_obj = TBPCurve(
            tbp_curve["Temperature_C"],
            tbp_curve["Yield_wt_percent"],
            tbp_curve["Yield_vol_percent"]
    )
    result = curve_obj.validate_tbp_data()
    
    assert result["observations"] == 27
    assert result["temperature_range"] == (80.0, 580.0)

def test_returns_plain_floats():
    curve_obj = TBPCurve(T, WEIGHT, VOLUME)
    result = curve_obj.validate_tbp_data()
    low, high = result["temperature_range"]
    assert type(low) is float and type(high) is float

@pytest.mark.parametrize("weight, volume, message", [
    ([7.4, 8.7, 5.0, 13.9], VOLUME, "Weight recovery must be non-decreasing"),
    (WEIGHT, [9.8, 11.3, 5.0, 17.1], "Volume recovery must be non-decreasing"),
    ([7.4, 8.7, 150.0, 160.0], VOLUME, "Weight recovery must lie between 0 and 100"),
    (WEIGHT, [9.8, 11.3, 150.0, 160.0], "Volume recovery must lie between 0 and 100"),
    ([-1.0, 8.7, 10.2, 13.9], VOLUME, "Weight recovery must lie between 0 and 100"),
])

def test_rejects_unphysical_recovery(weight, volume, message):
    curve_obj = TBPCurve(T, weight, volume)
    with pytest.raises(ValueError, match=message):
       curve_obj.validate_tbp_data()

@pytest.mark.parametrize("temperature",[
    [80, 100, 90, 120], # not sorted
    [80, 90, 90, 120],  # repeated temperature
])

def test_rejects_non_increasing_temperature(temperature):
    curve_obj = TBPCurve(temperature, WEIGHT, VOLUME)
    with pytest.raises(ValueError, match="strictly increasing"):
        curve_obj.validate_tbp_data()

def test_rejects_bad_shapes_and_values():
    with pytest.raises(ValueError, match="equal lengths"):
        TBPCurve(T, WEIGHT[:3], VOLUME).validate_tbp_data()
    with pytest.raises(ValueError, match="one-dimensional"):
        TBPCurve([T], [WEIGHT], [VOLUME]).validate_tbp_data()
    with pytest.raises(ValueError, match="NaN or infinite"):
        TBPCurve(T, [7.4, np.nan, 10.2, 13.9], VOLUME).validate_tbp_data()

def test_equal_recoveries_are_allowed():
    """Non-decreasing, not strictly increasing: a flat stretch of the tbp_curve is legal."""
    curve_obj = TBPCurve(T, [7.4, 7.4, 10.2, 13.9], VOLUME)
    curve_obj.validate_tbp_data()

