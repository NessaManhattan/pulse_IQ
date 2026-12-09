from flask import Flask, render_template, send_file, redirect, url_for
import json
from pipeline.security_pipeline import run_security_pipeline
from report.pdf_report import create_pdf_report
from report.pdf_report import create_log_report
from setup_demo import create_demo
import os

app = Flask(__name__)

@app.route("/")
def home():

    # Run Security Pipeline
    security_data = run_security_pipeline()

    # Load Demo Info
    with open("data/demo_info.json", "r") as file:
        demo_info = json.load(file)

    return render_template(
        "index2.html",

        # Isolation Forest Findings
        ml_anomalies=security_data["ml_anomalies"],

        # Rule-Based Findings
        rule_anomalies=security_data["rule_anomalies"],

        # Security Score
        security_score=security_data["security_score"],
        security_status=security_data["security_status"],

        # Recommendations
        recommendations=security_data["recommendations"],

        # Hash Chain
        logs=security_data["logs"][:50],

        # Statistics
        total_users=security_data["total_users"],
        total_records=security_data["total_records"],

        # Demo Info
        demo_info=demo_info
    )

@app.route("/generate-report")
def generate_report():

    security_data = run_security_pipeline()

    with open("data/demo_info.json", "r") as file:
        demo_info = json.load(file)

    pdf_path = create_pdf_report(
        security_data,
        demo_info
    )

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name="Security_Report.pdf"
    )

@app.route("/generate-demo")
def generate_demo():

    print(">>> GENERATE DEMO BUTTON CLICKED")

    create_demo()

    print(">>> NEW DEMO CREATED")

    return redirect(url_for("home"))

@app.route("/export-all-logs")
def export_all_logs():

    security_data = run_security_pipeline()

    pdf = create_log_report(
        security_data["logs"],
        "Complete Audit Log"
    )

    return pdf

@app.route("/export-critical-logs")
def export_critical_logs():

    security_data = run_security_pipeline()

    critical_logs = []

    for anomaly in security_data["ml_anomalies"]:
        critical_logs.append(anomaly)

    for anomaly in security_data["rule_anomalies"]:
        critical_logs.append(anomaly)

    pdf = create_log_report(
        critical_logs,
        "Critical Security Findings"
    )

    return pdf

if __name__ == "__main__":
    app.run(debug=True)
