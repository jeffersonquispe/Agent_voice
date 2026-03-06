---
name: livekit-voice-agent
description: Construye y configura agentes de voz con LiveKit Agents SDK en Python. Usar cuando se trabaje con VoiceAssistant, VAD, conexion a rooms de LiveKit Cloud, function tools, o cualquier componente del pipeline de voz en tiempo real.
---

# Skill: LiveKit Voice Agent

Instrucciones para construir agentes de voz con el LiveKit Agents SDK.

## Patron base del entrypoint

Siempre estructurar el entrypoint de esta forma:

```python
from livekit.agents import WorkerOptions, cli, JobContext
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import silero, aws

async def entrypoint(ctx: JobContext):
    await ctx.connect()          # conectar al room PRIMERO
    # ... setup del agente ...
    assistant.start(ctx.room)
    await asyncio.sleep(1)       # esperar estabilizacion
    await assistant.say("...", allow_interruptions=True)

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
```

## Pipeline de voz: orden de los componentes

```
VAD (Silero) → STT (aws.STT) → LLM (aws.LLM) → TTS (aws.TTS)
```

Siempre instanciar en este orden dentro de VoiceAssistant:

```python
VoiceAssistant(
    vad=silero.VAD.load(),
    stt=aws.STT(language="es-US"),
    tts=aws.TTS(voice="Lupe"),
    llm=aws.LLM(model=MODEL_ID, system=SYSTEM_PROMPT),
    fnc_ctx=build_tool_functions(session),   # si hay tools
)
```

## Definicion de herramientas (function tools)

Usar siempre el decorador `@function_tool()` de livekit-agents.
Retornar siempre un `dict` con al menos `{"status": "ok"}`.

```python
from livekit.agents import function_tool, RunContext

@function_tool()
async def nombre_herramienta(
    context: RunContext,
    param1: str,
    param2: float,
) -> dict:
    """Descripcion clara de cuando el LLM debe usar esta herramienta."""
    # implementacion
    return {"status": "ok", "resultado": valor}
```

## Configuracion LiveKit Cloud via .env

```bash
LIVEKIT_URL=wss://tu-proyecto.livekit.cloud
LIVEKIT_API_KEY=APIxxxxxxxxxxxxxxxxx
LIVEKIT_API_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

El SDK lee estas variables automaticamente. No es necesario pasarlas explicitamente.

## Room metadata para contexto

Para pasar el ID del deudor al agente sin hardcodear:
```python
deudor_id = ctx.room.metadata or "deudor_001"
```

En el cliente (meet.livekit.io o SDK) se puede pasar metadata al crear el room.

## Como probar sin telefono

1. Correr `python main.py dev` en terminal
2. Abrir `meet.livekit.io` en el navegador
3. Ingresar URL, API Key y Secret del proyecto LiveKit Cloud
4. Room name: cualquier nombre (ej. `cobranza-test`)
5. Activar microfono → el agente conecta automaticamente al room

## Errores comunes

**El agente no conecta al room:**
Verificar que `LIVEKIT_URL` use `wss://` (no `ws://`) en produccion/cloud.

**El agente habla pero no escucha:**
Verificar que `silero.VAD.load()` esta incluido en VoiceAssistant.

**Las tools no se ejecutan:**
Verificar que `fnc_ctx` recibe una lista de funciones decoradas con `@function_tool()`.

**Audio con delay alto:**
Agregar `await asyncio.sleep(1)` antes del primer `assistant.say()`.
