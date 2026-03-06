---
description: Inicializa el proyecto de agente de voz para cobranzas desde cero. Crea todos los archivos necesarios, verifica dependencias y deja el proyecto listo para correr.
---

# Setup Inicial del Proyecto

## Pasos

### 1. Verificar entorno Python

Confirmar que Python 3.11+ esta disponible en el sistema.
Si no, indicar al usuario como instalarlo segun su OS.

### 2. Crear estructura de carpetas

```
cobranzas-agent/
├── .agent/
│   ├── rules/
│   │   ├── stack-constraints.md
│   │   ├── business-logic.md
│   │   └── python-conventions.md
│   ├── skills/
│   │   ├── livekit-voice-agent/SKILL.md
│   │   └── aws-ai-stack/SKILL.md
│   └── workflows/
├── data/
├── main.py
├── prompt.py
├── tools.py
├── session.py
├── .env.example
├── .gitignore
└── requirements.txt
```

### 3. Crear todos los archivos del proyecto

Crear en orden: requirements.txt → .env.example → .gitignore → session.py → prompt.py → tools.py → main.py → data/seed.sql

### 4. Crear .gitignore

Incluir: `.env`, `*.db`, `__pycache__/`, `.venv/`, `*.pyc`

### 5. Verificar requirements.txt

Confirmar que incluye exactamente:
- livekit-agents>=0.12.0
- livekit-plugins-silero>=0.6.0
- livekit-plugins-aws>=0.1.0
- boto3>=1.34.0
- amazon-transcribe>=0.6.0
- python-dotenv>=1.0.0

### 6. Mostrar instrucciones finales al usuario

Indicar los 5 pasos manuales que el usuario debe completar fuera del editor:

1. Crear cuenta en cloud.livekit.io y copiar credenciales al .env
2. Crear cuenta AWS y habilitar Claude 3.5 Sonnet en Bedrock Model Access
3. Completar el .env con las credenciales reales
4. Correr: `sqlite3 data/deudores.db < data/seed.sql`
5. Correr: `python main.py dev` y abrir meet.livekit.io en el navegador
