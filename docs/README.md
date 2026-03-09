# 📚 Documentación Técnica — Agente Sofía

Documentación completa del agente de voz para cobranzas.

## Índice

| Documento | Descripción |
|-----------|-------------|
| [Instalación y Setup](setup.md) | Requisitos, instalación, configuración de credenciales |
| [Twilio + LiveKit SIP](sip-twilio.md) | Configuración de telefonía outbound paso a paso |
| [Base de Datos](database.md) | Schema completo, tablas, relaciones |
| [Herramientas del Agente](tools.md) | Referencia de las 7 function tools |
| [API del Dashboard](api.md) | Endpoints JSON, ejemplos de respuesta |
| [Dialer — Llamadas Outbound](dialer.md) | Uso del script de despacho de llamadas |
| [Prompt Engineering](prompt.md) | System prompt, reglas, personalización |

## Arquitectura

Ver [ARQUITECTURA.md](../ARQUITECTURA.md) para diagramas de flujo y descripción general del sistema.

## Quick Start

```bash
# 1. Instalar
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configurar .env con credenciales LiveKit + AWS + Trunk ID

# 3. Crear DB
python -c "import sqlite3; conn = sqlite3.connect('data/deudores.db'); conn.executescript(open('data/seed.sql').read()); conn.close()"

# 4. Ejecutar
python main.py dev           # Terminal 1: Agente
python dashboard.py          # Terminal 2: Dashboard → http://localhost:8080
python dialer.py --deudor deudor_001  # Terminal 3: Llamar
```
