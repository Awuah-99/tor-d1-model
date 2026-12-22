from pathlib import Path
from pprint import pprint


import numpy as np
import pandas as pd

from tor_d1.paths import DATASET_DIR
from tor_d1.assay.interpolation import PCHIP
# cuts with a density and a K_W
DENSITY_CUTS = ("KEROSENE", "GASOIL", "VACUUM DISTILLATE")

# temperature at the recorded viscosities
VISCOSITY_ANCHOR_C = 50.0
# second reported temperature (gas oils)
VISCOSITY_SLOPE_ANCHOR = 100.0


class CutProperties:
    """
    Estimated properties of the cut [a, b] at `temperature_C`.

    Units: temperatures in C, yields in % of the crude, density kg/m3, viscosity mm2/s,
    flash point C, specific heat KJ/(kg K), thermal conductivity W/(m K), expansion 1/K.
    """
    def __init__(self, curve: PCHIP, cuts: pd.DataFrame):
        self.model =  curve
        self.cuts  = cuts

    def yield_validation(self) -> pd.DataFrame:
        """
        One row per reported cut inside the measured range and per basis (volume, weight):
        reported yield, interpolated yield and the error in percentage points.
        """
        rows = []
        for r in self.cuts.itertuples():
            for basis, reported in (("vol", r.Yield_vol_percent), ("wt", r.Yield_wt_percent)):
                interpolated = self.model.yield_cut(r.Tmin_C, r.Tmax_C, basis)
                rows.append(dict(cut=r.Cut, range_c=r.Range_C, basis=basis, reported=reported,
                             interpolated=interpolated, error_pp=interpolated - reported))

        return pd.DataFrame(rows)

    @classmethod
    def from_pchip(cls, dataset_dir: Path = DATASET_DIR) -> "CutProperties":
        model = PCHIP.from_curve()
        low, high = model.t_range[0], model.t_range[1]
        c_ = pd.read_parquet(Path(dataset_dir / "04_tbp_cuts.parquet"))
        cuts = c_[c_.Tmax_C.notna() & (c_.Tmin_C >= low) & (c_.Tmax_C <= high)]
        return cls(curve=model, cuts=cuts)
        
if __name__ == "__main__":
    properties = CutProperties.from_pchip()
    print(" Validating interpolated yields against reported yields ...")
    results = properties.yield_validation()
    pprint(results)
