def calculate_security_score(
    ml_anomalies,
    rule_anomalies,
    total_logs
):

    score = 100

    # 1. Isolation Forest Findings
    ml_penalty = len(ml_anomalies) * 1
    score -= ml_penalty

    # 2. Rule-Based Alerts
    # Rule alerts are stronger indicators.
    rule_penalty = len(rule_anomalies) * 2
    score -= rule_penalty

    # 3. Severity Weighting
    severity_penalty = 0

    for alert in rule_anomalies:

        reasons = alert.get("rule_reasons", [])

        for reason in reasons:

            reason = reason.lower()
            # Critical data manipulation
            if "mass deletion" in reason:
                severity_penalty += 3

            elif "mass sharing" in reason:
                severity_penalty += 3

            # Data exfiltration risk
            elif "export" in reason:
                severity_penalty += 2

            # Suspicious but lower impact
            elif "outside normal" in reason:
                severity_penalty += 1

    # Prevent severity from dominating the score
    severity_penalty = min(severity_penalty, 10)
    score -= severity_penalty

    # 4. Alert Rate Normalization
    total_alerts = (
        len(ml_anomalies)
        + len(rule_anomalies)
    )

    if total_logs > 0:
        alert_rate = (
            total_alerts / total_logs
        ) * 100
    else:
        alert_rate = 0

    rate_penalty = 0

    if alert_rate > 10:
        rate_penalty = 10

    elif alert_rate > 5:
        rate_penalty = 5

    elif alert_rate > 2:
        rate_penalty = 2

    score -= rate_penalty

    # 5. Keep Score Valid
    score = max(20, min(100, round(score)))

    # 6. Security Health Classification
    if score >= 90:
        status = "Excellent"

    elif score >= 75:
        status = "Healthy"

    elif score >= 60:
        status = "Warning"

    elif score >= 40:
        status = "Elevated Risk"

    else:
        status = "Critical"

    # 7. Return Results
    return {
        "score": score,
        "status": status,
        "ml_anomalies": len(ml_anomalies),
        "rule_alerts": len(rule_anomalies),
        "logs_checked": total_logs,
        "alert_rate": round(alert_rate, 2),

        "penalties": {
            "ml_penalty": ml_penalty,
            "rule_penalty": rule_penalty,
            "severity_penalty": severity_penalty,
            "rate_penalty": rate_penalty
        }
    }ss
