 
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, confusion_matrix

FEATURES_FILE = os.path.join("data", "features.csv")
TRUTH_FILE    = os.path.join("data", "_ground_truth.csv")
RESULTS_FILE  = os.path.join("data", "results.csv")

# The 8 features the model trains on
FEATURE_COLS = [
    "files_opened",
    "avg_time_between_sec",
    "outside_hours",
    "unique_patients",
    "own_schedule_ratio",
    "export_count",
    "delete_count",
    "share_count",
]

# Contamination = expected share of anomalies in the dataset
CONTAMINATION = 0.03

#anomalies = score > THRESHOLD
THRESHOLD = 0.51

def load_features():
    if not os.path.exists(FEATURES_FILE):
        raise FileNotFoundError(
            f"'{FEATURES_FILE}' not found — run build_features.py first."
        )
    df = pd.read_csv(FEATURES_FILE, sep=";")
    print(f"Loaded {len(df)} user-day rows from {FEATURES_FILE}")
    return df

def train(df):

    X = df[FEATURE_COLS]

    model = IsolationForest(
        n_estimators=200,       # number of trees in the forest
        contamination=CONTAMINATION,
        random_state=42,
    )
    model.fit(X)

    raw_scores = model.decision_function(X)
    # shift and flip: sklearn normal~+0.1, anomaly~-0.1 -> we map to 0-1
    # 0.5 - raw_score centres on 0.5; anomalies (negative raw) become > 0.5
    df["anomaly_score"] = np.round(0.5 - raw_scores, 4)

    # apply threshold from the config section above
    # score > THRESHOLD  ->  predicted anomaly (True)
    # score <= THRESHOLD ->  predicted normal  (False)
    df["predicted_anomaly"] = df["anomaly_score"] > THRESHOLD

    return df, model


def evaluate(df):
    if not os.path.exists(TRUTH_FILE):
        print("No ground truth file found — skipping evaluation.")
        print("(This is fine in a real deployment — there is no answer key.)")
        return df

    truth = pd.read_csv(TRUTH_FILE, sep=";")
    truth["is_true_anomaly"] = True

    df = df.merge(
        truth[["user_id", "date", "true_pattern", "is_true_anomaly"]],
        on=["user_id", "date"],
        how="left"
    )
    df["is_true_anomaly"] = df["is_true_anomaly"].fillna(False)
    df["true_pattern"]    = df["true_pattern"].fillna("normal")

    print("\n?? Evaluation against hidden ground truth ???????????????????????")
    print(f"Total user-days  : {len(df)}")
    print(f"True anomalies   : {df['is_true_anomaly'].sum()}")
    print(f"Model flagged    : {df['predicted_anomaly'].sum()}")

    print("\nClassification report:")
    print(classification_report(
        df["is_true_anomaly"].astype(bool),
        df["predicted_anomaly"].astype(bool),
        target_names=["normal", "anomaly"]
    ))

    print("Confusion matrix (rows=actual, cols=predicted):")
    cm = confusion_matrix(df["is_true_anomaly"].astype(bool), df["predicted_anomaly"].astype(bool))
    cm_df = pd.DataFrame(
        cm,
        index=["actual normal", "actual anomaly"],
        columns=["predicted normal", "predicted anomaly"]
    )
    print(cm_df.to_string())

    print("\nTrue anomaly days and whether the model caught them:")
    caught = df[df["is_true_anomaly"]][[
        "date", "user_id", "true_pattern",
        "anomaly_score", "predicted_anomaly"
    ]].sort_values("anomaly_score", ascending=False)
    print(caught.to_string(index=False))

    return df


# Main Function
def main():
    print("Training Isolation Forest...")

    df       = load_features()
    df, model = train(df)

    print(f"\nModel flagged {df['predicted_anomaly'].sum()} anomalous user-days")

    print("\nTop 10 most suspicious user-days (by anomaly score):")
    top = df.nlargest(10, "anomaly_score")[[
        "date", "user_id", "role",
        "files_opened", "avg_time_between_sec", "outside_hours",
        "own_schedule_ratio", "export_count", "delete_count", "share_count",
        "anomaly_score", "predicted_anomaly"
    ]]
    print(top.to_string(index=False))

    df = evaluate(df)

    df.to_csv(RESULTS_FILE, index=False, sep=";")
    print(f"\nFull results saved to {RESULTS_FILE}")
    print("Done.")

if __name__ == "__main__":
    main()
