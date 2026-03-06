---
activation: glob
glob: "**/*.py"
---

# Convenios Python para este proyecto

## Imports

- Siempre usar `from dotenv import load_dotenv` y llamar `load_dotenv()` al inicio de `main.py`
- Agrupar imports: stdlib → third-party → local (separados por linea en blanco)
- No usar imports relativos (sin `from .module import ...`)

## Manejo de base de datos

- Siempre abrir y cerrar la conexion SQLite dentro de cada funcion (no conexiones globales)
- Usar context manager o cerrar explicitamente con `conn.close()`
- Siempre usar parametros en queries con `?` — nunca f-strings en SQL

## Async

- Todas las funciones de herramientas (`@function_tool`) deben ser `async`
- El entrypoint `entrypoint(ctx: JobContext)` siempre es `async`
- Usar `await asyncio.sleep(1)` antes del primer `assistant.say()` para estabilizar la conexion

## Variables de entorno

- Siempre usar `os.getenv("NOMBRE", "valor_default")` con fallback
- Nunca hardcodear credenciales ni model IDs en el codigo
- Leer todas las config al inicio de la funcion, no en cada llamada

## Tipos

- Anotar tipos en los parametros de las funciones tool (`str`, `float`, `int`)
- El tipo de retorno de las tools siempre es `dict`
