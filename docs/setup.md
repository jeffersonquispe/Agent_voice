# Instalación y Setup

## Requisitos

| Requisito | Versión | Propósito |
|-----------|---------|-----------|
| Python | 3.11+ | Runtime del agente |
| LiveKit Cloud | — | Infraestructura WebRTC + SIP bridge |
| AWS | — | Bedrock (LLM), Transcribe (STT), Polly (TTS) |
| Twilio | — | Elastic SIP Trunk para telefonía (opcional) |

## 1. Clonar y crear entorno virtual

```bash
cd "cobranzas agent"
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

## 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paquetes principales

| Paquete | Uso |
|---------|-----|
| `livekit-agents` | Framework de agentes de voz |
| `livekit-api` | API HTTP para crear SIP participants y dispatches |
| `livekit-plugins-aws` | Plugins de STT, LLM, TTS para AWS |
| `livekit-plugins-silero` | VAD (Voice Activity Detection) local |
| `boto3` | SDK de AWS para acceso directo |
| `python-dotenv` | Carga de variables de entorno desde `.env` |

## 3. Configurar `.env`

```env
# === LiveKit Cloud ===
LIVEKIT_URL=wss://tu-proyecto.livekit.cloud
LIVEKIT_API_KEY=APIxxxxx
LIVEKIT_API_SECRET=tu_secret

# === AWS ===
AWS_ACCESS_KEY_ID=AKIAxxxxx
AWS_SECRET_ACCESS_KEY=tu_secret
AWS_DEFAULT_REGION=us-east-1

# === Bedrock ===
BEDROCK_MODEL_ID=amazon.nova-lite-v1:0

# === Base de datos ===
DB_PATH=data/deudores.db

# === Twilio SIP (para outbound) ===
SIP_OUTBOUND_TRUNK_ID=ST_xxxxxxxxx
```

### ¿Dónde obtener cada credencial?

| Variable | Dónde obtener |
|----------|---------------|
| `LIVEKIT_URL` | [cloud.livekit.io](https://cloud.livekit.io) → Settings → Keys |
| `LIVEKIT_API_KEY` | Mismo lugar que URL |
| `LIVEKIT_API_SECRET` | Mismo lugar que URL |
| `AWS_*` | [AWS Console](https://console.aws.amazon.com/iam) → IAM → Users → Security Credentials |
| `BEDROCK_MODEL_ID` | [Bedrock Console](https://console.aws.amazon.com/bedrock) → Model access |
| `SIP_OUTBOUND_TRUNK_ID` | [cloud.livekit.io](https://cloud.livekit.io) → Telephony → SIP Trunks → Trunk ID |

### Permisos AWS necesarios

El usuario IAM necesita acceso a:
- **Amazon Transcribe** — `transcribe:StartStreamTranscription`
- **Amazon Polly** — `polly:SynthesizeSpeech`
- **Amazon Bedrock** — `bedrock:InvokeModel` (con el modelo habilitado en Model Access)

## 4. Inicializar la base de datos

```bash
python -c "import sqlite3; conn = sqlite3.connect('data/deudores.db'); conn.executescript(open('data/seed.sql').read()); conn.close()"
```

> ⚠️ Si ya existe `data/deudores.db`, elimínala primero para recrear el schema:
> ```bash
> del data\deudores.db   # Windows
> rm data/deudores.db     # Linux/Mac
> ```

## 5. Verificar instalación

```bash
python -m py_compile main.py
python -m py_compile tools.py
python -m py_compile dialer.py
python -m py_compile dashboard.py
python -m py_compile call_logger.py
echo "Todo OK"
```

## 6. Ejecutar

```bash
# Agente (obligatorio)
python main.py dev

# Dashboard (opcional)
python dashboard.py

# Dialer para llamadas outbound (bajo demanda)
python dialer.py --deudor deudor_001
```
