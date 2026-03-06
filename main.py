import asyncio
import logging
import os
from dotenv import load_dotenv

from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm
from livekit.agents.voice import Agent, AgentSession
from livekit.plugins import aws, silero

from prompt import build_system_prompt
from session import CallSession
from tools import build_tool_functions

load_dotenv()
logger = logging.getLogger("cobranzas")
logging.basicConfig(level=logging.INFO)

class SofiaAgent(Agent):
    def __init__(self, instructions: str):
        super().__init__(instructions=instructions)

    async def on_enter(self) -> None:
        # Sofia assumes the session is already active
        # We trigger the first reply manually or let the turn detection handle it
        pass

async def entrypoint(ctx: JobContext):
    logger.info(f"Iniciando llamada en room: {ctx.room.name}")
    
    # El deudor_id suele venir en el metadata del room
    debtor_id = ctx.room.metadata or "deudor_001"
    
    # 1. Cargar sesión local
    call_session = CallSession(debtor_id)
    call_session.load()
    
    if not call_session.deudor:
        logger.error(f"Deudor {debtor_id} no cargado correctamente")
        await ctx.connect()
        return

    call_session.increment_contact_attempts()

    # 2. Conectar a LiveKit
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # 3. Configurar componentes — credenciales explícitas para DEV mode
    aws_key = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")
    aws_region = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

    # Asegurar que las vars estén en os.environ para el SDK de Transcribe
    if aws_key:
        os.environ["AWS_ACCESS_KEY_ID"] = aws_key
    if aws_secret:
        os.environ["AWS_SECRET_ACCESS_KEY"] = aws_secret
    os.environ["AWS_DEFAULT_REGION"] = aws_region

    vad = silero.VAD.load()
    stt = aws.STT(
        language="es-US",
        region=aws_region,
    )
    llm_model = aws.LLM(
        model=os.getenv("BEDROCK_MODEL_ID", "amazon.nova-lite-v1:0"),
        api_key=aws_key,
        api_secret=aws_secret,
        region=aws_region,
    )
    tts = aws.TTS(
        voice="Lupe",
        api_key=aws_key,
        api_secret=aws_secret,
        region=aws_region,
    )

    # 4. Herramientas
    tools = build_tool_functions(call_session)

    # 5. Sesión
    session = AgentSession(
        stt=stt,
        llm=llm_model,
        tts=tts,
        vad=vad,
        tools=tools
    )

    # 6. Iniciar
    system_prompt = build_system_prompt(call_session.deudor)
    await session.start(
        agent=SofiaAgent(system_prompt),
        room=ctx.room
    )
    
    logger.info("Sofía conectada")
    
    # Saludo inicial manual
    await asyncio.sleep(1)
    nombre = call_session.deudor.get('nombre', 'deudor')
    await session.say(
        f"Hola {nombre}, hablo de cobranzas de FinanzaCorp. ¿Cómo se encuentra hoy?",
        allow_interruptions=True
    )


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
