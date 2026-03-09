# 🎙️ Agente de Voz para Cobranzas — Sofía

Agente de voz conversacional en español para gestión de cobranzas, construido con LiveKit Agents SDK y servicios de AWS. Soporta llamadas outbound vía Twilio SIP y modo web vía navegador.

## Stack Tecnológico

| Componente | Tecnología |
|------------|-----------|
| **Framework** | LiveKit Agents SDK |
| **STT** | Amazon Transcribe Streaming (es-US) |
| **LLM** | Amazon Bedrock (Nova Lite / Claude) |
| **TTS** | Amazon Polly Neural (voz Lupe) |
| **VAD** | Silero VAD |
| **Telefonía** | Twilio Elastic SIP Trunk + LiveKit SIP |
| **Base de datos** | SQLite local |
| **Cliente de audio** | Teléfono (outbound) / Navegador (web) |

## Requisitos Previos

- Python 3.11+
- Cuenta en [LiveKit Cloud](https://cloud.livekit.io) (URL, API Key, API Secret)
- Cuenta AWS con acceso a Bedrock, Transcribe y Polly
- Cuenta Twilio con Elastic SIP Trunk y número de teléfono (para llamadas outbound)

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

# Twilio SIP (LiveKit Outbound Trunk)
SIP_OUTBOUND_TRUNK_ID=ST_xxxx
```

### 4. Inicializar la base de datos

```bash
python -c "import sqlite3; conn = sqlite3.connect('data/deudores.db'); conn.executescript(open('data/seed.sql').read()); conn.close(); print('DB creada')"
```

> ⚠️ Si ya tenías la DB, elimínala primero para que se recree con la columna `telefono`:
> ```bash
> del data\deudores.db
> ```

## Configuración Twilio SIP (para llamadas outbound)

### Paso 1: Configurar Twilio

1. Inicia sesión en [console.twilio.com](https://console.twilio.com)
2. Compra un número de teléfono (o usa uno existente)
3. Ve a **Elastic SIP Trunking → Manage → Trunks** y crea un trunk
4. Configura **Termination**:
   - Copia el **Termination SIP URI** (ej: `tu-trunk.pstn.twilio.com`)
5. Configura **Authentication**:
   - Ve a **Credential Lists** y crea credenciales (username + password)
   - Asocia las credenciales al trunk en **Termination → Authentication → Credential Lists**

### Paso 2: Crear Outbound Trunk en LiveKit

1. Ve a [cloud.livekit.io](https://cloud.livekit.io) → **Telephony → SIP Trunks**
2. Haz clic en **Create new trunk**
3. Selecciona **Outbound** como dirección
4. En el editor JSON pega:

```json
{
  "name": "LiveKit_Peru_Trunk",
  "address": "jeff-perupstn.twilio.com",
  "numbers": ["+51997456061"],
  "authUsername": "jeff_livekit",
  "authPassword": "tu_password"
}
```

5. Haz clic en **Create**
6. Copia el **Trunk ID** (formato `ST_xxxx`) y pégalo en `.env` como `SIP_OUTBOUND_TRUNK_ID`

## Ejecución

### Modo Web (navegador)

```bash
python main.py dev
```

Luego abre [agents-playground.livekit.io](https://agents-playground.livekit.io) y conéctate.

### Modo Outbound (llamada telefónica)

**Terminal 1** — Ejecutar el agente:
```bash
python main.py dev
```

**Terminal 2** — Despachar llamadas:
```bash
# Llamar a un deudor específico
python dialer.py --deudor deudor_001

# Llamar a varios deudores
python dialer.py --deudor deudor_001 deudor_003

# Llamar a todos los deudores
python dialer.py --all
```

## Estructura del Proyecto

```
cobranzas agent/
├── main.py              # Entrypoint: web + outbound SIP
├── dialer.py            # Script para despachar llamadas outbound
├── prompt.py            # System prompt con inyección de contexto
├── tools.py             # 7 herramientas del agente
├── session.py           # CallSession: carga deudor desde SQLite
├── data/
│   ├── seed.sql         # Schema + 5 deudores con teléfonos
│   └── deudores.db      # Base de datos SQLite (generada)
├── requirements.txt
└── .env                 # Credenciales (no commitear)
```

## Herramientas del Agente (Function Calling)

| Herramienta | Descripción |
|-------------|-------------|
| `get_debt_info` | Obtiene datos actualizados de la deuda |
| `verify_dni` | Verifica identidad con últimos 4 dígitos del DNI |
| `register_payment_plan` | Registra un plan de pago acordado |
| `schedule_callback` | Programa llamada de seguimiento |
| `escalate_to_human` | Escala a agente humano (amenazas/legal) |
| `end_call` | Cuelga la llamada limpiamente |
| `detected_voicemail` | Detecta buzón de voz y cuelga |

## Deudores de Prueba

| ID | Nombre | DNI | Teléfono | Deuda | Días mora |
|----|--------|-----|----------|-------|-----------|
| deudor_001 | Carlos Mendoza | 4521 | +51997456061 | S/ 1,250.00 | 45 |
| deudor_002 | Ana Torres | 8834 | +51987654321 | S/ 3,400.50 | 90 |
| deudor_003 | Jorge Quispe | 2271 | +51976543210 | S/ 780.00 | 15 |
| deudor_004 | María López | 6693 | +51965432109 | S/ 5,200.00 | 120 |
| deudor_005 | Pedro Salas | 1147 | +51954321098 | S/ 950.75 | 30 |

## Solución de Problemas

### Error "SIP_OUTBOUND_TRUNK_ID no configurado"
- Crea el outbound trunk en LiveKit Cloud y copia el ID a `.env`

### La llamada no se conecta
- Verifica que el trunk Twilio tenga credenciales correctas
- Verifica que el número destino sea válido (formato E.164: `+51...`)
- Revisa logs del agente por errores SIP

### El agente no responde al hablar
- Verifica que las credenciales AWS en `.env` sean correctas
- Revisa los logs en la terminal por errores de Bedrock o Transcribe
