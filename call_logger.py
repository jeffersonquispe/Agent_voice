"""
Modulo de logging persistente para llamadas de cobranza.
Registra eventos de llamada, conversaciones y metricas de componentes en SQLite.
"""

import os
import sqlite3
import time
from datetime import datetime


class CallLogger:
    """Logger persistente para una llamada individual."""

    def __init__(self, db_path: str = ""):
        self._db_path = db_path or os.getenv("DB_PATH", "data/deudores.db")
        self._call_log_id: int | None = None
        self._start_time: float = 0
        self._answer_time: float = 0

    @property
    def call_log_id(self) -> int | None:
        return self._call_log_id

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    # ---- Ciclo de vida de la llamada ----

    def log_call_start(
        self,
        deudor_id: str,
        room_name: str,
        call_type: str,
        phone_number: str = "",
    ) -> int:
        """Registra el inicio de una llamada. Retorna el call_log_id."""
        self._start_time = time.time()
        conn = self._conn()
        try:
            cursor = conn.execute(
                """INSERT INTO call_logs
                   (deudor_id, room_name, phone_number, call_type, call_status, started_at)
                   VALUES (?, ?, ?, ?, 'ringing', ?)""",
                (
                    deudor_id,
                    room_name,
                    phone_number,
                    call_type,
                    datetime.now().isoformat(),
                ),
            )
            conn.commit()
            self._call_log_id = cursor.lastrowid
            return self._call_log_id
        finally:
            conn.close()

    def log_call_answered(self) -> None:
        """Marca la llamada como contestada."""
        if not self._call_log_id:
            return
        self._answer_time = time.time()
        conn = self._conn()
        try:
            conn.execute(
                "UPDATE call_logs SET call_status = 'answered', answered_at = ? WHERE id = ?",
                (datetime.now().isoformat(), self._call_log_id),
            )
            conn.commit()
        finally:
            conn.close()

    def log_call_failed(self, sip_status_code: int = 0, error_message: str = "") -> None:
        """Marca la llamada como fallida."""
        if not self._call_log_id:
            return
        duration = time.time() - self._start_time if self._start_time else 0
        conn = self._conn()
        try:
            conn.execute(
                """UPDATE call_logs
                   SET call_status = 'failed', sip_status_code = ?, error_message = ?,
                       ended_at = ?, duration_seconds = ?
                   WHERE id = ?""",
                (
                    sip_status_code,
                    error_message,
                    datetime.now().isoformat(),
                    round(duration, 2),
                    self._call_log_id,
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def log_call_end(self, status: str = "completed") -> None:
        """Marca la llamada como finalizada con duracion."""
        if not self._call_log_id:
            return
        ref_time = self._answer_time or self._start_time
        duration = time.time() - ref_time if ref_time else 0
        conn = self._conn()
        try:
            conn.execute(
                """UPDATE call_logs
                   SET call_status = ?, ended_at = ?, duration_seconds = ?
                   WHERE id = ?""",
                (status, datetime.now().isoformat(), round(duration, 2), self._call_log_id),
            )
            conn.commit()
        finally:
            conn.close()

    # ---- Conversacion ----

    def log_message(self, role: str, content: str) -> None:
        """Registra un mensaje de conversacion (agent o user)."""
        if not self._call_log_id:
            return
        conn = self._conn()
        try:
            conn.execute(
                """INSERT INTO conversation_messages
                   (call_log_id, role, content, timestamp)
                   VALUES (?, ?, ?, ?)""",
                (self._call_log_id, role, content, datetime.now().isoformat()),
            )
            conn.commit()
        finally:
            conn.close()

    # ---- Metricas de componentes ----

    def log_component(
        self,
        component: str,
        event_type: str,
        latency_ms: float = 0,
        metadata_json: str = "",
    ) -> None:
        """Registra una metrica de componente (stt, llm, tts, vad)."""
        if not self._call_log_id:
            return
        conn = self._conn()
        try:
            conn.execute(
                """INSERT INTO component_metrics
                   (call_log_id, component, event_type, latency_ms, metadata_json, timestamp)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    self._call_log_id,
                    component,
                    event_type,
                    latency_ms,
                    metadata_json,
                    datetime.now().isoformat(),
                ),
            )
            conn.commit()
        finally:
            conn.close()
