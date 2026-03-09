"""
Herramientas (function tools) del agente de cobranzas.
Cada herramienta se registra con @function_tool() y es invocada
automaticamente por el LLM via tool calling de Bedrock.
"""

import asyncio
import sqlite3
from datetime import datetime
from livekit.agents import llm
from livekit.agents.voice import RunContext
from session import CallSession
from call_logger import CallLogger


def build_tool_functions(session: CallSession, hangup_fn=None, call_log: CallLogger | None = None) -> list:
    """
    Construye y retorna la lista de herramientas disponibles para el agente.
    Cada herramienta tiene acceso a la sesion de la llamada via closure.
    hangup_fn: funcion async para colgar la llamada (opcional).
    call_log: logger de llamada para registrar eventos (opcional).
    """

    @llm.function_tool()
    async def get_debt_info() -> dict:
        """Obtiene la informacion actualizada de la deuda del cliente actual.
        Usar al inicio de la llamada o cuando se necesiten datos frescos del deudor."""
        conn = sqlite3.connect(session.db_path)
        conn.row_factory = sqlite3.Row
        try:
            cursor = conn.execute(
                "SELECT * FROM deudores WHERE id = ?",
                (session.deudor_id,),
            )
            row = cursor.fetchone()
            if row:
                deudor = dict(row)
                return {
                    "status": "ok",
                    "nombre": deudor["nombre"],
                    "monto_total": deudor["monto_total"],
                    "dias_mora": deudor["dias_mora"],
                    "intentos_contacto": deudor["intentos_contacto"],
                    "ultimo_pago": deudor["ultimo_pago"] or "Sin registro",
                }
            return {
                "status": "error",
                "mensaje": "No se encontro informacion del deudor.",
            }
        finally:
            conn.close()

    @llm.function_tool()
    async def register_payment_plan(
        plan_type: str,
        num_cuotas: int,
        monto_cuota: float,
        fecha_primer_pago: str,
    ) -> dict:
        """Registra un plan de pago acordado con el deudor.
        Solo usar DESPUES de que el deudor confirme verbalmente el acuerdo.
        plan_type debe ser uno de: pago_total, 3_cuotas, 6_cuotas, promesa_pago.
        fecha_primer_pago debe estar en formato YYYY-MM-DD."""
        planes_validos = ["pago_total", "3_cuotas", "6_cuotas", "promesa_pago"]
        if plan_type not in planes_validos:
            return {
                "status": "error",
                "mensaje": f"Plan invalido. Debe ser uno de: {', '.join(planes_validos)}",
            }

        conn = sqlite3.connect(session.db_path)
        try:
            conn.execute(
                """INSERT INTO acuerdos
                   (deudor_id, tipo_plan, monto_cuota, num_cuotas, fecha_primer_pago, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    session.deudor_id,
                    plan_type,
                    monto_cuota,
                    num_cuotas,
                    fecha_primer_pago,
                    datetime.now().isoformat(),
                ),
            )
            conn.commit()
            if call_log:
                call_log.log_message("system", f"Plan registrado: {plan_type} - {num_cuotas} cuotas de S/{monto_cuota}")
            return {
                "status": "ok",
                "mensaje": f"Plan {plan_type} registrado exitosamente.",
                "detalle": {
                    "tipo": plan_type,
                    "cuotas": num_cuotas,
                    "monto_cuota": monto_cuota,
                    "primer_pago": fecha_primer_pago,
                },
            }
        finally:
            conn.close()

    @llm.function_tool()
    async def schedule_callback(
        fecha: str,
        motivo: str,
    ) -> dict:
        """Programa una nueva llamada de seguimiento con el deudor.
        Usar cuando el deudor solicita ser contactado en otro momento.
        fecha debe estar en formato YYYY-MM-DD."""
        conn = sqlite3.connect(session.db_path)
        try:
            conn.execute(
                """INSERT INTO callbacks
                   (deudor_id, fecha, motivo, created_at)
                   VALUES (?, ?, ?, ?)""",
                (
                    session.deudor_id,
                    fecha,
                    motivo,
                    datetime.now().isoformat(),
                ),
            )
            conn.commit()
            if call_log:
                call_log.log_message("system", f"Callback programado: {fecha} - {motivo}")
            return {
                "status": "ok",
                "mensaje": f"Llamada de seguimiento programada para {fecha}.",
                "motivo": motivo,
            }
        finally:
            conn.close()

    @llm.function_tool()
    async def escalate_to_human(
        motivo: str,
    ) -> dict:
        """Escala la llamada a un agente humano de inmediato.
        Usar cuando el deudor menciona abogado, demanda, accion judicial,
        denuncia ante regulador, o cualquier tipo de amenaza.
        Tambien usar si la situacion requiere atencion especializada."""
        if call_log:
            call_log.log_message("system", f"Escalado a humano: {motivo}")
        return {
            "status": "ok",
            "mensaje": "Llamada escalada a un agente humano.",
            "motivo": motivo,
            "deudor_id": session.deudor_id,
            "accion": "transferir_a_supervisor",
        }

    @llm.function_tool()
    async def verify_dni(
        ultimos_4_digitos: str,
    ) -> dict:
        """Verifica la identidad del deudor comparando los ultimos 4 digitos de su DNI.
        Usar SIEMPRE durante el paso de VERIFICACION antes de revelar informacion de la deuda.
        El deudor debe proporcionar los ultimos 4 digitos de su DNI."""
        result = session.verify_dni(ultimos_4_digitos)
        if result:
            if call_log:
                call_log.log_message("system", "DNI verificado exitosamente")
            return {
                "status": "ok",
                "verificado": True,
                "mensaje": "Identidad verificada exitosamente.",
            }
        intentos = session.verification_attempts
        if intentos >= 2:
            return {
                "status": "error",
                "verificado": False,
                "intentos": intentos,
                "mensaje": "Verificacion fallida despues de 2 intentos. Despedirse cortesmente.",
            }
        return {
            "status": "error",
            "verificado": False,
            "intentos": intentos,
            "mensaje": f"DNI incorrecto. Intento {intentos} de 2. Pedir nuevamente.",
        }

    @llm.function_tool()
    async def end_call(
        ctx: RunContext,
    ) -> dict:
        """Termina la llamada telefonica de forma limpia.
        Usar cuando la conversacion ha concluido naturalmente,
        despues de la despedida, o cuando se necesita colgar."""
        await ctx.wait_for_playout()
        if call_log:
            call_log.log_call_end("completed")
        if hangup_fn:
            await hangup_fn()
        return {"status": "ok", "mensaje": "Llamada finalizada."}

    @llm.function_tool()
    async def detected_voicemail() -> dict:
        """Llamar esta herramienta si se detecta un buzon de voz o contestadora automatica,
        DESPUES de escuchar el saludo del buzon. Sofia dejara un mensaje y colgara."""
        if call_log:
            call_log.log_call_end("voicemail")
        if hangup_fn:
            await asyncio.sleep(0.5)
            await hangup_fn()
        return {
            "status": "ok",
            "mensaje": "Buzon de voz detectado. Llamada finalizada.",
            "deudor_id": session.deudor_id,
        }

    return [
        get_debt_info,
        register_payment_plan,
        schedule_callback,
        escalate_to_human,
        verify_dni,
        end_call,
        detected_voicemail,
    ]
