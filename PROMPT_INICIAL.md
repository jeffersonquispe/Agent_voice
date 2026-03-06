# Prompt Inicial para Antigravity
> Pega este bloque en el chat de Antigravity para arrancar el proyecto.
> Antigravity generara un Implementation Plan. Revisalo antes de hacer Proceed.

---

## Pegar en Antigravity:

```
Construye un agente de voz conversacional en espanol para gestion de cobranzas.

STACK OBLIGATORIO (no cambiar):
- Python 3.11
- livekit-agents SDK con livekit-plugins-aws para STT y TTS
- LiveKit Cloud como servidor WebRTC (credenciales en .env, sin Docker)
- Amazon Transcribe Streaming para STT en espanol es-US
- Amazon Polly Neural voz Lupe para TTS
- Amazon Bedrock Claude 3.5 Sonnet para LLM con tool calling
- SQLite local para base de datos (sin PostgreSQL, sin Redis)
- El cliente de audio es el navegador via meet.livekit.io (sin frontend propio)

ARCHIVOS A CREAR:
- main.py (entrypoint del worker LiveKit)
- prompt.py (system prompt con inyeccion de contexto del deudor)
- tools.py (4 herramientas: get_debt_info, register_payment_plan, schedule_callback, escalate_to_human)
- session.py (CallSession con carga de deudor desde SQLite)
- data/seed.sql (schema + 5 deudores de prueba)
- .env.example
- requirements.txt

El agente se lanza con: python main.py dev
```

---

## Comentarios para el Implementation Plan (antes de Proceed)

Si el plan propone **Docker** → comentar:
> "Eliminar Docker completamente. El servidor WebRTC es LiveKit Cloud (free tier). Solo credenciales en .env."

Si el plan propone **Redis o base de datos externa** → comentar:
> "Reemplazar con SQLite local y dict en memoria para sesion. Sin servidores adicionales."

Si el plan propone **un frontend o cliente propio** → comentar:
> "No crear frontend. El cliente de audio es meet.livekit.io en el navegador."

Si el plan crea **wrappers custom para STT/TTS** → comentar:
> "Usar livekit-plugins-aws directamente: aws.STT() y aws.TTS(). Sin wrappers propios."
