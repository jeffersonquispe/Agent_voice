# Arquitectura — Agente de Voz Sofía

## Visión General

Sofía es un agente de voz conversacional para cobranzas que opera sobre telefonía real (Twilio SIP) o navegador web. Procesa audio en tiempo real usando un pipeline de 4 componentes AWS, registra cada interacción en SQLite, y expone un dashboard web para monitoreo.

## Diagrama General del Sistema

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

    MAIN -->|Eventos de llamada| LOGGER
    LOGGER -->|INSERT| D2
    LOGGER -->|INSERT| D3
    LOGGER -->|INSERT| D4
    SESSION -->|Carga deudor| D1
    SERVER -->|SELECT| DB
    HTML -->|Fetch JSON| SERVER
```

---

## Pipeline de Audio (por turno de conversación)

```mermaid
sequenceDiagram
    participant U as 👤 Deudor
    participant VAD as 🔇 Silero VAD
    participant STT as 🎤 Amazon Transcribe
    participant LLM as 🧠 Amazon Bedrock
    participant TTS as 🔊 Amazon Polly
    participant U2 as 👤 Deudor

    Note over VAD: Escucha continua del audio

    U->>VAD: 🎤 Habla: "Quiero pagar en cuotas"
    Note over VAD: Detecta inicio de voz (speech_start)
    VAD->>STT: Audio del segmento de voz
    Note over VAD: Detecta fin de voz (speech_end)

    Note over STT: ⏱️ Latencia STT: ~200-500ms
    STT->>LLM: Texto: "Quiero pagar en cuotas"

    Note over LLM: ⏱️ Latencia LLM: ~300-800ms
    Note over LLM: Razona + decide si usar tools
    LLM->>LLM: Decide responder con opciones de pago

    LLM->>TTS: "Perfecto! Tenemos plan de 3 o 6 cuotas..."
    Note over TTS: ⏱️ Latencia TTS: ~100-300ms

    TTS->>U2: 🔊 Audio sintetizado
    Note over U2: Escucha la respuesta
```

### ¿Qué es la latencia?

**Latencia** es el tiempo que tarda cada componente en procesar su parte del trabajo. Se mide en milisegundos (ms).

| Componente | Qué mide la latencia | Rango típico |
|------------|---------------------|--------------|
| **VAD** (Voice Activity Detection) | Tiempo para detectar si hay voz humana en el audio | 10-50ms |
| **STT** (Speech-to-Text) | Tiempo para convertir la voz del deudor en texto | 200-500ms |
| **LLM** (Large Language Model) | Tiempo para que Bedrock procese el texto y genere una respuesta inteligente | 300-800ms |
| **TTS** (Text-to-Speech) | Tiempo para convertir la respuesta de texto en audio hablado | 100-300ms |

**¿Por qué importa?** Si la latencia total (STT + LLM + TTS) es alta, hay una pausa larga entre que el deudor habla y Sofía responde. Esto hace que la conversación se sienta lenta y poco natural. El dashboard muestra estas métricas para que puedas identificar cuellos de botella.

---

## Flujo Completo: Llamada Outbound (SIP)

```mermaid
sequenceDiagram
    participant OP as 👤 Operador
    participant DI as 📋 dialer.py
    participant LK as ☁️ LiveKit Cloud
    participant AG as 🤖 Sofía (main.py)
    participant TW as ☎️ Twilio SIP
    participant PH as 📱 Teléfono Deudor
    participant DB as 💾 SQLite
    participant AWS as ☁️ AWS

    Note over OP: Terminal: python dialer.py --deudor deudor_001

    OP->>DI: Ejecutar dialer
    DI->>DB: SELECT nombre, telefono FROM deudores
    DB-->>DI: Jefferson Quispe, +51997456061
    DI->>LK: create_dispatch(room, metadata)
    Note over DI: metadata = {"phone_number": "+51997456061", "deudor_id": "deudor_001"}

    LK->>AG: Job asignado al worker "sofia-cobranzas"
    AG->>DB: Cargar deudor + incrementar intentos_contacto
    AG->>DB: INSERT call_logs (status=ringing)

    AG->>LK: create_sip_participant(trunk, phone)
    LK->>TW: SIP INVITE → +51997456061
    TW->>PH: 📞 Ring ring...

    alt Deudor contesta
        PH-->>TW: Pickup
        TW-->>LK: 200 OK
        LK-->>AG: SIP participant conectado
        AG->>DB: UPDATE call_logs (status=answered)

        PH->>AG: 🎤 "¿Aló?"
        AG->>AWS: STT → Transcribir
        AWS-->>AG: "¿Aló?"
        AG->>DB: INSERT conversation_messages (user, "¿Aló?")
        AG->>AWS: LLM → Generar respuesta
        AWS-->>AG: Texto de respuesta
        AG->>AWS: TTS → Sintetizar audio
        AWS-->>PH: 🔊 "Buenas tardes Sr. Quispe..."
        AG->>DB: INSERT conversation_messages (agent, "Buenas tardes...")
        AG->>DB: INSERT component_metrics (stt, llm, tts latencias)

        Note over AG,PH: Conversación continúa...

        AG->>DB: UPDATE call_logs (status=completed, duration)
    else Deudor no contesta (timeout)
        TW-->>LK: 480 Temporarily Unavailable
        LK-->>AG: Error SIP 480
        AG->>DB: UPDATE call_logs (status=failed, sip_code=480)
    else Buzón de voz
        PH-->>AG: 🎤 "Deje su mensaje después del tono..."
        AG->>AG: LLM detecta buzón → usa tool detected_voicemail
        AG->>DB: UPDATE call_logs (status=voicemail)
        AG->>LK: delete_room (colgar)
    end
```

---

## Flujo Web (Navegador)

```mermaid
sequenceDiagram
    participant U as 👤 Deudor (Navegador)
    participant LK as ☁️ LiveKit Cloud
    participant AG as 🤖 Sofía (main.py)
    participant DB as 💾 SQLite
    participant AWS as ☁️ AWS

    U->>LK: Conecta al Room (agents-playground.livekit.io)
    LK->>AG: Nuevo participante en room
    AG->>DB: Cargar deudor_001
    AG->>DB: INSERT call_logs (type=web, status=answered)

    AG->>AWS: TTS → "Hola Jefferson, hablo de cobranzas..."
    AWS-->>U: 🔊 Saludo automático
    AG->>DB: INSERT conversation_messages (agent, saludo)

    U->>AG: 🎤 Responde
    Note over AG: Pipeline: VAD → STT → LLM → TTS
    AG->>DB: INSERT conversation_messages + component_metrics
```

---

## Dashboard — Arquitectura

```mermaid
flowchart LR
    subgraph Browser["🌐 Navegador"]
        HTML["dashboard.html"]
        JS["JavaScript fetch()"]
    end

    subgraph Server["🖥️ dashboard.py :8080"]
        API1["/api/stats"]
        API2["/api/calls"]
        API3["/api/calls/ID/messages"]
        API4["/api/deudores"]
        API5["/api/metrics"]
    end

    subgraph DB["💾 SQLite"]
        CL["call_logs"]
        CM["conversation_messages"]
        MET["component_metrics"]
        DEU["deudores"]
        ACU["acuerdos"]
    end

    JS -->|GET cada 10s| API1
    JS -->|GET| API2
    JS -->|GET on click| API3
    JS -->|GET| API4
    JS -->|GET| API5

    API1 -->|COUNT, AVG| CL
    API1 -->|COUNT| ACU
    API2 -->|SELECT + JOIN| CL
    API2 -->|COUNT msgs| CM
    API3 -->|SELECT| CM
    API4 -->|SELECT + COUNT| DEU
    API5 -->|AVG, MAX, MIN| MET
```

### APIs del Dashboard

| Endpoint | Datos | Uso |
|----------|-------|-----|
| `GET /api/stats` | Total llamadas, completadas, fallidas, acuerdos, duración promedio, mensajes | Tarjetas KPI del header |
| `GET /api/calls` | Lista de llamadas con estado, tipo, duración, count de mensajes | Tabla de historial |
| `GET /api/calls/{id}/messages` | Transcripción completa de una llamada | Panel lateral de conversación |
| `GET /api/deudores` | Deudores con conteo de llamadas y acuerdos | Tabla de deudores |
| `GET /api/metrics` | Latencia promedio/máxima por componente | Barras de latencia |

---

## Estructura de Archivos

```
cobranzas agent/
├── main.py              # Entrypoint: web + outbound SIP + logging hooks
├── dialer.py            # Despacha llamadas outbound via LiveKit Dispatch API
├── dashboard.py         # Servidor HTTP del dashboard (:8080)
├── call_logger.py       # Logger persistente: llamadas, mensajes, métricas
├── prompt.py            # System prompt con datos del deudor inyectados
├── tools.py             # 7 function tools del agente
├── session.py           # CallSession: carga deudor + verificación DNI
├── static/
│   └── dashboard.html   # UI del dashboard (dark theme, auto-refresh)
├── data/
│   ├── seed.sql         # Schema completo (6 tablas) + datos de prueba
│   └── deudores.db      # Base de datos SQLite (generada)
├── requirements.txt     # Dependencias Python
└── .env                 # Credenciales LiveKit + AWS + Trunk ID
```

## Herramientas del Agente

| # | Herramienta | Cuándo se usa | Qué registra |
|---|-------------|---------------|--------------|
| 1 | `get_debt_info` | Inicio o cuando necesita datos frescos | — |
| 2 | `verify_dni` | Verificación de identidad (paso obligatorio) | "DNI verificado exitosamente" |
| 3 | `register_payment_plan` | Después de que el deudor confirma un acuerdo | "Plan registrado: 3_cuotas..." |
| 4 | `schedule_callback` | Deudor pide ser contactado en otro momento | "Callback programado: fecha" |
| 5 | `escalate_to_human` | Amenazas legales o situaciones complejas | "Escalado a humano: motivo" |
| 6 | `end_call` | Conversación concluida naturalmente | Actualiza call_logs a "completed" |
| 7 | `detected_voicemail` | Detecta buzón de voz/contestadora | Actualiza call_logs a "voicemail" |
