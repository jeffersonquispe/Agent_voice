---
description: Modifica el system prompt del agente Sofia para cambiar su tono, agregar nuevos planes de pago, actualizar reglas de negocio o corregir comportamientos observados en pruebas.
---

# Ajustar Prompt del Agente

## Pasos

### 1. Identificar el problema o mejora

Preguntar al usuario que comportamiento quiere cambiar. Ejemplos:
- El agente suena muy formal / muy informal
- El agente no ofrece el plan de 6 cuotas
- El agente no verifica la identidad correctamente
- El agente responde en ingles a veces

### 2. Revisar el prompt actual en prompt.py

Leer `build_system_prompt()` completo antes de hacer cambios.
Identificar la seccion exacta que corresponde al problema.

### 3. Aplicar el cambio minimo necesario

Modificar solo la seccion relevante. Las secciones del prompt son:
- Identidad y tono del agente
- INFORMACION DEL DEUDOR (no modificar, es dinamico)
- PLANES DISPONIBLES
- FLUJO DE LA LLAMADA
- REGLAS

### 4. Verificar consistencia con reglas de negocio

Despues de modificar, revisar `.agent/rules/business-logic.md` para
confirmar que el prompt actualizado no contradice ninguna politica.
En particular: descuento maximo 15%, triggers de escalado.

### 5. Sugerir como probar el cambio

Indicar al usuario que pruebe el escenario especifico que reporto el problema:
- Reiniciar el agente con `python main.py dev`
- Conectar en meet.livekit.io
- Reproducir el escenario que mostraba el comportamiento incorrecto
