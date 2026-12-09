# Testing Purpose: Backend
from pipeline.security_pipeline import run_security_pipeline
result = run_security_pipeline()

print("ML anomalies:")
print(len(result["ml_anomalies"]))

print("Rule anomalies:")
print(len(result["rule_anomalies"]))

print("Logs:")
print(len(result["logs"]))

