import os
import numpy as np
import pandas as pd

INPUT_FILE  = os.path.join("data", "raw_logs.csv")
OUTPUT_FILE = os.path.join("data", "features.csv")

OPEN_HOUR        = 8
LATE_CUTOFF_HOUR = 20

PATIENT_ACTIONS = {"view", "edit", "download", "export", "delete", "share"}

# 1. Load
def load_logs():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"'{INPUT_FILE}' not found — run generate_raw_logs.py first."
        )
    df = pd.read_csv(INPUT_FILE, sep=";", parse_dates=["timestamp"])
    print(f"Loaded {len(df)} raw log rows from {INPUT_FILE}")
    return df


def is_own_schedule(notes):
    if pd.isna(notes):
        return False
    return "own-schedule" in str(notes)

# Feature Engineering
def build_features(df):
    
    patient_df = df[
        df["action"].isin(PATIENT_ACTIONS) & df["patient_id"].notna()
    ].copy()

    patient_df["date"]   = patient_df["timestamp"].dt.date.astype(str)
    patient_df["is_own"] = patient_df["notes"].apply(is_own_schedule)

    rows = []

    for (user_id, date), group in patient_df.groupby(["user_id", "date"]):
        group      = group.sort_values("timestamp")
        timestamps = group["timestamp"].tolist()

        files_opened    = len(group)
        unique_patients = group["patient_id"].nunique()

        if len(timestamps) > 1:
            gaps = [
                (timestamps[i+1] - timestamps[i]).total_seconds()
                for i in range(len(timestamps) - 1)
            ]
            avg_time_between_sec = round(float(np.mean(gaps)), 1)
        else:
            avg_time_between_sec = 0.0

        outside_hours = int(any(
            t.hour < OPEN_HOUR or t.hour >= LATE_CUTOFF_HOUR
            for t in timestamps
        ))

        n_own = group["is_own"].sum()
        own_schedule_ratio = round(
            float(n_own) / files_opened, 3
        ) if files_opened > 0 else 0.0

        export_count = int((group["action"] == "export").sum())
        delete_count = int((group["action"] == "delete").sum())
        share_count  = int((group["action"] == "share").sum())

        role = group["role"].iloc[0]

        rows.append({
            "date":                  date,
            "user_id":               user_id,
            "role":                  role,
            "files_opened":          files_opened,
            "avg_time_between_sec":  avg_time_between_sec,
            "outside_hours":         outside_hours,
            "unique_patients":       unique_patients,
            "own_schedule_ratio":    own_schedule_ratio,
            "export_count":          export_count,
            "delete_count":          delete_count,
            "share_count":           share_count,
        })

    features_df = pd.DataFrame(rows)
    features_df = features_df.sort_values(["date", "user_id"]).reset_index(drop=True)
    return features_df


# Main Function
def main():
    print("Building features from raw logs...")

    df          = load_logs()
    features_df = build_features(df)

    features_df.to_csv(OUTPUT_FILE, index=False, sep=";")

    print(f"Done.")
    print(f"  {len(features_df)} user-day rows  ->  {OUTPUT_FILE}")
    print(f"\nFeature preview (first 5 rows):")
    print(features_df.head(5).to_string(index=False))
    print(f"\nRun isolation_forest.py next.")

if __name__ == "__main__":
    main()
