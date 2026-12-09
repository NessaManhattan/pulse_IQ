import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker

# Configuration
import time
SEED = int(time.time())
random.seed(SEED)
np.random.seed(SEED)
print(f"Using seed: {SEED}  (save this number to reproduce this exact run)")

START_DATE       = datetime(2026, 1, 5)
NUM_DAYS         = 60
NUM_PATIENTS     = 250
ANOMALY_RATE     = 0.03        # Share of user-days that get a suspicious pattern

OPEN_HOUR        = 8
CLOSE_HOUR       = 18
LATE_CUTOFF_HOUR = 20
MIDNIGHT_END     = 4           # After-midnight window: 00:00–03:59

STAFF = [
    {"user_id": "DENTIST_01", "role": "dentist"},
    {"user_id": "NURSE_01",   "role": "nurse"},
    {"user_id": "NURSE_02",   "role": "nurse"},
    {"user_id": "NURSE_03",   "role": "nurse"},
    {"user_id": "NURSE_04",   "role": "nurse"},
]

PATIENT_IDS = [f"PAT_{i:04d}" for i in range(1, NUM_PATIENTS + 1)]
FILE_TYPES  = ["patient_record", "appointment_schedule", "xray", "billing"]

OUTPUT_DIR  = "data"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "raw_logs.csv")

# Kept Separately 
TRUTH_FILE  = os.path.join(OUTPUT_DIR, "_ground_truth.csv")


# Helpers
def working_days(start, n):
    days, d = [], start
    while len(days) < n:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    return days

def rand_ts(date, hour):
    return date.replace(
        hour=hour,
        minute=random.randint(0, 59),
        second=random.randint(0, 59),
        microsecond=0,
    )

def make_row(timestamp, user_id, role, action, patient_id, file_type, notes):
    """One raw log row — no anomaly fields anywhere."""
    return {
        "timestamp":  timestamp,
        "user_id":    user_id,
        "role":       role,
        "action":     action,
        "patient_id": patient_id,
        "file_type":  file_type,
        "notes":      notes,
    }

# Normal Day
def generate_normal_day(user, date):
    rows = []
    uid, role = user["user_id"], user["role"]

    # Login (with occasional retries per doctor's description)
    current  = rand_ts(date, OPEN_HOUR).replace(minute=random.randint(0, 30))
    attempts = np.random.choice([1, 2, 3], p=[0.80, 0.15, 0.05])
    for attempt in range(1, attempts + 1):
        rows.append(make_row(
            current, uid, role, "login", None, None,
            f"Login attempt {attempt}/{attempts} — {'ok' if attempt == attempts else 'failed'}"
        ))
        current += timedelta(seconds=random.randint(3, 12))

    # Patient File Access
    if role == "dentist":
        n_files   = np.random.randint(10, 21)
        own_ratio = np.random.uniform(0.90, 1.0)
        late_day  = random.random() < 0.15
    else:
        n_files   = np.random.randint(8, 16)
        own_ratio = np.random.uniform(0.85, 1.0)
        late_day  = False

    n_own   = int(round(n_files * own_ratio))
    n_other = n_files - n_own

    own_patients   = list(np.random.choice(PATIENT_IDS, size=n_own, replace=False))
    other_pool     = [p for p in PATIENT_IDS if p not in own_patients]
    other_patients = (
        list(np.random.choice(other_pool, size=n_other, replace=False))
        if n_other > 0 else []
    )
    day_patients = own_patients + other_patients
    random.shuffle(day_patients)
    own_set = set(own_patients)

    for i, patient_id in enumerate(day_patients):
        current += timedelta(minutes=random.randint(2, 12))

        # Insurance Card Read With Possible Retries
        if random.random() < 0.30:
            card_attempts = np.random.choice([1, 2, 3], p=[0.70, 0.20, 0.10])
            for ca in range(1, card_attempts + 1):
                rows.append(make_row(
                    current, uid, role,
                    "insurance_card_read", patient_id, None,
                    f"Card read attempt {ca}/{card_attempts}"
                ))
                current += timedelta(seconds=random.randint(3, 15))

        # Dentist may push last few files past close on a late day
        if late_day and i >= n_files - 3 and current.hour < CLOSE_HOUR:
            current = current.replace(
                hour=random.randint(CLOSE_HOUR, LATE_CUTOFF_HOUR - 1)
            )

        # Action Weights: view/edit/download are most common;
        # export/delete/share happen occasionally at low volume — not inherently bad
        action    = np.random.choice(
            ["view", "edit", "download", "export", "delete", "share"],
            p=[0.45, 0.25, 0.15, 0.08, 0.04, 0.03]
        )
        file_type = random.choice(FILE_TYPES)
        schedule  = "own-schedule" if patient_id in own_set else "off-schedule"

        rows.append(make_row(
            current, uid, role, action, patient_id, file_type,
            f"{uid} {action} {file_type} for {patient_id} ({schedule})"
        ))


    logout_hour = LATE_CUTOFF_HOUR - 1 if late_day else CLOSE_HOUR
    rows.append(make_row(
        rand_ts(date, logout_hour), uid, role,
        "logout", None, None, f"{uid} logged out"
    ))

    return rows


def pattern_bulk_access(user, date):
    """100-200 files in seconds — same action types, completely different speed."""
    uid, role = user["user_id"], user["role"]
    n       = random.randint(100, min(200, NUM_PATIENTS))
    current = rand_ts(date, random.randint(OPEN_HOUR, CLOSE_HOUR - 1))
    action  = random.choice(["view", "download", "export"])
    targets = list(np.random.choice(PATIENT_IDS, size=n, replace=False))
    rows    = []
    for p in targets:
        current += timedelta(seconds=random.randint(1, 4))
        rows.append(make_row(
            current, uid, role, action, p, "patient_record",
            f"{uid} {action} patient_record for {p}"
        ))
    return rows

def pattern_after_midnight(user, date):
    """Normal-looking actions — just happening at 01:00–03:59."""
    uid, role = user["user_id"], user["role"]
    n       = random.randint(5, 20)
    current = rand_ts(date, random.randint(0, MIDNIGHT_END - 1))
    action  = random.choice(["view", "edit", "download"])
    targets = list(np.random.choice(PATIENT_IDS, size=n, replace=False))
    rows    = []
    for p in targets:
        current += timedelta(minutes=random.randint(1, 4))
        rows.append(make_row(
            current, uid, role, action, p, "patient_record",
            f"{uid} {action} patient_record for {p}"
        ))
    return rows

def pattern_off_schedule(user, date):
    """20-40 files, but almost none are the person's own patients."""
    uid, role = user["user_id"], user["role"]
    n       = random.randint(20, 40)
    current = rand_ts(date, random.randint(OPEN_HOUR, CLOSE_HOUR - 1))
    targets = list(np.random.choice(PATIENT_IDS, size=n, replace=False))
    rows    = []
    for p in targets:
        current += timedelta(seconds=random.randint(10, 40))
        action = random.choice(["view", "edit"])
        rows.append(make_row(
            current, uid, role, action, p, "patient_record",
            # Note: no own-schedule marker — all off-schedule, but logs don't scream it
            f"{uid} {action} patient_record for {p} (off-schedule)"
        ))
    return rows

def pattern_mass_delete(user, date):
    """Delete is a valid action — but 5+ records in minutes is not."""
    uid, role = user["user_id"], user["role"]
    n       = random.randint(5, 8)
    current = rand_ts(date, random.randint(OPEN_HOUR, CLOSE_HOUR - 1))
    targets = list(np.random.choice(PATIENT_IDS, size=n, replace=False))
    rows    = []
    for p in targets:
        current += timedelta(minutes=random.randint(1, 3))
        rows.append(make_row(
            current, uid, role, "delete", p, "patient_record",
            f"{uid} delete patient_record for {p}"
        ))
    return rows

def pattern_mass_share(user, date):
    """Share is legitimate for referrals — but 5+ in one session is unusual."""
    uid, role = user["user_id"], user["role"]
    n       = random.randint(5, 8)
    current = rand_ts(date, random.randint(OPEN_HOUR, CLOSE_HOUR - 1))
    targets = list(np.random.choice(PATIENT_IDS, size=n, replace=False))
    rows    = []
    for p in targets:
        current += timedelta(minutes=random.randint(1, 5))
        rows.append(make_row(
            current, uid, role, "share", p, "patient_record",
            f"{uid} share patient_record for {p}"
        ))
    return rows

SUSPICIOUS_PATTERNS = [
    ("bulk_access",    pattern_bulk_access),
    ("after_midnight", pattern_after_midnight),
    ("off_schedule",   pattern_off_schedule),
    ("mass_delete",    pattern_mass_delete),
    ("mass_share",     pattern_mass_share),
]


def main():
    print("Generating raw access logs...")

    days = working_days(START_DATE, NUM_DAYS)

    all_pairs   = [(u["user_id"], d) for u in STAFF for d in days]
    n_anomalies = max(5, int(len(all_pairs) * ANOMALY_RATE))
    chosen      = random.sample(all_pairs, n_anomalies)
    pattern_map = {pair: random.choice(SUSPICIOUS_PATTERNS) for pair in chosen}

    all_rows   = []
    truth_rows = []   # Saved separately, never mixed into logs

    for user in STAFF:
        for date in days:
            key = (user["user_id"], date)

            if key in pattern_map:
                label, fn = pattern_map[key]
                rows = fn(user, date)

                truth_rows.append({
                    "user_id":      user["user_id"],
                    "date":         date.strftime("%Y-%m-%d"),
                    "true_pattern": label,
                })
            else:
                rows = generate_normal_day(user, date)

            all_rows.extend(rows)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Raw Logs — No Labels
    df = pd.DataFrame(all_rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    df.to_csv(OUTPUT_FILE, index=False, sep=";")

    # Ground truth — saved separately, never shown to the model
    truth_df = pd.DataFrame(truth_rows)
    truth_df.to_csv(TRUTH_FILE, index=False, sep=";")

    print(f"Done.")
    print(f"  {len(df)} raw log rows  ->  {OUTPUT_FILE}")
    print(f"  {len(truth_df)} labelled days  ->  {TRUTH_FILE}  (hidden from model)")
    print(f"\nRun build_features.py next.")

if __name__ == "__main__":
    main()
