CREATE TABLE IF NOT EXISTS deudores (
    id                TEXT PRIMARY KEY,
    nombre            TEXT,
    dni               TEXT,
    telefono          TEXT,
    monto_total       REAL,
    dias_mora         INTEGER,
    intentos_contacto INTEGER,
    ultimo_pago       TEXT
);

CREATE TABLE IF NOT EXISTS acuerdos (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    deudor_id         TEXT,
    tipo_plan         TEXT,
    monto_cuota       REAL,
    num_cuotas        INTEGER,
    fecha_primer_pago TEXT,
    created_at        TEXT
);

CREATE TABLE IF NOT EXISTS callbacks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    deudor_id  TEXT,
    fecha      TEXT,
    motivo     TEXT,
    created_at TEXT
);

INSERT INTO deudores VALUES
  ('deudor_001', 'Jefferson Quispe', '4521', '+51997456061', 1250.00, 45,  2, '2025-09-15'),
  ('deudor_002', 'Richard Yantas',     '1111', '+51968251296', 3400.50, 90,  5, NULL),
  ('deudor_003', 'Jorge Quispe',   '2271', '+51976543210', 780.00,  15,  1, '2025-11-01'),
  ('deudor_004', 'Maria Lopez',    '6693', '+51965432109', 5200.00, 120, 8, NULL),
  ('deudor_005', 'Pedro Salas',    '1147', '+51954321098', 950.75,  30,  3, '2025-10-20');

-- ============================================
-- Tablas de Logging y Seguimiento
-- ============================================

CREATE TABLE IF NOT EXISTS call_logs (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    deudor_id         TEXT,
    room_name         TEXT,
    phone_number      TEXT,
    call_type         TEXT,    -- 'outbound' | 'web'
    call_status       TEXT,    -- 'ringing' | 'answered' | 'failed' | 'completed' | 'voicemail'
    sip_status_code   INTEGER,
    error_message     TEXT,
    started_at        TEXT,
    answered_at       TEXT,
    ended_at          TEXT,
    duration_seconds  REAL
);

CREATE TABLE IF NOT EXISTS conversation_messages (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    call_log_id  INTEGER,
    role         TEXT,    -- 'agent' | 'user'
    content      TEXT,
    timestamp    TEXT,
    FOREIGN KEY (call_log_id) REFERENCES call_logs(id)
);

CREATE TABLE IF NOT EXISTS component_metrics (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    call_log_id   INTEGER,
    component     TEXT,    -- 'stt' | 'llm' | 'tts' | 'vad'
    event_type    TEXT,    -- 'start' | 'end' | 'error'
    latency_ms    REAL,
    metadata_json TEXT,
    timestamp     TEXT,
    FOREIGN KEY (call_log_id) REFERENCES call_logs(id)
);
