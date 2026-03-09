import asyncio
import json
import logging
import os
import time
from dotenv import load_dotenv

from livekit import api
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm, get_job_context
from livekit.agents.voice import Agent, AgentSession
from livekit.plugins import aws, silero

from call_logger import CallLogger
from prompt import build_system_prompt
from session import CallSession
from tools import build_tool_functions

load_dotenv()
logger = logging.getLogger("cobranzas")
logging.basicConfig(level=logging.INFO)


async def hangup_call():
    """Cuelga la llamada eliminando el room de LiveKit."""
    ctx = get_job_context()
    if ctx is None:
        return
    await ctx.api.room.delete_room(
        api.DeleteRoomRequest(room=ctx.room.name)
    )


class SofiaAgent(Agent):
    def __init__(self, instructions: str):
        super().__init__(instructions=instructions)

    async def on_enter(self) -> None:
        pass


async def entrypoint(ctx: JobContext):
    logger.info(f"Iniciando llamada en room: {ctx.room.name}")

    # ---- Determinar modo: outbound (SIP) o web (meet.livekit.io) ----
    phone_number = None
    debtor_id = "deudor_001"

    if ctx.job.metadata:
        try:
            meta = json.loads(ctx.job.metadata)
            phone_number = meta.get("phone_number")
            debtor_id = meta.get("deudor_id", debtor_id)
        except json.JSONDecodeError:
            debtor_id = ctx.job.metadata

    is_outbound = phone_number is not None
    call_type = "outbound" if is_outbound else "web"
    logger.info(f"Modo: {call_type.upper()} | Deudor: {debtor_id}")

    # 1. Cargar sesion local
    call_session = CallSession(debtor_id)
    call_session.load()

    if not call_session.deudor:
        logger.error(f"Deudor {debtor_id} no cargado correctamente")
        await ctx.connect()
        return

    call_session.increment_contact_attempts()

    # 2. Iniciar logging
    call_log = CallLogger()
    call_log.log_call_start(
        deudor_id=debtor_id,
        room_name=ctx.room.name,
        call_type=call_type,
        phone_number=phone_number or "",
    )

    # 3. Conectar a LiveKit
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # 4. Si es outbound, crear SIP participant (marcar al deudor)
    if is_outbound:
        sip_trunk_id = os.getenv("SIP_OUTBOUND_TRUNK_ID", "")
        if not sip_trunk_id or sip_trunk_id == "ST_xxxx":
            logger.error("SIP_OUTBOUND_TRUNK_ID no configurado en .env")
            call_log.log_call_failed(0, "SIP_OUTBOUND_TRUNK_ID no configurado")
            return

        logger.info(f"Marcando a {phone_number} via SIP trunk {sip_trunk_id}...")
        try:
            await ctx.api.sip.create_sip_participant(
                api.CreateSIPParticipantRequest(
                    room_name=ctx.room.name,
                    sip_trunk_id=sip_trunk_id,
                    sip_call_to=phone_number,
                    participant_identity=phone_number,
                    wait_until_answered=True,
                )
            )
            logger.info(f"Llamada contestada por {phone_number}")
            call_log.log_call_answered()
        except Exception as e:
            error_msg = str(e)
            sip_code = 0
            if "sip_status_code" in error_msg:
                try:
                    sip_code = int(error_msg.split("sip_status_code': '")[1].split("'")[0])
                except (IndexError, ValueError):
                    pass
            logger.error(f"Error al crear SIP participant: {e}")
            call_log.log_call_failed(sip_code, error_msg[:500])
            return
    else:
        call_log.log_call_answered()

    # 5. Configurar componentes AWS
    aws_key = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")
    aws_region = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

    if aws_key:
        os.environ["AWS_ACCESS_KEY_ID"] = aws_key
    if aws_secret:
        os.environ["AWS_SECRET_ACCESS_KEY"] = aws_secret
    os.environ["AWS_DEFAULT_REGION"] = aws_region

    t0 = time.time()
    vad = silero.VAD.load()
    call_log.log_component("vad", "loaded", (time.time() - t0) * 1000)

    stt = aws.STT(language="es-US", region=aws_region)
    llm_model = aws.LLM(
        model=os.getenv("BEDROCK_MODEL_ID", "amazon.nova-lite-v1:0"),
        api_key=aws_key, api_secret=aws_secret, region=aws_region,
    )
    tts = aws.TTS(
        voice="Lupe",
        api_key=aws_key, api_secret=aws_secret, region=aws_region,
    )

    # 6. Herramientas
    tools = build_tool_functions(call_session, hangup_call, call_log)

    # 7. Sesion
    session = AgentSession(
        stt=stt, llm=llm_model, tts=tts, vad=vad, tools=tools
    )

    # 8. Hooks para capturar conversacion y metricas
    @session.on("conversation_item_added")
    def on_conversation_item(event):
        item = event.item
        role = getattr(item, "role", "unknown")
        text = getattr(item, "text_content", "") or ""
        if text and role in ("assistant", "user"):
            log_role = "agent" if role == "assistant" else "user"
            call_log.log_message(log_role, text)

    @session.on("metrics_collected")
    def on_metrics(event):
        metrics = event.metrics
        comp_name = type(metrics).__name__.replace("Metrics", "").lower()
        if hasattr(metrics, "duration"):
            latency = metrics.duration * 1000  # sec -> ms
        elif hasattr(metrics, "ttfb"):
            latency = metrics.ttfb * 1000
        else:
            latency = 0
        if latency > 0:
            call_log.log_component(comp_name, "end", latency)

    # 9. Iniciar
    system_prompt = build_system_prompt(call_session.deudor)
    await session.start(
        agent=SofiaAgent(system_prompt),
        room=ctx.room
    )

    logger.info("Sofia conectada")

    # 10. Saludo inicial
    if not is_outbound:
        await asyncio.sleep(1)
        nombre = call_session.deudor.get('nombre', 'deudor')
        greeting = f"Hola {nombre}, hablo de cobranzas de FinanzaCorp. ¿Cómo se encuentra hoy?"
        call_log.log_message("agent", greeting)
        await session.say(greeting, allow_interruptions=True)
    else:
        logger.info("Modo outbound: esperando que el deudor hable primero...")


if __name__ == "__main__":
    cli.run_app(WorkerOptions(
        entrypoint_fnc=entrypoint,
        agent_name="sofia-cobranzas",
    ))
