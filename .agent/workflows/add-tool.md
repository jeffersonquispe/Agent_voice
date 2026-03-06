---
description: Agrega una nueva tool (funcion de herramienta) al agente de cobranzas. Sigue el patron existente con @function_tool, la registra en build_tool_functions y actualiza el system prompt si es necesario.
---

# Agregar Herramienta al Agente

## Pasos

### 1. Recibir especificacion de la herramienta

Preguntar al usuario:
- Nombre de la herramienta (snake_case)
- Que hace exactamente
- Que parametros recibe y de que tipo
- Cuando debe usarla el agente (para el docstring)
- Si necesita acceso a SQLite o solo a session

### 2. Implementar la funcion en tools.py

Agregar dentro de `build_tool_functions(session)` siguiendo el patron:

```python
@function_tool()
async def nombre_herramienta(
    context: RunContext,
    param1: tipo1,
    param2: tipo2,
) -> dict:
    """Descripcion de cuando el LLM debe usar esta herramienta."""
    # implementacion
    return {"status": "ok", "resultado": valor}
```

### 3. Registrar la herramienta en el return

Agregar la nueva funcion a la lista del `return` al final de `build_tool_functions`.

### 4. Evaluar si el system prompt necesita actualizarse

Si la herramienta cambia el flujo de la llamada, actualizar prompt.py:
- Agregar la herramienta en la seccion FLUJO si aplica
- Agregar regla en la seccion REGLAS si hay condiciones de uso

### 5. Verificar consistencia con las reglas de negocio

Revisar `.agent/rules/business-logic.md` para confirmar que la nueva
herramienta no contradice ninguna politica existente.

### 6. Mostrar resumen del cambio al usuario

Listar: archivo modificado, nombre de la funcion, cuando se activa.
