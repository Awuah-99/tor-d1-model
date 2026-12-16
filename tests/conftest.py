import pytest
import pandas as pd

from tor_d1.paths import DATASET_DIR

@pytest.fixture(scope="session")
def tbp_curve() -> pd.DataFrame:
    return pd.read_parquet(DATASET_DIR/"03_tbp_distillation.parquet")

@pytest.fixture(scope="session")
def tbp_cuts() -> pd.DataFrame:
    return pd.read_parquet(DATASET_DIR/"04_tbp_cuts.parquet")
