---
description: Agrega uno o varios deudores ficticios a data/seed.sql para testing. Util para probar escenarios especificos como deudores con muchos dias de mora, sin intentos de contacto previos, o con historial de pagos parciales.
---

# Agregar Deudor de Prueba

## Pasos

### 1. Recibir el escenario de prueba

Preguntar al usuario que escenario quiere probar. Ejemplos:
- Deudor con mas de 180 dias de mora
- Deudor sin ningun intento de contacto previo
- Deudor con historial de pagos parciales
- Deudor con monto muy alto (>S/10,000)

### 2. Generar el INSERT en data/seed.sql

Agregar al final del archivo, manteniendo el formato existente:

```sql
INSERT INTO deudores VALUES
  ('deudor_XXX', 'Nombre Apellido', '1234', MONTO, DIAS_MORA, INTENTOS, 'YYYY-MM-DD o NULL');
```

Usar ID correlativo (deudor_006, deudor_007, etc.).
Usar nombres hispanohablantes realistas.
El DNI son los ultimos 4 digitos (string de 4 chars).

### 3. Indicar como recargar la base de datos

```bash
# Borrar la base actual y recrearla con el nuevo seed
rm data/deudores.db
sqlite3 data/deudores.db < data/seed.sql
```

### 4. Indicar como probar con el nuevo deudor

Para que el agente cargue un deudor especifico, cambiar en main.py:
```python
deudor_id = ctx.room.metadata or "deudor_006"  # cambiar el ID aqui
```

O pasar el ID como metadata del room desde el cliente.
