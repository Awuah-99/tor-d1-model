import pandas as pd
import pyarrow.parquet as pq

dataset_dir = '~/tor_d1/data/processed/bonny_light_assay_parquet'
assert dataset_dir, "parquet directory does not exist"

# 1. Read a specific table into Pandas
df_tbp = pd.read_parquet(f'{dataset_dir}/03_tbp_distillation.parquet')
print("--- TBP Curve (First 5 rows) ---")
print(df_tbp.head())

# 2. Cut, Name, Density, and Sulphur from the cuts table
df_cuts_filtered = pd.read_parquet(f'{dataset_dir}/04_tbp_cuts.parquet',
                                   columns=['Cut', 'Density', 'Sulphur'])
print("\n -- Filtered Cuts --")
print(df_cuts_filtered)

# Filter the data at the storage engine level before loading into Python
table = pq.read_table(
        f'{dataset_dir}/04_tbp_cuts.parquet', filters=[('Sulphur', '>', 0.10)]
        )
print("\n -- Cuts with Sulphur > 0.10% --")
print(table.to_pandas()[['Cut', 'Sulphur']])
