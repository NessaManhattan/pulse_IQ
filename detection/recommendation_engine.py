def generate_recommendations(
        ml_anomalies,
        rule_anomalies
):

    recommendations = []

    # Isolation Forest anomaly recommendations
    for anomaly in ml_anomalies:

        recommendation = {
            "user_id": anomaly["user_id"],
            "date": anomaly["date"],
            "source": "Automatic Anomaly Detection",
            "recommendation": ""
        }

        if anomaly["files_opened"] > 100:
            recommendation["recommendation"] = (
                "Investigate possible bulk patient record access. "
                "Review user permissions."
            )

        elif anomaly["outside_hours"] == 1:
            recommendation["recommendation"] = (
                "Verify whether after-hours access was authorized."
            )

        elif anomaly["export_count"] > 20:
            recommendation["recommendation"] = (
                "Review export activity and check for possible data leakage."
            )

        else:
            recommendation["recommendation"] = (
                "Review suspicious activity manually."
            )

        recommendations.append(recommendation)

    # Rule-Based Recommendations
    for alert in rule_anomalies:

        recommendation = {
            "user_id": alert["user_id"],
            "date": alert["date"],
            "source": "Rule-Based Detection",
            "recommendation": ""
        }

        reasons = alert["rule_reasons"]

        if "Mass deletion detected" in reasons:
            recommendation["recommendation"] = (
                "Check audit logs and verify deleted records."
            )

        elif "Mass sharing detected" in reasons:
            recommendation["recommendation"] = (
                "Review sharing permissions and external recipients."
            )

        elif "Unusually high export activity" in reasons:
            recommendation["recommendation"] = (
                "Investigate exports for possible data exfiltration."
            )

        elif "Access outside normal working hours" in reasons:
            recommendation["recommendation"] = (
                "Confirm authorization for unusual access time."
            )
        recommendations.append(recommendation)

    return recommendations
