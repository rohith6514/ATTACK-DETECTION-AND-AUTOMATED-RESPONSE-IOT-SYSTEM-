from flask import Flask, render_template, jsonify, Response
import sqlite3
import csv
import io
from pathlib import Path

app = Flask(__name__)

# Database configuration
DATABASE = Path(__file__).resolve().parent / "database" / "iot_data.db"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# ==========================================
# MAIN DASHBOARD
# ==========================================

@app.route("/")
def dashboard():
    return render_template("index.html")


# ==========================================
# DASHBOARD API
# ==========================================

@app.route("/api/dashboard")
def dashboard_data():

    connection = get_db_connection()
    cursor = connection.cursor()

    total_messages = cursor.execute(
        "SELECT COUNT(*) FROM iot_logs"
    ).fetchone()[0]

    total_devices = cursor.execute(
        "SELECT COUNT(DISTINCT device_id) FROM iot_logs"
    ).fetchone()[0]

    total_alerts = cursor.execute(
        "SELECT COUNT(*) FROM security_alerts"
    ).fetchone()[0]

    critical_alerts = cursor.execute(
        "SELECT COUNT(*) FROM security_alerts WHERE severity = 'CRITICAL'"
    ).fetchone()[0]

    high_alerts = cursor.execute(
        "SELECT COUNT(*) FROM security_alerts WHERE severity = 'HIGH'"
    ).fetchone()[0]

    devices = cursor.execute("""
        SELECT *
        FROM iot_logs
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()

    alerts = cursor.execute("""
        SELECT *
        FROM security_alerts
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()

    connection.close()

    return jsonify({
        "total_messages": total_messages,
        "total_devices": total_devices,
        "total_alerts": total_alerts,
        "critical_alerts": critical_alerts,
        "high_alerts": high_alerts,
        "devices": [dict(row) for row in devices],
        "alerts": [dict(row) for row in alerts]
    })


# ==========================================
# FEATURE 1: SYSTEM HEALTH MONITORING
# ==========================================

@app.route("/api/health")
def system_health():

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        total_messages = cursor.execute(
            "SELECT COUNT(*) FROM iot_logs"
        ).fetchone()[0]

        total_alerts = cursor.execute(
            "SELECT COUNT(*) FROM security_alerts"
        ).fetchone()[0]

        connection.close()

        return jsonify({
            "system_status": "OPERATIONAL",
            "database_status": "CONNECTED",
            "total_messages": total_messages,
            "total_alerts": total_alerts
        })

    except Exception as error:

        return jsonify({
            "system_status": "ERROR",
            "database_status": "DISCONNECTED",
            "error": str(error)
        }), 500


# ==========================================
# FEATURE 2: EXPORT SECURITY ALERTS TO CSV
# ==========================================

@app.route("/api/export-alerts")
def export_alerts():

    connection = get_db_connection()
    cursor = connection.cursor()

    alerts = cursor.execute("""
        SELECT
            id,
            device_id,
            threat_type,
            severity,
            description,
            detected_at,
            status
        FROM security_alerts
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Alert ID",
        "Device ID",
        "Threat Type",
        "Severity",
        "Description",
        "Detected At",
        "Status"
    ])

    for alert in alerts:
        writer.writerow(list(alert))

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=IoT_Security_Alerts.csv"
        }
    )


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    print("\n==========================================")
    print("     IOT CYBERSECURITY MONITORING")
    print("==========================================")
    print("Dashboard:       http://127.0.0.1:5000")
    print("Dashboard API:   http://127.0.0.1:5000/api/dashboard")
    print("System Health:   http://127.0.0.1:5000/api/health")
    print("Export Alerts:   http://127.0.0.1:5000/api/export-alerts")
    print("==========================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )