"""
Checks on the processed Bonny Light assay tables (TotalEnergies, June 2020)
"""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from tor_d1.paths import DATASET_DIR 

TABLES = ["01_general_properties", "02_light_ends", "03_tbp_distillation", "04_tbp_cuts"]

def read(table: str) -> pd.DataFrame:
    return pd.read_parquet(DATASET_DIR / f"{table}.parquet")

@pytest.mark.parametrize("table", TABLES)
def test_table_exist_and_is_not_empty(table):
    assert not read(table).empty

def test_general_properties():
    general = read("01_general_properties").set_index("Property")["Value"]
    assert general["Density"] == 850.0
    assert general["API"] == 34.9
    assert general["Acidity"] == 0.26

def test_tbp_curve_has_27_points_from_80_to_580(tbp_curve):
    assert len(tbp_curve) == 27
    assert tbp_curve["Temperature_C"].iloc[0] == 80 and tbp_curve["Temperature_C"].iloc[-1] == 580

def test_tbp_curve_reference_values(tbp_curve):
    at = tbp_curve.set_index("Temperature_C")
    assert at.loc[280, "Yield_vol_percent"] == 51.9
    assert at.loc[340, "Yield_vol_percent"] == 67.0
    assert at.loc[280, "Yield_wt_percent"] == 47.7
    assert at.loc[340, "Yield_wt_percent"] == 63.3

def test_tbp_cuts_table_is_complete_and_unique(tbp_cuts):
    assert len(tbp_cuts) == 19
    assert not tbp_cuts.duplicated(["Cut", "Range_C"]).any()
    assert tbp_cuts.groupby("Cut").size().to_dict() == {
            "GASOIL": 3, "HEAVY NAPHTHA": 3, "KEROSENE": 3, "LIGHT NAPHTHA": 2,
            "RESIDUE": 4, "VACUUM DISTILLATE": 4
            }

def test_cut_limits_are_ordered(tbp_cuts):
    closed = tbp_cuts.dropna(subset=["Tmax_C"])
    assert (closed["Tmin_C"] < closed["Tmax_C"]).all()
    assert tbp_cuts.loc[tbp_cuts["Tmax_C"].isna(), "Cut"].eq("RESIDUE").all()

def test_flash_points_used_for_the_280_340_estimate(tbp_cuts):
    flash = tbp_cuts.set_index(["Cut", "Range_C"])["Flash_Point"]
    assert flash[("KEROSENE", "150-230")] == 55.6
    assert flash[("KEROSENE", "175-230")] == 69.9
    assert flash[("GASOIL", "230-375")] == 104.8

def test_sulphur_filter_at_storage_level():
    """Parquet predicate filtering: tbp_cuts with more than 0.10 wt% sulphur."""
    table = pq.read_table(DATASET_DIR / "04_tbp_cuts.parquet",
                          filters=[("Sulphur", ">", 0.10)])
    found = table.to_pandas()
    assert len(found) == 11
    assert set(found["Cut"]) == {"GASOIL", "VACUUM DISTILLATE", "RESIDUE"}

"""@pytest.mark.parametrize("column", ["Yield_vol_percent", "Yield_wt_percent"])
def test_cut_yields_agree_with_the_distillation_tbp_curve(tbp_cuts, tbp_curve,: column):
    T, Y = tbp_curve["Temperature_C"].to_numpy(), tbp_curve[column].to_numpy()
    inside = tbp_cuts[tbp_cuts["Tmax_C"].notna() & (tbp_cuts["Tmin_C"] >= T[0]) & (tbp_cuts["Tmax_C"] <= T[-1])]
    assert len(inside) == 13
    interpolated = np.interp(inside["Tmax_C"], T, Y) - np.interp(inside["Tmin_C"], T, Y)
    np.testing.assert_allclose(interpolated, inside[column], atol=0.3)"""""
