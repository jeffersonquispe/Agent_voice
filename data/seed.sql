CREATE TABLE IF NOT EXISTS deudores (
    id                TEXT PRIMARY KEY,
    nombre            TEXT,
    dni               TEXT,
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
  ('deudor_001', 'Carlos Mendoza', '4521', 1250.00, 45,  2, '2025-09-15'),
  ('deudor_002', 'Ana Torres',     '8834', 3400.50, 90,  5, NULL),
  ('deudor_003', 'Jorge Quispe',   '2271',  780.00, 15,  1, '2025-11-01'),
  ('deudor_004', 'Maria Lopez',    '6693', 5200.00, 120, 8, NULL),
  ('deudor_005', 'Pedro Salas',    '1147',  950.75, 30,  3, '2025-10-20');
