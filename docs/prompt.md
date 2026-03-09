# Prompt Engineering — System Prompt de Sofía

El system prompt define la personalidad, reglas y flujo de conversación del agente. Se construye dinámicamente en `prompt.py` inyectando datos del deudor.

## Estructura del Prompt

```python
build_system_prompt(deudor: dict) → str
```

El prompt tiene 5 secciones:

### 1. Identidad
```
Eres MIA, agente virtual de cobranzas de FinanzaCorp.
Hablas en español con tono profesional pero empático.
```

### 2. Contexto del deudor (inyectado)
```
INFORMACIÓN DEL DEUDOR:
- Nombre: Jefferson Quispe
- Deuda total: S/ 1250.00
- Días en mora: 45
- Intentos de contacto previos: 2
- Último pago: 2025-09-15
```

### 3. Flujo de conversación
```
1. SALUDO — Presentarse y confirmar identidad
2. VERIFICACIÓN — Pedir últimos 4 dígitos del DNI (obligatorio)
3. INFORMACIÓN — Exponer la situación de la deuda
4. NEGOCIACIÓN — Ofrecer planes de pago
5. CIERRE — Confirmar acuerdo o programar seguimiento
```

### 4. Planes de pago disponibles
```
- pago_total: Pago completo con 10% de descuento
- 3_cuotas: 3 pagos mensuales iguales
- 6_cuotas: 6 pagos mensuales iguales
- promesa_pago: Fecha compromiso para un pago único
```

### 5. Reglas
```
- Siempre verificar DNI antes de dar info de la deuda
- Confirmar verbalmente antes de registrar un acuerdo
- Usar end_call cuando la conversación termine
- Usar detected_voicemail si detecta buzón de voz
- Nunca amenazar con consecuencias legales
- Si menciona abogado/demanda → escalate_to_human
- Siempre hablar en español
```

## Personalización

Para modificar el comportamiento de Sofía, edita `prompt.py` o usa el workflow `/tune-prompt`:

| Cambio | Dónde editar |
|--------|-------------|
| Tono (más formal, más casual) | Sección de identidad |
| Nuevos planes de pago | Sección de planes + tools.py |
| Nuevas reglas de negocio | Sección de reglas |
| Datos inyectados | Función `build_system_prompt()` |
| Nuevas herramientas | Sección de reglas + tools.py |

## Tips

- Los datos del deudor se inyectan como texto plano, no como JSON
- El prompt no debe superar ~4000 tokens para dejar espacio a la conversación
- Las reglas más importantes deben ir al final (recency bias del LLM)
- Si Sofía no usa una herramienta, agregar una regla explícita tipo "SIEMPRE usa X cuando Y"
