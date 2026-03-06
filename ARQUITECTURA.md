# Arquitectura — Agente de Voz Sofía

## Diagrama General

```mermaid
flowchart TB
    subgraph Cliente["🌐 Navegador (meet.livekit.io)"]
        MIC["🎤 Micrófono"]
        SPK["🔊 Parlante"]
    end

    subgraph LK["☁️ LiveKit Cloud"]
        ROOM["Room WebRTC"]
    end

    subgraph Agent["🤖 Agente Sofía (main.py)"]
        direction TB
        VAD["Silero VAD\n(Detección de voz)"]
        STT["Amazon Transcribe\n(Voz → Texto)"]
        LLM["Amazon Bedrock\nNova Lite\n(Razonamiento + Tools)"]
        TTS["Amazon Polly\nVoz Lupe\n(Texto → Voz)"]
        TOOLS["Function Tools\n(tools.py)"]
        PROMPT["System Prompt\n(prompt.py)"]
        SESSION["CallSession\n(session.py)"]
    end

    subgraph DB["💾 SQLite"]
        DEUDORES["deudores"]
        ACUERDOS["acuerdos"]
        CALLBACKS["callbacks"]
    end

    MIC -->|Audio WebRTC| ROOM
    ROOM -->|Audio stream| VAD
    VAD -->|Voz detectada| STT
    STT -->|Texto en español| LLM
    PROMPT -->|Instrucciones + contexto| LLM
    LLM -->|Tool calls| TOOLS
    TOOLS -->|Queries| DB
    DB -->|Resultados| TOOLS
    TOOLS -->|Respuesta tool| LLM
    LLM -->|Texto respuesta| TTS
    TTS -->|Audio sintetizado| ROOM
    ROOM -->|Audio WebRTC| SPK
    SESSION -->|Carga deudor| DB
```

## Flujo de una Llamada

```mermaid
sequenceDiagram
    participant U as 👤 Deudor (Navegador)
    participant LK as ☁️ LiveKit Cloud
    participant A as 🤖 Agente Sofía
    participant AWS as ☁️ AWS Services
    participant DB as 💾 SQLite

    U->>LK: Conecta al Room
    LK->>A: Nuevo participante
    A->>DB: Cargar deudor (deudor_001)
    DB-->>A: Carlos Mendoza, S/1250, 45 días
    A->>AWS: TTS → "Hola Carlos..."
    AWS-->>LK: Audio saludo
    LK-->>U: 🔊 Escucha saludo

    U->>LK: 🎤 "Sí, soy yo"
    LK->>A: Audio stream
    A->>AWS: STT → Transcribir
    AWS-->>A: "Sí, soy yo"
    A->>AWS: LLM → Razonar respuesta
    AWS-->>A: "Pedir DNI"
    A->>AWS: TTS → Sintetizar
    AWS-->>LK: Audio
    LK-->>U: 🔊 "¿Últimos 4 del DNI?"

    U->>LK: 🎤 "4521"
    LK->>A: Audio
    A->>AWS: STT + LLM
    A->>DB: verify_dni("4521") ✅
    A->>AWS: TTS → "Verificado..."
    AWS-->>LK: Audio
    LK-->>U: 🔊 Info de deuda + planes
```

## Componentes

| Capa | Archivo | Responsabilidad |
|------|---------|-----------------|
| **Entrypoint** | `main.py` | Configura pipeline VAD→STT→LLM→TTS, conecta a LiveKit |
| **Prompt** | `prompt.py` | Inyecta datos del deudor en las instrucciones del agente |
| **Tools** | `tools.py` | 5 herramientas que el LLM puede invocar vía function calling |
| **Sesión** | `session.py` | Carga deudor, verificación DNI, estado de la llamada |
| **Datos** | `data/seed.sql` | Schema + datos de prueba |
