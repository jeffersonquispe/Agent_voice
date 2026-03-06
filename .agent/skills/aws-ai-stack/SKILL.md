---
name: aws-ai-stack
description: Configura y usa Amazon Transcribe Streaming, Amazon Polly Neural y Amazon Bedrock con Claude via livekit-plugins-aws. Usar cuando se trabaje con STT, TTS o LLM de AWS en el contexto del agente de voz.
---

# Skill: AWS AI Stack para Agente de Voz

Instrucciones para integrar los servicios de IA de AWS con LiveKit Agents.

## Dependencias requeridas

```
livekit-plugins-aws>=0.1.0
boto3>=1.34.0
amazon-transcribe>=0.6.0
```

## Credenciales AWS via .env

```bash
AWS_ACCESS_KEY_ID=AKIAxxxxxxxxxxxxxxxxx
AWS_SECRET_ACCESS_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
AWS_DEFAULT_REGION=us-east-1
```

`livekit-plugins-aws` usa el SDK de boto3, que lee estas variables automaticamente.

## Amazon Transcribe Streaming (STT)

```python
from livekit.plugins import aws

stt = aws.STT(language="es-US")
```

**Vocabulario personalizado para terminos financieros:**
En la consola AWS → Transcribe → Custom Vocabulary, agregar terminos como:
mora, cuota, refinanciamiento, DNI, RUC, etc. 
Luego pasar: `aws.STT(language="es-US", vocabulary_name="cobranzas-vocab")`

**Dialectos disponibles para espanol:**
- `es-US` — espanol latinoamericano (recomendado)
- `es-ES` — espanol de Espana

## Amazon Polly Neural (TTS)

```python
tts = aws.TTS(voice="Lupe")   # es-US, voz femenina natural
```

**Voces en espanol disponibles (Neural):**
- `Lupe` — es-US, femenina (recomendada para cobranzas)
- `Pedro` — es-US, masculino
- `Lucia` — es-ES, femenina
- `Sergio` — es-ES, masculino

**SSML para control de prosodia (pausas y enfasis en montos):**
```python
await assistant.say(
    '<speak>Su deuda es de <emphasis level="strong">S/ 1,250</emphasis>. '
    '<break time="500ms"/>Podemos ayudarle a resolverla hoy.</speak>',
    allow_interruptions=True,
)
```

## Amazon Bedrock — Claude 3.5 Sonnet (LLM)

```python
llm = aws.LLM(
    model="anthropic.claude-3-5-sonnet-20241022-v2:0", #Nova Lite
    system=system_prompt,
)
```

**Activar el modelo en AWS:**
Ir a AWS Console → Bedrock → Model Access → solicitar acceso a Claude 3.5 Sonnet.
Puede tardar minutos u horas. Requiere hacerlo manualmente una sola vez.

**Regiones donde esta disponible Claude 3.5 Sonnet:**
- `us-east-1` (recomendada, menor latencia para LATAM)
- `us-west-2`
- `eu-west-1`

**Tool calling con Bedrock:**
El tool calling se maneja automaticamente via `fnc_ctx` en VoiceAssistant.
Bedrock recibe el schema de las tools desde livekit-plugins-aws.
No es necesario definir el schema manualmente.

## Permisos IAM minimos requeridos

El usuario o rol AWS necesita estas politicas:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "transcribe:StartStreamTranscription",
        "polly:SynthesizeSpeech",
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "*"
    }
  ]
}
```

## Estimacion de costos para pruebas

Para 100 llamadas de 3 minutos cada una:

| Servicio | Cantidad | Costo estimado |
|---|---|---|
| Transcribe Streaming | 300 min | ~$1.08 USD |
| Polly Neural | ~50K chars | ~$0.80 USD |
| Bedrock Claude 3.5 | ~500K tokens | ~$3.00 USD |
| **Total** | | **~$5 USD** |

LiveKit Cloud free tier cubre el trafico de audio sin costo adicional.
