"""
Generate a T - V curve diagram from the distillation fiqures
"""
import pandas as pd
import matplotlib.pyplot as plt

from tor_d1.paths import DATASET_DIR

tbp_curve = pd.read_parquet(DATASET_DIR / "03_tbp_distillation.parquet")
T = tbp_curve["Temperature_C"]
V = tbp_curve["Yield_vol_percent"]

fig, ax = plt.subplots(figsize=(12,4))
ax.plot(V, T) 
ax.set_title("TBP Curve for Bonny Light 2020 June")
ax.set_ylabel(r'$Atmospheric-equivalent$ $temperature$ $(C)$')
ax.set_xlabel(r'$Cumulative$ $distilled$ $volume$')
plt.savefig("tbp_curve.jpg")


