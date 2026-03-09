# Dialer — Llamadas Outbound

Script para despachar llamadas outbound a deudores via LiveKit Agent Dispatch API.

## Uso

```bash
# Llamar a un deudor específico
python dialer.py --deudor deudor_001

# Llamar a varios deudores
python dialer.py --deudor deudor_001 deudor_003 deudor_005

# Llamar a todos los deudores en la DB
python dialer.py --all
```

## ¿Cómo funciona?

```mermaid
sequenceDiagram
    participant OP as 👤 Operador
    participant DI as 📋 dialer.py
    participant DB as 💾 SQLite
    participant LK as ☁️ LiveKit Cloud
    participant AG as 🤖 Sofía

    OP->>DI: python dialer.py --deudor deudor_001
    DI->>DB: SELECT id, nombre, telefono FROM deudores
    DB-->>DI: Jefferson Quispe, +51997456061

    DI->>LK: create_dispatch(agent_name="sofia-cobranzas", room, metadata)
    Note over DI,LK: metadata = {"phone_number": "+51997456061", "deudor_id": "deudor_001"}

    LK->>AG: Asigna job al worker registrado
    AG->>AG: Lee metadata → modo OUTBOUND
    AG->>LK: create_sip_participant(phone)
    Note over AG: Llamada SIP al deudor
```

## Requisitos previos

1. El agente debe estar corriendo: `python main.py dev`
2. El `SIP_OUTBOUND_TRUNK_ID` debe estar configurado en `.env`
3. Los deudores deben tener `telefono` en la DB

## Metadata JSON

El dialer envía estos datos como JSON en el campo `metadata` del dispatch:

```json
{
  "phone_number": "+51997456061",
  "deudor_id": "deudor_001"
}
```

`main.py` lee estos campos para saber:
- **A quién llamar** (`phone_number` → `create_sip_participant`)
- **Qué deudor cargar** (`deudor_id` → `CallSession`)

## Llamadas en lote

Al usar `--all` o múltiples `--deudor`, el dialer espera **2 segundos** entre cada dispatch para evitar saturar el sistema.

## Nombres de room

Cada llamada crea un room con nombre único:
```
outbound-deudor_001-123456
```
Formato: `outbound-{deudor_id}-{6 dígitos aleatorios}`
