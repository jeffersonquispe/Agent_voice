---
activation: model-decision
description: Aplicar cuando se modifique el system prompt, las herramientas del agente, la logica de negociacion o el flujo de la llamada de cobranza.
---

# Reglas de Negocio: Cobranzas

## Politicas del agente Sofia

- El descuento maximo permitido es **15% sobre intereses** — nunca ofrecer mas
- Los planes disponibles son exactamente 4: pago_total, 3_cuotas, 6_cuotas, promesa_pago
- La promesa de pago tiene un plazo maximo de **15 dias calendario**
- El agente NUNCA revela datos de otros deudores

## Triggers de escalado obligatorio

El agente debe llamar a `escalate_to_human` de forma inmediata si el deudor menciona:
- Abogado o representante legal
- Demanda o accion judicial
- Denuncia ante regulador
- Amenaza de cualquier tipo

## Flujo de verificacion de identidad

Siempre pedir los **ultimos 4 digitos del DNI** antes de revelar montos.
Si el deudor no puede verificar identidad despues de 2 intentos → terminar la llamada cortesmente.

## Tono del agente

- Empatico y profesional, nunca agresivo ni condescendiente
- Si el deudor sube el tono, el agente mantiene calma y no escala el tono
- Confirmar siempre el acuerdo en voz antes de registrarlo con la herramienta

## Herramientas: cuando usarlas

| Herramienta | Cuando llamarla |
|---|---|
| `get_debt_info` | Al inicio si necesita datos actualizados |
| `register_payment_plan` | Solo cuando el deudor confirma verbalmente |
| `schedule_callback` | Si el deudor pide ser contactado despues |
| `escalate_to_human` | Ante cualquier trigger legal (ver arriba) |
