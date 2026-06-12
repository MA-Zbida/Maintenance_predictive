"""
Large Dataset Generator for AXIOM — Predictive Maintenance Platform
Generates a realistic, voluminous dataset: 20 machines × 1000 cycles each.
Run this once to populate data/ with heavy test data.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
NUM_MACHINES     = 10
CYCLES_PER_MACH  = 1000          # 10× larger than default (300)
WINDOW_SIZE      = 10            # feature-extraction window (cycles)
SEED             = 2024
BASE_DIR         = Path(__file__).parent
DATA_DIR         = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
# ─────────────────────────────────────────────────────────────────────────────

np.random.seed(SEED)

SENSOR_COLUMNS = ['température', 'vibration_x', 'vibration_y', 'vibration_z', 'pression', 'courant']
FEATURE_COLUMNS = ['RMS', 'Kurtosis', 'Peak_to_Peak', 'Skewness', 'Energy', 'Mean', 'Std']


# ── Machine-type profiles for variety ─────────────────────────────────────────
MACHINE_PROFILES = [
    {'temp_base': 25, 'temp_rise': 40, 'vib_base': 1.0, 'vib_exp': 2, 'press_base': 6},  # standard
    {'temp_base': 30, 'temp_rise': 55, 'vib_base': 1.5, 'vib_exp': 2.5, 'press_base': 7}, # hot process
    {'temp_base': 20, 'temp_rise': 30, 'vib_base': 0.8, 'vib_exp': 1.8, 'press_base': 5}, # light duty
    {'temp_base': 35, 'temp_rise': 45, 'vib_base': 2.0, 'vib_exp': 3,   'press_base': 8}, # heavy duty
]


def _kurtosis(data):
    mean = np.mean(data)
    m4 = np.mean((data - mean) ** 4)
    m2 = np.mean((data - mean) ** 2)
    return (m4 / (m2 ** 2)) - 3 if m2 > 0 else 0.0


def _skewness(data):
    mean = np.mean(data)
    m3 = np.mean((data - mean) ** 3)
    m2 = np.mean((data - mean) ** 2)
    return m3 / (m2 ** 1.5) if m2 > 0 else 0.0


def generate_large_raw_data():
    print(f"  [raw] Generating sensor data — {NUM_MACHINES} machines × {CYCLES_PER_MACH} cycles …")
    rows = []
    base_time = datetime(2023, 1, 1)

    for mid in range(1, NUM_MACHINES + 1):
        profile = MACHINE_PROFILES[(mid - 1) % len(MACHINE_PROFILES)]
        # Add machine-specific noise seed so each machine is unique
        np.random.seed(SEED + mid * 13)

        for cycle in range(CYCLES_PER_MACH):
            d = cycle / CYCLES_PER_MACH  # degradation in [0, 1]

            # Occasional random anomaly spike (1% probability)
            anomaly = np.random.random() < 0.01

            temp = (profile['temp_base']
                    + d * profile['temp_rise']
                    + np.random.normal(0, 2)
                    + (15 if anomaly else 0))

            vib_mag = profile['vib_base'] * (1 + d ** profile['vib_exp'] * 4)
            vib_x = np.random.normal(0, vib_mag) * (2 if anomaly else 1)
            vib_y = np.random.normal(0, vib_mag) * (1.5 if anomaly else 1)
            vib_z = np.random.normal(0, vib_mag)

            pressure = (profile['press_base']
                        + d * 2
                        + np.random.normal(0, 0.4)
                        + (3 if anomaly else 0))

            current = 10 + d * 3 + np.random.normal(0, 0.3)

            ts = base_time + timedelta(days=(mid - 1) * 120 + cycle // 10,
                                       hours=cycle % 10)
            rows.append({
                'machine_id': mid,
                'cycle': cycle,
                'timestamp': ts,
                'température': round(temp, 4),
                'vibration_x': round(vib_x, 6),
                'vibration_y': round(vib_y, 6),
                'vibration_z': round(vib_z, 6),
                'pression': round(pressure, 4),
                'courant': round(current, 4),
            })

    df = pd.DataFrame(rows)
    print(f"  [raw] {len(df):,} rows generated.")
    return df


def extract_large_features(df_raw):
    print(f"  [feat] Extracting features (window={WINDOW_SIZE}) …")
    feat_rows = []

    for mid in df_raw['machine_id'].unique():
        mdata = df_raw[df_raw['machine_id'] == mid].reset_index(drop=True)
        max_cycle = mdata['cycle'].max()

        for start in range(0, max_cycle - WINDOW_SIZE + 1, WINDOW_SIZE):
            window = mdata[(mdata['cycle'] >= start) & (mdata['cycle'] < start + WINDOW_SIZE)]
            if len(window) < 3:
                continue

            vibs = np.concatenate([
                window['vibration_x'].values,
                window['vibration_y'].values,
                window['vibration_z'].values,
            ])

            rul = max(max_cycle - start, 1)

            feat_rows.append({
                'machine_id': int(mid),
                'cycle': start,
                'RMS': round(float(np.sqrt(np.mean(vibs ** 2))), 6),
                'Kurtosis': round(float(_kurtosis(vibs)), 6),
                'Peak_to_Peak': round(float(np.ptp(vibs)), 6),
                'Skewness': round(float(_skewness(vibs)), 6),
                'Energy': round(float(np.sum(vibs ** 2)), 4),
                'Mean': round(float(np.mean(vibs)), 6),
                'Std': round(float(np.std(vibs)), 6),
                'RUL': int(rul),
                'temperature': round(float(window['température'].mean()), 4),
                'pressure': round(float(window['pression'].mean()), 4),
                'current': round(float(window['courant'].mean()), 4),
            })

    df = pd.DataFrame(feat_rows).sort_values(['machine_id', 'cycle']).reset_index(drop=True)
    print(f"  [feat] {len(df):,} feature rows generated.")
    return df


def main():
    print("=" * 60)
    print("  AXIOM — Large Dataset Generator")
    print(f"  Machines: {NUM_MACHINES}  |  Cycles/machine: {CYCLES_PER_MACH}")
    print("=" * 60)

    raw_df = generate_large_raw_data()
    feat_df = extract_large_features(raw_df)

    raw_path  = DATA_DIR / "raw_sensor_data.csv"
    feat_path = DATA_DIR / "features_data.csv"

    raw_df.to_csv(raw_path,  index=False, encoding='utf-8')
    feat_df.to_csv(feat_path, index=False, encoding='utf-8')

    print()
    print(f"  Saved → {raw_path}")
    print(f"  Saved → {feat_path}")
    print()
    print(f"  Raw data  : {len(raw_df):>8,} rows  × {raw_df.shape[1]} cols")
    print(f"  Features  : {len(feat_df):>8,} rows  × {feat_df.shape[1]} cols")
    print("=" * 60)
    print("  Done. Re-launch the AXIOM app to load the new dataset.")
    print("=" * 60)


if __name__ == "__main__":
    main()
