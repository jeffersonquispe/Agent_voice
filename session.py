"""
Modulo de sesion de llamada.
Gestiona la carga del deudor desde SQLite y el estado de verificacion de identidad.
"""

import os
import sqlite3


class CallSession:
    """Representa una sesion de llamada de cobranza con un deudor especifico."""

    def __init__(self, deudor_id: str, db_path: str = "") -> None:
        self._deudor_id = deudor_id
        self._db_path = db_path or os.getenv("DB_PATH", "data/deudores.db")
        self._deudor: dict = {}
        self._verified = False
        self._verification_attempts = 0

    def load(self) -> None:
        """Carga los datos del deudor desde SQLite."""
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        try:
            cursor = conn.execute(
                "SELECT * FROM deudores WHERE id = ?",
                (self._deudor_id,),
            )
            row = cursor.fetchone()
            if row:
                self._deudor = dict(row)
            else:
                self._deudor = {
                    "id": self._deudor_id,
                    "nombre": "Desconocido",
                    "dni": "",
                    "monto_total": 0.0,
                    "dias_mora": 0,
                    "intentos_contacto": 0,
                    "ultimo_pago": None,
                }
        finally:
            conn.close()

    @property
    def deudor(self) -> dict:
        """Retorna los datos del deudor cargado."""
        return self._deudor

    @property
    def deudor_id(self) -> str:
        """Retorna el ID del deudor."""
        return self._deudor_id

    @property
    def db_path(self) -> str:
        """Retorna la ruta de la base de datos."""
        return self._db_path

    @property
    def is_verified(self) -> bool:
        """Retorna si la identidad del deudor fue verificada."""
        return self._verified

    @property
    def verification_attempts(self) -> int:
        """Retorna el numero de intentos de verificacion realizados."""
        return self._verification_attempts

    def verify_dni(self, last_4_digits: str) -> bool:
        """
        Verifica la identidad comparando los ultimos 4 digitos del DNI.
        Incrementa el contador de intentos en cada llamada.
        Retorna True si los digitos coinciden, False en caso contrario.
        """
        self._verification_attempts += 1
        if self._deudor.get("dni", "") == last_4_digits:
            self._verified = True
            return True
        return False

    def increment_contact_attempts(self) -> None:
        """Incrementa el contador de intentos de contacto en la base de datos."""
        conn = sqlite3.connect(self._db_path)
        try:
            conn.execute(
                "UPDATE deudores SET intentos_contacto = intentos_contacto + 1 WHERE id = ?",
                (self._deudor_id,),
            )
            conn.commit()
        finally:
            conn.close()
