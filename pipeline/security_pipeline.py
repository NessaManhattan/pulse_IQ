import pandas as pd
from detection.recommendation_engine import generate_recommendations
from detection.security_score import calculate_security_score
from detection.rule_based_detection import detect_rule_based_anomalies
from detection.hash_chain import generate_hash_chain
from detection.isolation_forest import train, load_features

def run_security_pipeline():

    print("Running security pipeline...")

    # 1. Load Features
    features_df = load_features()

    # 2. Machine Learning Detection
    ml_results, model = train(features_df)

    ml_anomalies = ml_results[
        ml_results["predicted_anomaly"]
    ].to_dict("records")

    print("PIPELINE ML ANOMALIES:", len(ml_anomalies))

    if len(ml_anomalies) > 0:
        print("FIRST ML FINDING:")
        print(ml_anomalies[0])

    # 3. Rule-Based Detection
    rule_results = detect_rule_based_anomalies(
        features_df
    )

    print("PIPELINE RULE ANOMALIES:", len(rule_results))

    # 4. Hash Chain
    raw_logs = pd.read_csv(
        "data/raw_logs.csv",
        sep=";"
    )

    secured_logs = generate_hash_chain(raw_logs)

    print("PIPELINE LOGS:", len(secured_logs))

    # 5. Security Score
    security_result = calculate_security_score(
    ml_anomalies,
    rule_results,
    len(secured_logs)
    )

    # 6. Reccommendations
    recommendations = generate_recommendations(
    ml_anomalies,
    rule_results
    )

    # 7. Return to Flask
    return {
    "ml_anomalies": ml_anomalies,

    "rule_anomalies": rule_results,

    "logs": secured_logs,

    "total_audit_logs": len(secured_logs),

    "security_score": security_result["score"],

    "security_status": security_result["status"],

    "recommendations": recommendations,

    "total_users": features_df["user_id"].nunique(),

    "total_records": len(features_df)
    }
