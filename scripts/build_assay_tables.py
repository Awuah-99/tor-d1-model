import re 
import os
import pyarrow as pa
import pandas as pd
import pyarrow.parquet as pq

def generate_parquet_assay():
    # ==========================================
    # 1. DEFINE THE DATA
    # ==========================================

    # General Properties
    df_general = pd.DataFrame({
        'Property': ['Density', 'API', 'Bbl/mt','Acidity', 'Sulphur', 'Hydrogen Sulphide', 'Mercaptan Sulphur', 'Viscosity-10', 'Viscosity50', 'Pour Point','Total Nitrogen', 'Nickel', 'Vanadium', 'Iron'],
        'Value': [850.0, 34.9, 7.412, 0.26, 0.15, 1.0, 15.0, 8.0, 3.0, -18.0, 0.09, 3.6, 0.5, 2.6],
        'Unit': ['kg/m3', 'API', 'bbl/mt', 'mg KOH/g', 'wt%', 'mg/kg', 'mg/kg','cSt', 'cSt', 'celsius', 'wt%', 'mg/kg', 'mg/kg', 'mg/kg']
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
    # TBP Cuts: every row of "PROPERTIES OF TBP CUTS" in the assay (19 rows).
    # Columns follow the assay headers; a column is NaN where the assay gives no value.
    Y = ['Range_C', 'Yield_wt_percent', 'Yield_vol_percent', 'Density', 'Sulphur']
    cut_tables = {
        'LIGHT NAPHTHA': (Y + ['RSH', 'RON', 'MON', 'Naphthenes', 'Aromatics'], [
            ('15-65',   4.5,  5.8, 653, 0.00,  2, 78.8, 77.6, 11.7,  1.3),
            ('15-80',   6.1,  7.7, 669, 0.00,  4, 77.2, 75.8, 20.0,  3.7),
        ]),
        'HEAVY NAPHTHA': (Y + ['RSH', 'Naphthenes', 'Aromatics'], [
            ('80-150', 13.0, 14.5, 763, 0.00, 11, 54.3, 13.2),
            ('80-175', 17.8, 19.5, 772, 0.00, 11, 53.9, 13.8),
            ('100-150', 10.2, 11.2, 771, 0.00, 11, 54.8, 13.0),
        ]),
        'KEROSENE': (Y + ['RSH', 'Smoke_Pt', 'Acidity', 'Cetane_Index', 'Freeze_Pt', 'Aromatics', 'Visc_50C', 'Flash_Point'], [
            ('150-230', 14.5, 15.1, 816, 0.02, 12, 23, 0.01, 33.5, -62, 18.0, 1.0, 55.6),
            ('175-230',  9.7, 10.0, 826, 0.03, 12, 22, 0.01, 34.7, -56, 19.2, 1.1, 69.9),
            ('150-250', 19.2, 19.8, 824, 0.03, 12, 22, 0.01, 35.8, -56, 19.0, 1.1, 59.4),
        ]),
        'GASOIL': (Y + ['Aniline_Pt', 'Cetane_Index', 'Cloud_Pt', 'CFPP', 'Pour_Pt', 'Visc_50C', 'Visc_100C', 'UOP_K', 'Flash_Point'], [
            ('175-400', 50.1, 49.0, 868, 0.13, 63, 43.6, -5, -9, -14, 3.1, 1.4, 11.6,  85.5),
            ('230-400', 40.4, 39.0, 879, 0.15, 66, 45.6, -2, -4,  -6, 4.3, 1.7, 11.6, 106.2),
            ('230-375', 35.8, 34.7, 875, 0.14, 65, 45.2, -7, -9, -11, 3.7, 1.5, 11.5, 104.8),
        ]),
        'VACUUM DISTILLATE': (Y + ['Conradson', 'Aniline_Pt', 'Ni', 'Va', 'Total_N', 'BasN', 'Pour_Pt', 'Visc_100C', 'Visc_150C', 'UOP_K', 'Asp_C7'], [
            ('375-550', 21.8, 19.8, 936, 0.27, 0.2, 78, 0, 0, 0.16, 599, 39, 10.9, 3.6, 11.6, 0.0),
            ('375-565', 22.8, 20.6, 938, 0.28, 0.3, 78, 1, 0, 0.18, 630, 40, 11.7, 3.8, 11.6, 0.0),
            ('375-580', 23.7, 21.4, 940, 0.28, 0.4, 79, 1, 0, 0.19, 660, 41, 12.5, 4.0, 11.7, 0.0),
            ('400-580', 19.1, 17.2, 946, 0.30, 0.5, 80, 1, 0, 0.22, 760, 45, 16.8, 4.9, 11.7, 0.0),
        ]),
        'RESIDUE': (Y + ['Conradson', 'Acidity', 'Ni', 'Va', 'Total_N', 'Pour_Pt', 'Visc_100C', 'Visc_150C', 'Pene', 'Asp_C7'], [
            ('>375', 29.2, 26.0,  955, 0.33,  3.8, 0.6, 12, 2, 0.30, 14,   24,   6, None, 0.0),
            ('>550',  7.4,  6.2, 1015, 0.51, 14.3, 0.3, 48, 7, 0.71, 64, 1290,  84,   62, 0.0),
            ('>565',  6.4,  5.3, 1020, 0.53, 16.1, 0.2, 55, 7, 0.76, 68, 2160, 116,   44, 0.0),
            ('>580',  5.5,  4.6, 1026, 0.54, 18.1, 0.2, 62, 8, 0.80, 71, 3800, 165,   34, 0.0),
        ]),
    }
    frames = []
    for cut_name, (cols, rows) in cut_tables.items():
        frame = pd.DataFrame(rows, columns=cols)
        frame.insert(0, 'Cut', cut_name)
        frames.append(frame)
    df_cuts = pd.concat(frames, ignore_index=True)
    

    # Numeric cut limits for filtering and optimization; Tmax_C is NaN for open-ended residues.
    limits = df_cuts['Range_C'].str.extract(r'^(?P<lo>>?\d+)-?(?P<hi>\d*)$')
    df_cuts.insert(2, 'Tmin_C', limits['lo'].str.lstrip('>').astype(float))
    df_cuts.insert(3, 'Tmax_C', pd.to_numeric(limits['hi'], errors='coerce'))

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



