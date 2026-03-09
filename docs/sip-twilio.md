# Twilio + LiveKit SIP — Configuración de Telefonía

## Visión General

Para hacer llamadas telefónicas reales, MIA usa:
1. **Twilio Elastic SIP Trunk** — conecta a la red telefónica (PSTN)
2. **LiveKit SIP Bridge** — convierte audio SIP/RTP ↔ WebRTC

```
MIA → LiveKit → SIP Bridge → Twilio → Red Telefónica (PSTN) → Teléfono del Deudor
```

## Paso 1: Configurar Twilio

### 1.1 Crear cuenta y número

1. Ir a [twilio.com/try-twilio](https://www.twilio.com/try-twilio)
2. Comprar un número de teléfono con capacidad de voz
3. Habilitar **Geo Permissions** para Perú (+51):
   - Console → Voice → Settings → Geo Permissions → ✅ Peru

### 1.2 Crear Elastic SIP Trunk

1. Console → **Elastic SIP Trunking** → Manage → Create new trunk
2. Nombre: `LiveKit_Peru_Trunk`
3. En la pestaña **Termination**:
   - Copiar el **Termination SIP URI** (ej: `tu-trunk.pstn.twilio.com`)

### 1.3 Configurar autenticación

1. Console → Elastic SIP Trunking → **Authentication** → Credential Lists
2. Crear nueva lista de credenciales:
   - Username: `jeff_livekit`
   - Password: (tu password seguro)
3. En tu trunk → Termination → Authentication → seleccionar la lista creada

## Paso 2: Configurar LiveKit Cloud

### 2.1 Crear Outbound Trunk

1. Ir a [cloud.livekit.io](https://cloud.livekit.io) → **Telephony** → SIP Trunks
2. Click **Create new trunk** → seleccionar **Outbound**
3. En el editor JSON, pegar:

```json
{
  "name": "LiveKit_Peru_Trunk",
  "address": "tu-trunk.pstn.twilio.com",
  "numbers": ["+51XXXXXXXXX"],
  "authUsername": "jeff_livekit",
  "authPassword": "tu_password"
}
```

4. Click **Create**
5. Copiar el **Trunk ID** (formato `ST_xxxxxxxxxxxx`)

### 2.2 Configurar `.env`

```env
SIP_OUTBOUND_TRUNK_ID=ST_xxxxxxxxxxxx
```

## Paso 3: Verificar

```bash
# Terminal 1: Agente
python main.py dev

# Terminal 2: Llamar
python dialer.py --deudor deudor_001
```

Si funciona, verás en los logs del agente:
```
INFO - Modo: OUTBOUND SIP | Deudor: deudor_001
INFO - Marcando a +51997456061 via SIP trunk ST_xxx...
INFO - Llamada contestada por +51997456061
```

## Errores SIP Comunes

| Código | Error | Solución |
|--------|-------|----------|
| **403** | No International Permission | Habilitar Geo Permissions para Perú en Twilio |
| **408** | Request Timeout | Verificar que la dirección del trunk sea correcta (`.pstn.twilio.com`) |
| **480** | Temporarily Unavailable | El teléfono destino está apagado o sin señal |
| **486** | Busy Here | La línea está ocupada |
| **487** | Request Terminated | La llamada fue cancelada antes de contestar |
| **503** | Service Unavailable | Problema temporal de Twilio. Reintentar. |

## Formato de Números

Todos los números deben estar en formato **E.164**:
- Perú: `+51` + 9 dígitos → `+51997456061`
- No usar espacios, guiones ni paréntesis
