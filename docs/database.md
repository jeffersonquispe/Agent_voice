# Base de Datos — Schema Reference

SQLite local en `data/deudores.db`. Schema definido en `data/seed.sql`.

## Diagrama de Relaciones

```mermaid
erDiagram
    deudores ||--o{ call_logs : "tiene"
    deudores ||--o{ acuerdos : "negocia"
    deudores ||--o{ callbacks : "programa"
    call_logs ||--o{ conversation_messages : "contiene"
    call_logs ||--o{ component_metrics : "mide"

    deudores {
        TEXT id PK "deudor_001"
        TEXT nombre "Jefferson Quispe"
        TEXT dni "4521 (últimos 4)"
        TEXT telefono "+51997456061"
        REAL monto_total "1250.00"
        INTEGER dias_mora "45"
        INTEGER intentos_contacto "2"
        TEXT ultimo_pago "2025-09-15"
    }

    call_logs {
        INTEGER id PK "autoincrement"
        TEXT deudor_id FK "deudor_001"
        TEXT room_name "outbound-deudor_001-123456"
        TEXT phone_number "+51997456061"
        TEXT call_type "outbound | web"
        TEXT call_status "ringing | answered | completed | failed | voicemail"
        INTEGER sip_status_code "200, 408, 480..."
        TEXT error_message "descripción del error"
        TEXT started_at "ISO 8601"
        TEXT answered_at "ISO 8601"
        TEXT ended_at "ISO 8601"
        REAL duration_seconds "45.2"
    }

    conversation_messages {
        INTEGER id PK "autoincrement"
        INTEGER call_log_id FK "→ call_logs.id"
        TEXT role "agent | user | system"
        TEXT content "texto del mensaje"
        TEXT timestamp "ISO 8601"
    }

    component_metrics {
        INTEGER id PK "autoincrement"
        INTEGER call_log_id FK "→ call_logs.id"
        TEXT component "stt | llm | tts | vad"
        TEXT event_type "start | end | error"
        REAL latency_ms "350.5"
        TEXT metadata_json "JSON extra"
        TEXT timestamp "ISO 8601"
    }

    acuerdos {
        INTEGER id PK "autoincrement"
        TEXT deudor_id FK "deudor_001"
        TEXT tipo_plan "pago_total | 3_cuotas | 6_cuotas | promesa_pago"
        REAL monto_cuota "416.67"
        INTEGER num_cuotas "3"
        TEXT fecha_primer_pago "2026-04-01"
        TEXT created_at "ISO 8601"
    }

    callbacks {
        INTEGER id PK "autoincrement"
        TEXT deudor_id FK "deudor_001"
        TEXT fecha "2026-04-15"
        TEXT motivo "Pedir más tiempo"
        TEXT created_at "ISO 8601"
    }
```

## Estados de Llamada (`call_status`)

```mermaid
stateDiagram-v2
    [*] --> ringing : log_call_start()
    ringing --> answered : log_call_answered()
    ringing --> failed : log_call_failed()
    answered --> completed : end_call tool
    answered --> voicemail : detected_voicemail tool
    answered --> completed : usuario cuelga
```

| Estado | Descripción | Quién lo setea |
|--------|-------------|---------------|
| `ringing` | Llamada iniciada, esperando respuesta | `call_logger.log_call_start()` |
| `answered` | Deudor/navegador conectado | `call_logger.log_call_answered()` |
| `completed` | Conversación terminó normalmente | `end_call` tool o cierre de room |
| `failed` | Error SIP o técnico | `call_logger.log_call_failed()` |
| `voicemail` | Se detectó buzón de voz | `detected_voicemail` tool |

## Roles en `conversation_messages`

| Rol | Origen | Ejemplo |
|-----|--------|---------|
| `agent` | Texto que Sofía genera y habla | "Buenas tardes Sr. Quispe..." |
| `user` | Texto transcrito de lo que dice el deudor | "Quiero pagar en 3 cuotas" |
| `system` | Eventos de tools registrados internamente | "Plan registrado: 3_cuotas" |

## Queries útiles

```sql
-- Últimas 10 llamadas con duración
SELECT cl.id, d.nombre, cl.call_type, cl.call_status, 
       cl.duration_seconds, cl.started_at
FROM call_logs cl
JOIN deudores d ON cl.deudor_id = d.id
ORDER BY cl.started_at DESC LIMIT 10;

-- Conversación completa de una llamada
SELECT role, content, timestamp
FROM conversation_messages
WHERE call_log_id = 1
ORDER BY timestamp;

-- Latencia promedio por componente
SELECT component, 
       ROUND(AVG(latency_ms), 1) as avg_ms,
       ROUND(MAX(latency_ms), 1) as max_ms,
       COUNT(*) as eventos
FROM component_metrics
GROUP BY component;

-- Tasa de éxito por deudor
SELECT d.nombre,
       COUNT(*) as total,
       SUM(CASE WHEN cl.call_status = 'completed' THEN 1 ELSE 0 END) as completadas
FROM call_logs cl
JOIN deudores d ON cl.deudor_id = d.id
GROUP BY d.id;
```

## Recrear la DB

```bash
del data\deudores.db
python -c "import sqlite3; conn = sqlite3.connect('data/deudores.db'); conn.executescript(open('data/seed.sql').read()); conn.close()"
```
