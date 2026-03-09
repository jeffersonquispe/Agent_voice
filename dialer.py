"""
Dialer — Script para despachar llamadas outbound a deudores.

Uso:
    python dialer.py --deudor deudor_001          # Llamar a un deudor especifico
    python dialer.py --deudor deudor_001 deudor_002  # Llamar a multiples deudores
    python dialer.py --all                         # Llamar a todos los deudores
"""

import argparse
import asyncio
import json
import os
import random
import sqlite3
import sys

from dotenv import load_dotenv
from livekit import api

load_dotenv()

AGENT_NAME = "sofia-cobranzas"
DB_PATH = os.getenv("DB_PATH", "data/deudores.db")


def get_deudores(ids: list[str] | None = None) -> list[dict]:
    """Carga deudores de la base de datos SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        if ids:
            placeholders = ",".join("?" for _ in ids)
            cursor = conn.execute(
                f"SELECT id, nombre, telefono FROM deudores WHERE id IN ({placeholders})",
                ids,
            )
        else:
            cursor = conn.execute("SELECT id, nombre, telefono FROM deudores")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


async def dispatch_call(deudor: dict) -> None:
    """Despacha una llamada outbound para un deudor."""
    lk_url = os.getenv("LIVEKIT_URL")
    lk_key = os.getenv("LIVEKIT_API_KEY")
    lk_secret = os.getenv("LIVEKIT_API_SECRET")

    if not all([lk_url, lk_key, lk_secret]):
        print("ERROR: Faltan credenciales LIVEKIT_URL, LIVEKIT_API_KEY o LIVEKIT_API_SECRET en .env")
        sys.exit(1)

    telefono = deudor.get("telefono")
    if not telefono:
        print(f"  SKIP: {deudor['id']} ({deudor['nombre']}) no tiene telefono registrado")
        return

    room_name = f"outbound-{deudor['id']}-{''.join(str(random.randint(0, 9)) for _ in range(6))}"

    metadata = json.dumps({
        "phone_number": telefono,
        "deudor_id": deudor["id"],
    })

    print(f"  Despachando llamada a {deudor['nombre']} ({telefono}) en room {room_name}...")

    lk_api = api.LiveKitAPI(
        url=lk_url,
        api_key=lk_key,
        api_secret=lk_secret,
    )

    try:
        await lk_api.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name=AGENT_NAME,
                room=room_name,
                metadata=metadata,
            )
        )
        print(f"  OK: Dispatch creado para {deudor['nombre']}")
    except Exception as e:
        print(f"  ERROR despachando a {deudor['nombre']}: {e}")
    finally:
        await lk_api.aclose()


async def main(deudor_ids: list[str] | None, all_deudores: bool):
    """Punto de entrada principal del dialer."""
    if all_deudores:
        deudores = get_deudores()
    elif deudor_ids:
        deudores = get_deudores(deudor_ids)
    else:
        print("ERROR: Especifica --deudor <id> o --all")
        sys.exit(1)

    if not deudores:
        print("No se encontraron deudores para llamar.")
        return

    print(f"\n{'='*50}")
    print(f"  DIALER — {len(deudores)} llamada(s) por despachar")
    print(f"{'='*50}\n")

    for deudor in deudores:
        await dispatch_call(deudor)
        if len(deudores) > 1:
            await asyncio.sleep(2)  # Espacio entre llamadas

    print(f"\nListo. {len(deudores)} dispatch(es) enviado(s).")
    print("Asegurate de que el agente este corriendo: python main.py dev")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Despacha llamadas outbound a deudores")
    parser.add_argument(
        "--deudor",
        nargs="+",
        help="ID(s) del deudor a llamar (ej: deudor_001 deudor_002)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Llamar a todos los deudores en la base de datos",
    )
    args = parser.parse_args()

    asyncio.run(main(args.deudor, args.all))
