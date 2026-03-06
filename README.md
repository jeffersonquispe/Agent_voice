# 🎙️ Agente de Voz para Cobranzas — Sofía

Agente de voz conversacional en español para gestión de cobranzas, construido con LiveKit Agents SDK y servicios de AWS.

## Stack Tecnológico

| Componente | Tecnología |
|------------|-----------|
| **Framework** | LiveKit Agents SDK v1.4.3 |
| **STT** | Amazon Transcribe Streaming (es-US) |
| **LLM** | Amazon Bedrock (Nova Lite) |
| **TTS** | Amazon Polly Neural (voz Lupe) |
| **VAD** | Silero VAD |
| **Base de datos** | SQLite local |
| **Cliente de audio** | Navegador (meet.livekit.io) |

## Requisitos Previos

- Python 3.11+
- Cuenta en [LiveKit Cloud](https://cloud.livekit.io) (URL, API Key, API Secret)
- Cuenta AWS con acceso a Bedrock, Transcribe y Polly
- Credenciales AWS (Access Key ID + Secret Access Key)

## Instalación

### 1. Crear entorno virtual

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Copiar el archivo de ejemplo y completar con tus credenciales:

```bash
cp .env.example .env
```

Editar `.env` con tus valores:

```env
# LiveKit Cloud
LIVEKIT_URL=wss://tu-proyecto.livekit.cloud
LIVEKIT_API_KEY=tu_api_key
LIVEKIT_API_SECRET=tu_api_secret

# AWS
AWS_ACCESS_KEY_ID=tu_access_key
AWS_SECRET_ACCESS_KEY=tu_secret_key
AWS_DEFAULT_REGION=us-east-1

# Bedrock
BEDROCK_MODEL_ID=amazon.nova-lite-v1:0

# Base de datos
DB_PATH=data/deudores.db
```

### 4. Inicializar la base de datos

```bash
# Windows (PowerShell)
.venv\Scripts\activate
python -c "import sqlite3; conn = sqlite3.connect('data/deudores.db'); conn.executescript(open('data/seed.sql').read()); conn.close(); print('DB creada')"
```

## Ejecución

```bash
python main.py dev
```

El agente se conectará a LiveKit Cloud y quedará esperando llamadas.

## Probar el Agente

1. Abre [agents-playground.livekit.io](https://agents-playground.livekit.io) en tu navegador
2. Ingresa tu `LIVEKIT_URL`, `API_KEY` y `API_SECRET`
3. Conéctate al room
4. Habla con Sofía — ella te saludará automáticamente

> Ver `CASUISTICA_PRUEBA.md` para guiones de prueba detallados.

## Estructura del Proyecto

```
cobranzas agent/
├── main.py              # Entrypoint del worker LiveKit
├── prompt.py            # System prompt con inyección de contexto
├── tools.py             # 5 herramientas: get_debt_info, register_payment_plan,
│                        #   schedule_callback, escalate_to_human, verify_dni
├── session.py           # CallSession: carga deudor desde SQLite
├── data/
│   ├── seed.sql         # Schema + 5 deudores de prueba
│   └── deudores.db      # Base de datos SQLite (generada)
├── requirements.txt
├── .env                 # Credenciales (no commitear)
└── .env.example         # Plantilla de credenciales
```

## Herramientas del Agente (Function Calling)

| Herramienta | Descripción |
|-------------|-------------|
| `get_debt_info` | Obtiene datos actualizados de la deuda |
| `verify_dni` | Verifica identidad con últimos 4 dígitos del DNI |
| `register_payment_plan` | Registra un plan de pago acordado |
| `schedule_callback` | Programa llamada de seguimiento |
| `escalate_to_human` | Escala a agente humano (amenazas/legal) |

## Deudores de Prueba

| ID | Nombre | DNI (4 dígitos) | Deuda | Días mora |
|----|--------|-----------------|-------|-----------|
| deudor_001 | Carlos Mendoza | 4521 | S/ 1,250.00 | 45 |
| deudor_002 | Ana Torres | 8834 | S/ 3,400.50 | 90 |
| deudor_003 | Jorge Quispe | 2271 | S/ 780.00 | 15 |
| deudor_004 | María López | 6693 | S/ 5,200.00 | 120 |
| deudor_005 | Pedro Salas | 1147 | S/ 950.75 | 30 |

## Solución de Problemas

### El agente no responde al hablar
- Verifica que las credenciales AWS en `.env` sean correctas
- Revisa los logs en la terminal por errores de Bedrock o Transcribe

### Error "Legacy model"
- Cambia `BEDROCK_MODEL_ID` en `.env` a un modelo activo (ej: `amazon.nova-lite-v1:0`)

### Error "UnrecognizedClientException"
- Las credenciales AWS no tienen permisos para Bedrock. Verifica los permisos IAM.
