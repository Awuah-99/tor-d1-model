import pandas as pd
import os
import pyarrow as pa
import pyarrow.parquet as pq

def generate_parquet_assay():
    # ==========================================
    # 1. DEFINE THE DATA
    # ==========================================

    # General Properties
    df_general = pd.DataFrame({
        'Property': ['Density', 'API', 'Bbl/mt','Acidity', 'Sulphur', 'Hydrogen Sulphide', 'Mercaptan Sulphur', 'Viscosity-10', 'Viscosity50', 'Pour Point','Total Nitrogen', 'Nickel', 'Vanadium', 'Iron'],
        'Value': [850.0, 34.9, 7.412, 0.25, 0.15, 1.0, 15.0, 8.0, 3.0, -18.0, 0.09, 3.6, 0.5, 2.6],
        'Unit': ['kg/m3', 'API', 'bbl/mt', 'mg KOH/g', 'wt%', 'mg/kg', 'mg/kg','cSt', 'cSt', 'celcius', 'wt%', 'mg/kg', 'mg/kg', 'mg/kg']
        })

    # Light Ends
    df_ends = pd.DataFrame({
        'Component': ['Ethane', 'Propane', 'Iso-Butane', 'n-Butane'],
        'Yield_wt_percent': [0.0, 0.3, 0.4, 0.7],
        'Yield_vol_percent': [0.1, 0.5, 0.5, 1.0]
        })

    # TBP Distillation Curve
    df_tbp = pd.DataFrame({
        'Temperature_C': [80, 90, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580],
        'Yield_wt_percent': [7.4, 8.7, 10.2, 13.9, 18.3, 22.5, 26.0, 29.2, 32.9, 37.2, 42.2, 47.7, 53.1, 58.4, 63.3, 67.7, 71.7, 75.3, 78.6, 81.5, 84.1, 86.4, 88.4, 90.3, 91.9, 93.3, 94.5],
        'Yield_vol_percent':[9.8, 11.3, 13.0, 17.1, 21.9, 26.4, 30.2, 33.5, 37.2, 41.6, 46.6, 51.9, 57.3, 62.3, 67.0, 71.2, 74.9, 78.3, 81.2, 83.9, 86.2, 88.3, 90.2, 91.8, 93.2, 94.4, 95.4]
        })

    # TBP Cuts
    cuts_data = [
        {'Cut': 'LIGHT NAPHTHA', 'Range_C': '15-65', 'Yield_wt_percent': 4.5, 'Yield_vol_percent': 5.8, 'Density': 653, 'Sulphur': 0.00, 'RSH': 2, 'RON': 78.8, 'MON': 77.6, 'Naphthenes': 11.7, 'Aromatics': 1.3},
        {'Cut': 'HEAVY NAPHTHA', 'Range_C': '80-150', 'Yield_wt_percent': 13.0, 'Yield_vol_percent': 14.5, 'Density': 763, 'Sulphur': 0.00, 'RSH': 11, 'Naphthenes': 54.3, 'Aromatics': 13.2},
        {'Cut': 'KEROSENE', 'Range_C': '150-230', 'Yield_wt_percent': 14.5, 'Yield_vol_percent': 15.1, 'Density': 816, 'Sulphur': 0.02, 'RSH': 12, 'Smoke_Pt': 23, 'Acidity': 0.01, 'Cetane_Index': 33.5, 'Freeze_Pt': -62, 'Aromatics': 18.0, 'Visc_50C': 1.0, 'Flash_Point': 55.6},
        {'Cut': 'GASOIL', 'Range_C': '175-400', 'Yield_wt_percent': 50.1, 'Yield_vol_percent': 49.0, 'Density': 868, 'Sulphur': 0.13, 'Aniline_Pt': 63, 'Cetane_Index': 43.6, 'Cloud_Pt': -5, 'CFPP': -9, 'Pour_Pt': -14, 'Visc_50C': 3.1, 'Visc_100C': 1.4, 'UOP_K': 11.6, 'Flash_Point': 85.5},
        {'Cut': 'VACUUM DISTILLATE', 'Range_C': '375-550', 'Yield_wt_percent': 21.8, 'Yield_vol_percent': 19.8, 'Density': 936, 'Sulphur': 0.27, 'Conradson': 0.2, 'Aniline_Pt': 78, 'Ni': 0, 'Va': 0, 'Total_N': 0.16, 'BasN': 599, 'Pour_Pt': 39, 'Visc_100C': 10.9, 'Visc_150C': 3.6, 'UOP_K': 11.6},
        {'Cut': 'RESIDUE', 'Range_C': '>375', 'Yield_wt_percent': 29.2, 'Yield_vol_percent': 26.0, 'Density': 955, 'Sulphur': 0.33, 'Conradson': 3.8, 'Acidity': 0.6, 'Ni': 12, 'Va': 2, 'Total_N': 0.30, 'Pour_Pt': 14, 'Visc_100C': 24, 'Visc_150C': 6}
    ]

    df_cuts = pd.DataFrame(cuts_data)

    # ==========================================
    # 2. WRITE TO PARQUET DATASET
    # ==========================================
    output_dir = 'data/processed/bonny_light_assay_parquet'
    os.makedirs(output_dir, exist_ok=True)

    df_general.to_parquet(f'{output_dir}/01_general_properties.parquet', engine='pyarrow',
                          compression='snappy', index=False)
    df_ends.to_parquet(f'{output_dir}/02_light_ends.parquet', engine='pyarrow',
                       compression='snappy', index=False)
    df_tbp.to_parquet(f'{output_dir}/03_tbp_distillation.parquet', engine='pyarrow',
                       compression='snappy', index=False)
    df_cuts.to_parquet(f'{output_dir}/04_tbp_cuts.parquet', engine='pyarrow',
                       compression='snappy', index=False)

    print(f"Successfully generated Parquet dataset in directory: '{output_dir}/'")
    for file in os.listdir(output_dir):
        size_kb = os.path.getsize(f'{output_dir}/{file}') / 1024
        print(f" - {file}: {size_kb: .2f} KB")

generate_parquet_assay()



