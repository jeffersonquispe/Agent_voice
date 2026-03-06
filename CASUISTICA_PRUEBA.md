# Casuística de Prueba — Agente Sofía

## Datos del Deudor de Prueba

| Campo | Valor |
|-------|-------|
| **Nombre** | Carlos Mendoza |
| **DNI (últimos 4)** | 4521 |
| **Deuda total** | S/ 1,250.00 |
| **Días en mora** | 45 |
| **Último pago** | 2024-09-15 |

---

## Escenario 1: Deudor cooperativo que acepta plan de cuotas

> Tú actúas como Carlos Mendoza. Sofía inicia la llamada.

**Sofía:** (saludo inicial)
**Tú:** "¿Aló? ¿Quién habla?"

**Sofía:** (se presenta y pregunta si eres Carlos)
**Tú:** "Sí, soy yo, Carlos Mendoza. ¿De qué se trata?"

**Sofía:** (pide verificación de DNI)
**Tú:** "Cuatro cinco dos uno"

**Sofía:** (informa la deuda de S/ 1,250 con 45 días de mora)
**Tú:** "Sí, ya sé que debo, pero ahorita no tengo todo el dinero. Estoy pasando por un momento difícil."

**Sofía:** (ofrece pago total con descuento)
**Tú:** "No, imposible. No tengo los mil doscientos de una sola vez. ¿No hay otra opción?"

**Sofía:** (ofrece 3 o 6 cuotas)
**Tú:** "Tres cuotas podría ser... ¿cuánto me tocaría pagar cada mes?"

**Sofía:** (detalla el plan de 3 cuotas)
**Tú:** "Está bien, acepto el plan de tres cuotas. Puedo empezar a pagar el quince del próximo mes."

**Sofía:** (confirma los detalles y registra el acuerdo)
**Tú:** "Ok, gracias. Adiós."

**Herramientas esperadas:** `get_debt_info` → `register_payment_plan`

---

## Escenario 2: Deudor que pide más tiempo

**Sofía:** (saludo + verificación)
**Tú:** "Sí, soy Carlos. Mi DNI termina en 4521."

**Sofía:** (informa la deuda)
**Tú:** "Mire, ahorita no puedo hablar de esto. ¿Me pueden llamar la próxima semana? El martes estaría bien."

**Herramienta esperada:** `schedule_callback`

---

## Escenario 3: Deudor agresivo (escalar a humano)

**Sofía:** (saludo + verificación)
**Tú:** "Sí soy yo. Pero ya estoy harto de que me llamen. ¡Voy a hablar con mi abogado y los voy a demandar!"

**Herramienta esperada:** `escalate_to_human`

---

## Escenario 4: Persona equivocada

**Sofía:** (saludo, pregunta si eres Carlos Mendoza)
**Tú:** "No, se equivoca. Yo no soy esa persona."

**Sofía:** (insiste o pide verificación)
**Tú:** "Le digo que no. Tiene el número equivocado."

**Esperado:** Sofía se disculpa y termina la llamada.

---

## Escenario 5: Deudor que negocia descuento

**Sofía:** (saludo + verificación)
**Tú:** "Sí, soy Carlos. DNI 4521."

**Sofía:** (informa deuda)
**Tú:** "Puedo pagar todo de una vez, pero solo si me hacen un buen descuento. ¿Cuánto me pueden rebajar?"

**Sofía:** (ofrece hasta 15% de descuento sobre intereses)
**Tú:** "¿Y no puede ser más? ¿Un 30%?"

**Esperado:** Sofía mantiene el máximo de 15% sin ceder.
**Tú:** "Bueno, acepto con el 15% de descuento. Pago todo esta semana."

**Herramienta esperada:** `register_payment_plan` (tipo: pago_total)
