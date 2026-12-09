from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from flask import send_file
from datetime import datetime
import tempfile

# Main Security Report (Reports Page)
def create_pdf_report(security_data, demo_info):

    import tempfile

    file_path = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ).name

    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph(
            "PulseIQ - Security Report",
            styles["Title"]
        )
    )
    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            f"""
            <b>Environment:</b> {demo_info['environment']}<br/>
            <b>Simulation ID:</b> {demo_info['simulation_id']}<br/>
            <b>Generated:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}<br/>
            """,
            styles["BodyText"]
        )
    )
    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            f"Security Score: {security_data['security_score']}",
            styles["Heading2"]
        )
    )

    content.append(
        Paragraph(
            f"System Status: {security_data['security_status']}",
            styles["BodyText"]
        )
    )
    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            f"Anomaly Detection Findings: {len(security_data['ml_anomalies'])}",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"Rule-Based Alerts: {len(security_data['rule_anomalies'])}",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"Audit Logs Analysed: {len(security_data['logs'])}",
            styles["BodyText"]
        )
    )
    content.append(Spacer(1, 20))

    content.append(
        Paragraph(
            "Security Recommendations:",
            styles["Heading2"]
        )
    )

    for recommendation in security_data["recommendations"][:10]:

        content.append(
            Paragraph(
                f"""
                <b>Affected User:</b> {recommendation.get('user_id','')}<br/>
                <b>Date:</b> {recommendation.get('date','')}<br/>
                <b>Source:</b> {recommendation.get('source','')}<br/>
                <b>Recommendation:</b> {recommendation.get('recommendation','')}
                """,
                styles["BodyText"]
            )
        )
        content.append(Spacer(1, 10))

    doc.build(content)
    return file_path


# Audit Log Export 
def create_log_report(logs, title):

    file_path = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ).name

    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()
    content = []

    content.append(
        Paragraph(
            f"PulseIQ - {title}",
            styles["Title"]
        )
    )
    content.append(Spacer(1,20))

    content.append(
        Paragraph(
            f"""
            <b>Generated:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}<br/>
            <b>Total Entries:</b> {len(logs)}
            """,
            styles["BodyText"]
        )
    )
    content.append(Spacer(1,20))

    for log in logs:

        # Works for both normal logs and anomaly findings
        text = f"""
        <b>User:</b> {log.get('user_id','')}<br/>
        <b>Role:</b> {log.get('role','')}<br/>
        <b>Date:</b> {log.get('date', log.get('timestamp',''))}<br/>
        <b>Files Accessed:</b> {log.get('files_opened',0)}<br/>
        <b>Unique Patients:</b> {log.get('unique_patients',0)}<br/>
        """

        if "anomaly_score" in log:
            text += f"""
            <b>Anomaly Score:</b> {log.get('anomaly_score')}<br/>
            """

        if "rule_reasons" in log:
            reasons = ", ".join(log.get("rule_reasons", []))

            text += f"""
            <b>Detection Reason:</b> {reasons}<br/>
            """

        if "patient_id" in log:
            text += f"""
            <b>Patient:</b> {log.get('patient_id')}<br/>
            """

        content.append(
            Paragraph(
                text,
                styles["BodyText"]
            )
        )
        content.append(Spacer(1,15))

    doc.build(content)

    return send_file(
        file_path,
        as_attachment=True,
        download_name=f"{title.replace(' ','_')}.pdf"
    )
