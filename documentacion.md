# 📚 Documentación Técnica — Agente de Voz Sofía

Agente de voz conversacional en español para gestión de cobranzas, con telefonía outbound (Twilio SIP), logging persistente y dashboard de monitoreo.

---

# 1. Instalación y Setup

## Requisitos

| Requisito | Versión | Propósito |
|-----------|---------|-----------|
| Python | 3.11+ | Runtime del agente |
| LiveKit Cloud | — | Infraestructura WebRTC + SIP bridge |
| AWS | — | Bedrock (LLM), Transcribe (STT), Polly (TTS) |
| Twilio | — | Elastic SIP Trunk para telefonía (opcional) |

## Instalar

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

### Paquetes

| Paquete | Uso |
|---------|-----|
| `livekit-agents` | Framework de agentes de voz |
| `livekit-api` | API HTTP para SIP participants y dispatches |
| `livekit-plugins-aws` | Plugins STT, LLM, TTS para AWS |
| `livekit-plugins-silero` | VAD (detección de voz) local |
| `boto3` | SDK de AWS |
| `python-dotenv` | Variables de entorno desde `.env` |

## Configurar `.env`

```env
# LiveKit Cloud
LIVEKIT_URL=wss://tu-proyecto.livekit.cloud
LIVEKIT_API_KEY=APIxxxxx
LIVEKIT_API_SECRET=tu_secret

# AWS
AWS_ACCESS_KEY_ID=AKIAxxxxx
AWS_SECRET_ACCESS_KEY=tu_secret
AWS_DEFAULT_REGION=us-east-1

# Bedrock
BEDROCK_MODEL_ID=amazon.nova-lite-v1:0

# Base de datos
DB_PATH=data/deudores.db

# Twilio SIP (para outbound)
SIP_OUTBOUND_TRUNK_ID=ST_xxxxxxxxx
```

### ¿Dónde obtener cada credencial?

| Variable | Dónde obtener |
|----------|---------------|
| `LIVEKIT_URL` | [cloud.livekit.io](https://cloud.livekit.io) → Settings → Keys |
| `LIVEKIT_API_KEY/SECRET` | Mismo lugar |
| `AWS_*` | AWS Console → IAM → Users → Security Credentials |
| `SIP_OUTBOUND_TRUNK_ID` | cloud.livekit.io → Telephony → SIP Trunks → Trunk ID |

### Permisos AWS necesarios

- `transcribe:StartStreamTranscription`
- `polly:SynthesizeSpeech`
- `bedrock:InvokeModel` (con modelo habilitado)

## Inicializar DB

```bash
python -c "import sqlite3; conn = sqlite3.connect('data/deudores.db'); conn.executescript(open('data/seed.sql').read()); conn.close()"
```

## Ejecutar

```bash
python main.py dev                     # Agente (obligatorio)
python dashboard.py                    # Dashboard → http://localhost:8080
python dialer.py --deudor deudor_001   # Llamar a un deudor
```

---

# 2. Arquitectura

## Diagrama General

```mermaid
flowchart TB
    subgraph Cliente["📞 Deudor"]
        TEL["Teléfono Celular"]
        WEB["Navegador Web"]
    end

    subgraph Twilio["☎️ Twilio"]
        SIP["Elastic SIP Trunk"]
    end

    subgraph LK["☁️ LiveKit Cloud"]
        ROOM["Room WebRTC"]
        SIPBRIDGE["SIP Bridge"]
        DISPATCH["Agent Dispatch"]
    end

    subgraph Agent["🤖 Agente Sofía"]
        direction TB
        MAIN["main.py — Entrypoint"]
        VAD["Silero VAD"]
        STT["Amazon Transcribe"]
        LLM["Amazon Bedrock Nova"]
        TTS["Amazon Polly Lupe"]
        TOOLS["tools.py — 7 herramientas"]
        PROMPT["prompt.py — Instrucciones"]
        SESSION["session.py — Estado"]
        LOGGER["call_logger.py — Registro"]
    end

    subgraph Dialer["📋 Dialer"]
        SCRIPT["dialer.py"]
    end

    subgraph Dashboard["📊 Dashboard"]
        SERVER["dashboard.py :8080"]
        HTML["dashboard.html"]
    end

    subgraph DB["💾 SQLite"]
        D1["deudores"]
        D2["call_logs"]
        D3["conversation_messages"]
        D4["component_metrics"]
        D5["acuerdos / callbacks"]
    end

    SCRIPT -->|Crea room + metadata| DISPATCH
    DISPATCH -->|Asigna job| MAIN
    TEL <-->|Llamada| SIP
    SIP <-->|SIP/RTP| SIPBRIDGE
    SIPBRIDGE <-->|Audio WebRTC| ROOM
    WEB <-->|Audio WebRTC| ROOM
    ROOM -->|Audio entrante| VAD
    VAD -->|Voz detectada| STT
    STT -->|Texto español| LLM
    PROMPT -->|Instrucciones| LLM
    LLM -->|Tool calls| TOOLS
    TOOLS -->|SQL| DB
    LLM -->|Texto respuesta| TTS
    TTS -->|Audio sintetizado| ROOM
    MAIN -->|Eventos| LOGGER
    LOGGER -->|INSERT| D2
    LOGGER -->|INSERT| D3
    LOGGER -->|INSERT| D4
    SESSION -->|Carga deudor| D1
    SERVER -->|SELECT| DB
    HTML -->|Fetch JSON| SERVER
```

## Pipeline de Audio

```mermaid
sequenceDiagram
    participant U as 👤 Deudor
    participant VAD as 🔇 Silero VAD
    participant STT as 🎤 Amazon Transcribe
    participant LLM as 🧠 Amazon Bedrock
    participant TTS as 🔊 Amazon Polly

    U->>VAD: 🎤 "Quiero pagar en cuotas"
    Note over VAD: Detecta voz (speech_start → speech_end)
    VAD->>STT: Audio del segmento
    Note over STT: ⏱️ Latencia: ~200-500ms
    STT->>LLM: Texto transcrito
    Note over LLM: ⏱️ Latencia: ~300-800ms
    LLM->>TTS: Texto de respuesta
    Note over TTS: ⏱️ Latencia: ~100-300ms
    TTS->>U: 🔊 Audio sintetizado
```

### ¿Qué es la latencia?

Tiempo que tarda cada componente en procesar su trabajo (en milisegundos).

| Componente | Qué mide | Rango típico |
|------------|----------|--------------|
| **VAD** | Detectar voz humana en el audio | 10-50ms |
| **STT** | Convertir voz del deudor en texto | 200-500ms |
| **LLM** | Procesar texto y generar respuesta inteligente | 300-800ms |
| **TTS** | Convertir respuesta de texto en audio hablado | 100-300ms |

Si la suma es alta, hay una pausa larga entre que el deudor habla y Sofía responde.

---

# 3. Flujo Outbound (SIP/Twilio)

```mermaid
sequenceDiagram
    participant OP as 👤 Operador
    participant DI as 📋 dialer.py
    participant LK as ☁️ LiveKit
    participant AG as 🤖 Sofía
    participant TW as ☎️ Twilio
    participant PH as 📱 Teléfono
    participant DB as 💾 SQLite

    OP->>DI: python dialer.py --deudor deudor_001
    DI->>DB: SELECT nombre, telefono
    DI->>LK: create_dispatch(metadata)

    LK->>AG: Job asignado
    AG->>DB: Cargar deudor + INSERT call_logs (ringing)
    AG->>LK: create_sip_participant(phone)
    LK->>TW: SIP INVITE
    TW->>PH: 📞 Ring...

    alt Contesta
        PH-->>AG: Audio conectado
        AG->>DB: UPDATE call_logs (answered)
        PH->>AG: 🎤 "¿Aló?"
        AG->>DB: INSERT conversation_messages
        AG->>PH: 🔊 "Buenas tardes Sr. Quispe..."
        AG->>DB: INSERT component_metrics (latencias)
        Note over AG,PH: Conversación...
        AG->>DB: UPDATE call_logs (completed)
    else No contesta
        TW-->>AG: SIP 480
        AG->>DB: UPDATE call_logs (failed, sip_code=480)
    else Buzón de voz
        AG->>DB: UPDATE call_logs (voicemail)
    end
```

## Flujo Web (Navegador)

```mermaid
sequenceDiagram
    participant U as 👤 Navegador
    participant LK as ☁️ LiveKit
    participant AG as 🤖 Sofía
    participant DB as 💾 SQLite

    U->>LK: Conecta al Room
    LK->>AG: Nuevo participante
    AG->>DB: Cargar deudor + INSERT call_logs (web)
    AG->>U: 🔊 "Hola Jefferson, hablo de cobranzas..."
    AG->>DB: INSERT conversation_messages
    Note over AG,U: Conversación con pipeline VAD → STT → LLM → TTS
```

---

# 4. Twilio SIP — Configuración

## Paso 1: Twilio

1. [console.twilio.com](https://console.twilio.com) → comprar número con voz
2. Voice → Settings → **Geo Permissions** → ✅ habilitar Perú
3. **Elastic SIP Trunking** → Create trunk → copiar **Termination SIP URI**
4. Authentication → Credential Lists → crear username + password

## Paso 2: LiveKit Cloud

1. [cloud.livekit.io](https://cloud.livekit.io) → Telephony → SIP Trunks → **Create** → Outbound
2. Pegar JSON:
```json
{
  "name": "LiveKit_Peru_Trunk",
  "address": "tu-trunk.pstn.twilio.com",
  "numbers": ["+51XXXXXXXXX"],
  "authUsername": "tu_usuario",
  "authPassword": "tu_password"
}
```
3. Copiar **Trunk ID** (`ST_xxxx`) → pegarlo en `.env`

## Errores SIP Comunes

| Código | Error | Solución |
|--------|-------|----------|
| **403** | No International Permission | Habilitar Geo Permissions para Perú en Twilio |
| **408** | Request Timeout | Verificar dirección del trunk (`.pstn.twilio.com`) |
| **480** | Temporarily Unavailable | Teléfono apagado o sin señal |
| **486** | Busy Here | Línea ocupada |
| **503** | Service Unavailable | Problema temporal de Twilio |

---

# 5. Base de Datos

## Diagrama ER

```mermaid
erDiagram
    deudores ||--o{ call_logs : "tiene"
    deudores ||--o{ acuerdos : "negocia"
    deudores ||--o{ callbacks : "programa"
    call_logs ||--o{ conversation_messages : "contiene"
    call_logs ||--o{ component_metrics : "mide"

    deudores {
        TEXT id PK
        TEXT nombre
        TEXT dni
        TEXT telefono
        REAL monto_total
        INTEGER dias_mora
        INTEGER intentos_contacto
        TEXT ultimo_pago
    }

    call_logs {
        INTEGER id PK
        TEXT deudor_id FK
        TEXT room_name
        TEXT phone_number
        TEXT call_type "outbound | web"
        TEXT call_status "ringing | answered | completed | failed | voicemail"
        INTEGER sip_status_code
        TEXT error_message
        TEXT started_at
        TEXT answered_at
        TEXT ended_at
        REAL duration_seconds
    }

    conversation_messages {
        INTEGER id PK
        INTEGER call_log_id FK
        TEXT role "agent | user | system"
        TEXT content
        TEXT timestamp
    }

    component_metrics {
        INTEGER id PK
        INTEGER call_log_id FK
        TEXT component "stt | llm | tts | vad"
        TEXT event_type
        REAL latency_ms
        TEXT metadata_json
        TEXT timestamp
    }

    acuerdos {
        INTEGER id PK
        TEXT deudor_id FK
        TEXT tipo_plan
        REAL monto_cuota
        INTEGER num_cuotas
        TEXT fecha_primer_pago
        TEXT created_at
    }

    callbacks {
        INTEGER id PK
        TEXT deudor_id FK
        TEXT fecha
        TEXT motivo
        TEXT created_at
    }
```

## Estados de Llamada

```mermaid
stateDiagram-v2
    [*] --> ringing : log_call_start()
    ringing --> answered : log_call_answered()
    ringing --> failed : log_call_failed()
    answered --> completed : end_call tool
    answered --> voicemail : detected_voicemail tool
```

## Queries Útiles

```sql
-- Últimas 10 llamadas
SELECT cl.id, d.nombre, cl.call_type, cl.call_status, cl.duration_seconds
FROM call_logs cl JOIN deudores d ON cl.deudor_id = d.id
ORDER BY cl.started_at DESC LIMIT 10;

-- Conversación completa
SELECT role, content, timestamp
FROM conversation_messages WHERE call_log_id = 1 ORDER BY timestamp;

-- Latencia promedio
SELECT component, ROUND(AVG(latency_ms),1) as avg_ms, COUNT(*) as eventos
FROM component_metrics GROUP BY component;

-- Tasa de éxito por deudor
SELECT d.nombre, COUNT(*) as total,
       SUM(CASE WHEN cl.call_status='completed' THEN 1 ELSE 0 END) as completadas
FROM call_logs cl JOIN deudores d ON cl.deudor_id = d.id GROUP BY d.id;
```

---

# 6. Herramientas del Agente

7 function tools invocadas automáticamente por el LLM via Bedrock.

```mermaid
sequenceDiagram
    participant U as 👤 Deudor
    participant LLM as 🧠 Bedrock
    participant T as 🔧 Tool
    participant DB as 💾 SQLite

    U->>LLM: "Mi DNI termina en 4521"
    LLM->>T: verify_dni("4521")
    T->>DB: Comparar
    DB-->>T: Match ✅
    T-->>LLM: {"verificado": true}
    LLM->>U: "Identidad verificada..."
```

| # | Tool | Parámetros | Cuándo usar | Log |
|---|------|-----------|-------------|-----|
| 1 | `get_debt_info` | — | Inicio o datos frescos | — |
| 2 | `verify_dni` | `ultimos_4_digitos` | **Obligatorio** antes de dar info (máx 2 intentos) | "DNI verificado" |
| 3 | `register_payment_plan` | `plan_type`, `num_cuotas`, `monto_cuota`, `fecha_primer_pago` | Después de confirmación verbal | "Plan registrado: ..." |
| 4 | `schedule_callback` | `fecha`, `motivo` | Deudor pide otro momento | "Callback programado" |
| 5 | `escalate_to_human` | `motivo` | Amenazas legales, abogado | "Escalado a humano" |
| 6 | `end_call` | `ctx` (auto) | Conversación terminada | status → completed |
| 7 | `detected_voicemail` | — | Buzón de voz detectado | status → voicemail |

### Planes de pago válidos

| Plan | Descripción |
|------|-------------|
| `pago_total` | Pago completo con 10% descuento |
| `3_cuotas` | 3 pagos mensuales iguales |
| `6_cuotas` | 6 pagos mensuales iguales |
| `promesa_pago` | Fecha compromiso para pago único |

---

# 7. API del Dashboard

Servidor HTTP en `dashboard.py`, puerto **8080**.

| Endpoint | Datos | Uso |
|----------|-------|-----|
| `GET /` | HTML | Dashboard principal |
| `GET /api/stats` | KPIs: total, completadas, fallidas, acuerdos, duración, mensajes | Tarjetas |
| `GET /api/calls` | Lista de llamadas (últimas 100) con JOIN a deudores | Tabla historial |
| `GET /api/calls/{id}/messages` | Transcripción completa: role + content + timestamp | Panel conversación |
| `GET /api/deudores` | Deudores + conteo de llamadas y acuerdos | Tabla deudores |
| `GET /api/metrics` | Latencia avg/max/min por componente | Barras de latencia |

Auto-refresh cada 10 segundos.

---

# 8. Dialer — Llamadas Outbound

```bash
python dialer.py --deudor deudor_001             # Un deudor
python dialer.py --deudor deudor_001 deudor_003   # Varios
python dialer.py --all                             # Todos
```

### Metadata enviada al dispatch

```json
{"phone_number": "+51997456061", "deudor_id": "deudor_001"}
```

`main.py` lee estos campos para saber a quién llamar y qué deudor cargar. Cada room se nombra `outbound-{deudor_id}-{6 dígitos}`. En lote, espera 2s entre llamadas.

**Requisitos:** agente corriendo (`python main.py dev`) + `SIP_OUTBOUND_TRUNK_ID` en `.env`

---

# 9. Prompt Engineering

El system prompt se construye en `prompt.py` inyectando datos del deudor:

### Estructura

1. **Identidad**: Sofía, agente de FinanzaCorp, tono profesional empático
2. **Contexto** (inyectado): nombre, deuda, días mora, intentos, último pago
3. **Flujo**: Saludo → Verificación DNI → Info deuda → Negociación → Cierre
4. **Planes**: pago_total, 3_cuotas, 6_cuotas, promesa_pago
5. **Reglas**: verificar DNI, confirmar antes de registrar, end_call al cerrar, nunca amenazar, escalar si menciona abogado

### Personalización

| Cambio | Dónde |
|--------|-------|
| Tono más formal/casual | `prompt.py` sección identidad |
| Nuevos planes de pago | `prompt.py` + `tools.py` |
| Nuevas reglas de negocio | `prompt.py` sección reglas |
| Nuevas herramientas | `tools.py` + `prompt.py` reglas |

---

# 10. Estructura del Proyecto

```
cobranzas agent/
├── main.py              # Entrypoint: web + outbound SIP + logging hooks
├── dialer.py            # Despacha llamadas outbound
├── dashboard.py         # Servidor HTTP del dashboard (:8080)
├── call_logger.py       # Logger persistente: llamadas, mensajes, métricas
├── prompt.py            # System prompt con datos del deudor
├── tools.py             # 7 function tools del agente
├── session.py           # CallSession: carga deudor + verificación DNI
├── static/
│   └── dashboard.html   # UI del dashboard (dark theme, auto-refresh 10s)
├── data/
│   ├── seed.sql         # Schema (6 tablas) + 5 deudores de prueba
│   └── deudores.db      # SQLite (generada)
├── docs/                # Documentación separada por tema
├── requirements.txt     # 7 dependencias Python
└── .env                 # Credenciales (no commitear)
```

## Deudores de Prueba

| ID | Nombre | DNI | Teléfono | Deuda | Mora |
|----|--------|-----|----------|-------|------|
| deudor_001 | Jefferson Quispe | 4521 | +51997456061 | S/ 1,250.00 | 45d |
| deudor_002 | Ana Torres | 8834 | +51987654321 | S/ 3,400.50 | 90d |
| deudor_003 | Jorge Quispe | 2271 | +51976543210 | S/ 780.00 | 15d |
| deudor_004 | María López | 6693 | +51965432109 | S/ 5,200.00 | 120d |
| deudor_005 | Pedro Salas | 1147 | +51954321098 | S/ 950.75 | 30d |
