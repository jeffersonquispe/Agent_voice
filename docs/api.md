# API del Dashboard

Servidor HTTP en `dashboard.py`, puerto **8080** (configurable via `DASHBOARD_PORT` en `.env`).

## Endpoints

### `GET /` — Dashboard HTML

Sirve el archivo `static/dashboard.html`.

---

### `GET /api/stats` — Estadísticas generales

Resumen de KPIs para las tarjetas del dashboard.

**Respuesta:**
```json
{
  "total_calls": 15,
  "completed": 8,
  "answered": 2,
  "failed": 3,
  "voicemail": 1,
  "ringing": 1,
  "avg_duration": 45.3,
  "total_messages": 120,
  "acuerdos": 4,
  "outbound": 12,
  "web": 3
}
```

---

### `GET /api/calls` — Lista de llamadas

Últimas 100 llamadas con info del deudor y conteo de mensajes.

**Respuesta:**
```json
[
  {
    "id": 1,
    "deudor_id": "deudor_001",
    "deudor_nombre": "Jefferson Quispe",
    "room_name": "outbound-deudor_001-123456",
    "phone_number": "+51997456061",
    "call_type": "outbound",
    "call_status": "completed",
    "sip_status_code": null,
    "started_at": "2026-03-06T18:00:00",
    "answered_at": "2026-03-06T18:00:05",
    "ended_at": "2026-03-06T18:01:30",
    "duration_seconds": 85.2,
    "msg_count": 12
  }
]
```

---

### `GET /api/calls/{id}/messages` — Transcripción

Conversación completa de una llamada específica, ordenada cronológicamente.

**Respuesta:**
```json
[
  {
    "id": 1,
    "call_log_id": 1,
    "role": "agent",
    "content": "Buenas tardes Sr. Quispe, le hablo de FinanzaCorp.",
    "timestamp": "2026-03-06T18:00:06"
  },
  {
    "id": 2,
    "call_log_id": 1,
    "role": "user",
    "content": "Sí, dígame.",
    "timestamp": "2026-03-06T18:00:12"
  },
  {
    "id": 3,
    "call_log_id": 1,
    "role": "system",
    "content": "DNI verificado exitosamente",
    "timestamp": "2026-03-06T18:00:25"
  }
]
```

---

### `GET /api/deudores` — Lista de deudores

Deudores con sus estadísticas de llamadas y acuerdos.

**Respuesta:**
```json
[
  {
    "id": "deudor_001",
    "nombre": "Jefferson Quispe",
    "dni": "4521",
    "telefono": "+51997456061",
    "monto_total": 1250.0,
    "dias_mora": 45,
    "intentos_contacto": 2,
    "ultimo_pago": "2025-09-15",
    "total_llamadas": 5,
    "completadas": 3,
    "acuerdos": 1
  }
]
```

---

### `GET /api/metrics` — Métricas por componente

Latencia promedio, máxima y mínima por componente de audio.

**Respuesta:**
```json
[
  {
    "component": "stt",
    "total_events": 50,
    "avg_latency": 320.5,
    "max_latency": 580.0,
    "min_latency": 180.2
  },
  {
    "component": "llm",
    "total_events": 50,
    "avg_latency": 450.8,
    "max_latency": 1200.0,
    "min_latency": 250.0
  },
  {
    "component": "tts",
    "total_events": 50,
    "avg_latency": 150.3,
    "max_latency": 300.0,
    "min_latency": 80.5
  }
]
```

## Auto-refresh

El dashboard hace `fetch()` a todos los endpoints cada **10 segundos** automáticamente.
