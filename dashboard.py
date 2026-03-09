"""
Dashboard server para monitoreo de llamadas de cobranza.
Sirve el dashboard HTML y expone APIs JSON para consultar logs.

Uso: python dashboard.py
Abrir: http://localhost:8080
"""

import json
import os
import sqlite3
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("DB_PATH", "data/deudores.db")
PORT = int(os.getenv("DASHBOARD_PORT", "8080"))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


class DashboardHandler(SimpleHTTPRequestHandler):
    """Handler HTTP que sirve archivos estaticos y APIs JSON."""

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "":
            self.serve_dashboard()
        elif path == "/api/stats":
            self.api_stats()
        elif path == "/api/calls":
            self.api_calls()
        elif path.startswith("/api/calls/") and path.endswith("/messages"):
            call_id = path.split("/")[3]
            self.api_messages(call_id)
        elif path == "/api/deudores":
            self.api_deudores()
        elif path == "/api/metrics":
            self.api_metrics()
        else:
            super().do_GET()

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False, default=str).encode("utf-8"))

    def serve_dashboard(self):
        try:
            with open("static/dashboard.html", "r", encoding="utf-8") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))
        except FileNotFoundError:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"dashboard.html no encontrado")

    def api_stats(self):
        conn = get_db()
        try:
            stats = {}
            stats["total_calls"] = conn.execute("SELECT COUNT(*) FROM call_logs").fetchone()[0]
            stats["completed"] = conn.execute("SELECT COUNT(*) FROM call_logs WHERE call_status='completed'").fetchone()[0]
            stats["answered"] = conn.execute("SELECT COUNT(*) FROM call_logs WHERE call_status='answered'").fetchone()[0]
            stats["failed"] = conn.execute("SELECT COUNT(*) FROM call_logs WHERE call_status='failed'").fetchone()[0]
            stats["voicemail"] = conn.execute("SELECT COUNT(*) FROM call_logs WHERE call_status='voicemail'").fetchone()[0]
            stats["ringing"] = conn.execute("SELECT COUNT(*) FROM call_logs WHERE call_status='ringing'").fetchone()[0]

            row = conn.execute("SELECT AVG(duration_seconds) FROM call_logs WHERE duration_seconds > 0").fetchone()
            stats["avg_duration"] = round(row[0] or 0, 1)

            stats["total_messages"] = conn.execute("SELECT COUNT(*) FROM conversation_messages").fetchone()[0]
            stats["acuerdos"] = conn.execute("SELECT COUNT(*) FROM acuerdos").fetchone()[0]

            stats["outbound"] = conn.execute("SELECT COUNT(*) FROM call_logs WHERE call_type='outbound'").fetchone()[0]
            stats["web"] = conn.execute("SELECT COUNT(*) FROM call_logs WHERE call_type='web'").fetchone()[0]

            self.send_json(stats)
        finally:
            conn.close()

    def api_calls(self):
        conn = get_db()
        try:
            rows = conn.execute("""
                SELECT cl.*, d.nombre as deudor_nombre,
                       (SELECT COUNT(*) FROM conversation_messages WHERE call_log_id = cl.id) as msg_count
                FROM call_logs cl
                LEFT JOIN deudores d ON cl.deudor_id = d.id
                ORDER BY cl.started_at DESC
                LIMIT 100
            """).fetchall()
            calls = [dict(r) for r in rows]
            self.send_json(calls)
        finally:
            conn.close()

    def api_messages(self, call_id):
        conn = get_db()
        try:
            rows = conn.execute(
                "SELECT * FROM conversation_messages WHERE call_log_id = ? ORDER BY timestamp ASC",
                (call_id,),
            ).fetchall()
            messages = [dict(r) for r in rows]
            self.send_json(messages)
        finally:
            conn.close()

    def api_deudores(self):
        conn = get_db()
        try:
            rows = conn.execute("""
                SELECT d.*,
                       (SELECT COUNT(*) FROM call_logs WHERE deudor_id = d.id) as total_llamadas,
                       (SELECT COUNT(*) FROM call_logs WHERE deudor_id = d.id AND call_status='completed') as completadas,
                       (SELECT COUNT(*) FROM acuerdos WHERE deudor_id = d.id) as acuerdos
                FROM deudores d ORDER BY d.id
            """).fetchall()
            self.send_json([dict(r) for r in rows])
        finally:
            conn.close()

    def api_metrics(self):
        conn = get_db()
        try:
            rows = conn.execute("""
                SELECT component,
                       COUNT(*) as total_events,
                       ROUND(AVG(latency_ms), 1) as avg_latency,
                       ROUND(MAX(latency_ms), 1) as max_latency,
                       ROUND(MIN(latency_ms), 1) as min_latency
                FROM component_metrics
                WHERE latency_ms > 0
                GROUP BY component
            """).fetchall()
            self.send_json([dict(r) for r in rows])
        finally:
            conn.close()

    def log_message(self, format, *args):
        """Silenciar logs de requests HTTP."""
        pass


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), DashboardHandler)
    print(f"\n{'='*50}")
    print(f"  DASHBOARD DE COBRANZAS")
    print(f"  http://localhost:{PORT}")
    print(f"{'='*50}\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard detenido.")
        server.server_close()
