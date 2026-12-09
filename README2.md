# Blockchain Security Semester Project - PulseIQ
PulseIQ is a prototype cyber security monitoring system for (small) healthcare providers.
The project demonstrates how machine learning and rule-based detection can be combined to identify suspicious behaviour within a dental practice.
Developed as part of the module B153 - Blockchain Security at HTW Berlin.

---

## Features
- Synthetic healthcare audit log generation
- Isolation Forest anomaly detection
- Rule-based security detection
- SHA-256 hash chain integrity verification
- Security health score
- Automatic recommendations
- Interactive Flask dashboard
- PDF security report generation
- One-click demo regeneration

---

## Project Structure
```
PulseIQ/
?
??? app.py
??? setup_demo.py
??? test_pipeline.py
??? README.md
??? LICENSE.md
??? requirements.txt
?
??? data/
?   ??? raw_logs.csv
?   ??? features.csv
?   ??? results.csv
?   ??? _ground_truth.csv
?   ??? demo_info.json
?
??? detection/
?   ??? hash_chain.py
?   ??? isolation_forest.py
?   ??? recommendation_engine.py
?   ??? rule_based_detection.py
?   ??? security_score.py
?
??? generators/
?   ??? build_features.py
?   ??? generate_raw_logs.py
?
??? pipeline/
?   ??? security_pipeline.py
?
??? report/
?   ??? pdf_report.py
?
??? static/
?   ??? css/
?   ??? icons/
?   ??? js/
?
??? templates/
    ??? anomalies.html
    ??? cards.html
    ??? index.html
    ??? logs.html
    ??? recommendations.html
    ??? reports.html
    ??? rule_alerts.html
    ??? security_guidance.html
    ??? sidebar.html
    ??? system_status.html
    ??? topbar.html
```
---

## Installation
Install the required packages:

```bash
pip install -r requirements.txt
```
---

## Generate Demo Data
```bash
py setup_demo.py
```

This creates
- synthetic audit logs
- machine learning features
- anomaly detection results
- demo information

---

## Start the Dashboard
```bash
py app.py
```
Open
```
http://127.0.0.1:5000
```
---

## Technologies
- Python
- Flask
- Pandas
- NumPy
- Scikit-learn
- ReportLab

---

## Detection Methods

### Machine Learning
Isolation Forest identifies unusual user behaviour such as
- excessive file access
- abnormal working hours
- suspicious activity patterns


### Rule-Based Detection
The rule engine detects
- access outside working hours
- mass exports
- mass deletions
- mass sharing


### Integrity Verification
Every audit log entry is secured using a SHA-256 hash chain to demonstrate tamper detection.

---

## Dashboard
The dashboard provides
- Security Health Score
- Anomaly Detection Findings
- Rule-Based Alerts
- Flagged Security Events
- Secure Audit Logs
- Security Recommendations
- PDF Report Export

---

## Disclaimer
This project is a university prototype developed for demonstration purposes.
No real patient information is processed. All data is synthetically generated.