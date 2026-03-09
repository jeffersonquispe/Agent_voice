# Herramientas del Agente (Function Tools)

El LLM invoca herramientas automáticamente via **function calling** de Amazon Bedrock. Cada herramienta está definida en `tools.py` y registrada con el decorador `@llm.function_tool()`.

## Flujo de invocación

```mermaid
sequenceDiagram
    participant U as 👤 Deudor
    participant LLM as 🧠 Bedrock
    participant T as 🔧 Tool
    participant DB as 💾 SQLite

    U->>LLM: "Mi DNI termina en 4521"
    LLM->>T: verify_dni(ultimos_4_digitos="4521")
    T->>DB: Comparar con deudor.dni
    DB-->>T: Match ✅
    T-->>LLM: {"verificado": true}
    LLM->>U: "Identidad verificada, le comento sobre su deuda..."
```

## Referencia de Tools

### 1. `get_debt_info()`

**Propósito:** Obtiene datos frescos de la deuda del deudor actual.

| Campo | Detalle |
|-------|---------|
| Parámetros | Ninguno |
| Retorna | nombre, monto_total, dias_mora, intentos_contacto, ultimo_pago |
| Cuándo usarla | Al inicio de la llamada o cuando necesita datos actualizados |

---

### 2. `verify_dni(ultimos_4_digitos)`

**Propósito:** Verifica identidad comparando los últimos 4 dígitos del DNI.

| Campo | Detalle |
|-------|---------|
| Parámetros | `ultimos_4_digitos: str` |
| Retorna | verificado (bool), intentos, mensaje |
| Cuándo usarla | **Obligatorio** antes de revelar información de la deuda |
| Máximo intentos | 2 — si falla 2 veces, el agente debe despedirse |

---

### 3. `register_payment_plan(plan_type, num_cuotas, monto_cuota, fecha_primer_pago)`

**Propósito:** Registra un acuerdo de pago en la base de datos.

| Campo | Detalle |
|-------|---------|
| `plan_type` | `pago_total`, `3_cuotas`, `6_cuotas`, `promesa_pago` |
| `num_cuotas` | Número de cuotas (1 para pago total) |
| `monto_cuota` | Monto de cada cuota en soles |
| `fecha_primer_pago` | Formato `YYYY-MM-DD` |
| Cuándo usarla | **Solo después** de confirmación verbal del deudor |
| Registra en logs | `"Plan registrado: 3_cuotas - 3 cuotas de S/416.67"` |

---

### 4. `schedule_callback(fecha, motivo)`

**Propósito:** Programa una llamada de seguimiento.

| Campo | Detalle |
|-------|---------|
| `fecha` | Formato `YYYY-MM-DD` |
| `motivo` | Razón del callback |
| Cuándo usarla | Deudor pide ser contactado en otro momento |
| Registra en logs | `"Callback programado: 2026-04-15 - motivo"` |

---

### 5. `escalate_to_human(motivo)`

**Propósito:** Escala a un agente humano.

| Campo | Detalle |
|-------|---------|
| `motivo` | Razón de la escalación |
| Cuándo usarla | Amenazas legales, denuncias, abogados, o situaciones complejas |
| Registra en logs | `"Escalado a humano: motivo"` |

---

### 6. `end_call(ctx)`

**Propósito:** Cuelga la llamada de forma limpia.

| Campo | Detalle |
|-------|---------|
| Parámetros | `ctx: RunContext` (inyectado automáticamente) |
| Acciones | Espera que el audio termine de reproducirse, luego elimina el room |
| Cuándo usarla | Después de la despedida, cuando la conversación terminó |
| Actualiza DB | `call_logs.call_status = 'completed'` |

---

### 7. `detected_voicemail()`

**Propósito:** Maneja detección de buzón de voz.

| Campo | Detalle |
|-------|---------|
| Parámetros | Ninguno |
| Acciones | Espera 0.5s, luego cuelga |
| Cuándo usarla | Al detectar "deje su mensaje después del tono" o similar |
| Actualiza DB | `call_logs.call_status = 'voicemail'` |

## Agregar una nueva herramienta

Seguir el workflow `/add-tool` o manualmente:

1. Agregar la función en `tools.py` dentro de `build_tool_functions()`
2. Decorar con `@llm.function_tool()`
3. Agregarla al `return [...]` al final
4. Si necesita logging, usar `call_log.log_message("system", "...")`
5. Actualizar el system prompt en `prompt.py` si el LLM necesita saber cuándo usarla
