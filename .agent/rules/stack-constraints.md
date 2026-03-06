---
activation: always
---

# Restricciones del Stack Tecnológico

Estas restricciones son **inmutables** y aplican a cualquier decisión arquitectónica del proyecto.

## Stack obligatorio

- **Lenguaje:** Python 3.11+
- **Framework de agente:** LiveKit Agents SDK (`livekit-agents`)
- **STT:** Amazon Transcribe Streaming via `livekit-plugins-aws` — NO usar wrappers custom
- **TTS:** Amazon Polly Neural via `livekit-plugins-aws` — NO usar wrappers custom
- **LLM:** Amazon Bedrock Claude 3.5 Sonnet via `livekit-plugins-aws`
- **VAD:** Silero via `livekit-plugins-silero`
- **Base de datos:** SQLite local — archivo en `data/deudores.db`
- **Servidor WebRTC:** LiveKit Cloud (free tier) — credenciales en `.env`
- **Cliente de audio:** meet.livekit.io en el navegador

## Prohibiciones absolutas

- **NO Docker** — El servidor WebRTC es LiveKit Cloud, no se necesita infraestructura local
- **NO Redis** — Usar `dict` en memoria para sesión
- **NO PostgreSQL** ni ninguna base de datos externa — Solo SQLite
- **NO frontend propio** — El cliente de audio es meet.livekit.io
- **NO wrappers custom** para STT/TTS — Usar `aws.STT()` y `aws.TTS()` directamente
- **NO servidores adicionales** — El proyecto corre con un solo `python main.py dev`

## Dependencias permitidas

```
livekit-agents>=0.12.0
livekit-plugins-silero>=0.6.0
livekit-plugins-aws>=0.1.0
boto3>=1.34.0
amazon-transcribe>=0.6.0
python-dotenv>=1.0.0
```

No agregar dependencias fuera de esta lista sin aprobación explícita del usuario.
