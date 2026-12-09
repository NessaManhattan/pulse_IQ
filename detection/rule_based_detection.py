def detect_rule_based_anomalies(df):

    alerts = []

    for _, row in df.iterrows():
        reasons = []

        # Rule 1: Access outside normal hours
        if row["outside_hours"] == 1:
            reasons.append("Access outside normal working hours")

        # Rule 2: Too many exports
        if row["export_count"] > 20:
            reasons.append("Unusually high export activity")

        # Rule 3: Too many deletions
        if row["delete_count"] > 5:
            reasons.append("Mass deletion detected")

        # Rule 4: Too many shares
        if row["share_count"] > 5:
            reasons.append("Mass sharing detected")

        if reasons:
            alert = row.to_dict()
            alert["rule_reasons"] = reasons
            alerts.append(alert)

    return alerts
