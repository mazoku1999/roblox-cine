# Voces

La boca, los subtítulos y los tiempos salen del **audio**, no de quien lo hizo. Por eso sirve cualquier voz: TTS de pago, gratis, clonada con permiso o grabada con el celular. Cada personaje puede usar uno distinto y se puede cambiar solo una línea.

El usuario quiere voces distintas según el personaje, o las que él indique en cada video. Si no dice cuáles, propón por personaje edad, tono y carácter, y prueba primero con las voces de la computadora.

## Opciones para `"voz"`

| `tts` | Costo | Cuándo |
|---|---|---|
| `sistema` (o `mac`) | gratis | borradores, probar ritmo. Usa la voz de Mac, de Windows o `espeak-ng` en Linux; en Linux suena robótica |
| `archivo` | gratis | el usuario graba o trae audios de otra app |
| `qwen` | unos US$0.02 a US$0.05 por tanda en su cuenta de Modal | voces nuevas creadas desde una descripción; se pueden monetizar (Apache 2.0) |
| `elevenlabs` | créditos de su cuenta | la mejor actuación, voces de su biblioteca |
| `comando` | el de ese programa | cualquier otro TTS que se use por terminal o API |

```json
{ "tts": "sistema", "voz": "Paulina", "velocidad": 175, "tono": 2 }
{ "tts": "archivo", "carpeta": "grabaciones" }
{ "tts": "qwen", "descripcion": "A 9-year-old Latin American boy, bright, playful voice, neutral Latin American Spanish accent, excited and a bit out of breath.", "tomas": 3, "guardar_como": "nino-travieso" }
{ "tts": "qwen", "referencia": "nino-travieso" }
{ "tts": "elevenlabs", "id": "<voice_id>", "modelo": "eleven_v3", "ajustes": { "stability": 0.4, "similarity_boost": 0.8 } }
{ "tts": "comando", "comando": "python3 mi_tts.py --voz {voz} --texto {texto} --salida {salida}", "voz": "luna", "formato": "wav" }
```

## Dinero y permisos

`E voces` se detiene antes de usar `elevenlabs` o `qwen`, y dice cuántas líneas y caracteres son. Cuéntaselo al usuario en una frase y espera su sí. Solo se rehacen las líneas que cambiaron, así que corregir una palabra cuesta una línea.

No clones la voz de una persona real sin su permiso ni imites a famosos. Para "una voz como la de tal", describe edad, tono y ritmo y crea una nueva.

## ElevenLabs

Usa el programa oficial con la cuenta del propio usuario:

- Ver sesión y créditos: `npx -y @elevenlabs/cli@latest user subscription get`. Si no hay sesión, que él mismo corra `npx -y @elevenlabs/cli@latest auth login`. No le pidas claves.
- Buscar voces: `npx -y @elevenlabs/cli@latest voices search`.
- El audio hecho con el plan gratis no se puede monetizar. Revisa el plan y avísale antes de un video para ganar dinero.
- `eleven_v3` actúa más y entiende `[susurra]`, `[llora]`, `[ríe]`. `eleven_multilingual_v2` es más estable.

## Qwen en Modal

- `descripcion` en inglés funciona mejor. Di edad, género, timbre, acento (`neutral Latin American Spanish accent`), emoción y cercanía (`speaks softly, close to the microphone, like a film close-up`).
- Hace una sola toma con todas las líneas del personaje, así la voz es la misma en todas, y la corta en las pausas. Por eso las líneas quedan actuadas como una conversación. Compara varias `tomas` y elige la que mejor se entiende. Las demás quedan en `voces/_modal/`.
- `guardar_como` la guarda en el banco de la skill (`recursos/voces/`). Después `referencia` la reusa en otros videos con la misma voz.
- Cuenta: la activa de Modal; para otra, `"perfil": "nombre"`. La primera vez arma el entorno (unos 5 minutos); luego arranca en menos de uno.

## Grabaciones propias

Un audio por línea, en orden, en `grabaciones/`. Si hay varios personajes, con su nombre en el archivo: `sofi 1.m4a`, `leo 1.m4a`. También sirve un solo audio largo: en cada línea, `"archivo": "grabaciones/todo.wav", "tramo": [3.2, 5.0]`.

## Si algo suena mal

- **El transcriptor no entendió:** otra semilla (`"semilla": 25`), otra toma, o escribe la palabra como se dice.
- **Muy rápido o lento:** `velocidad` en la línea (0.9 a 1.15).
- **Una palabra mal pronunciada:** cambia la escritura solo en esa línea. El subtítulo mostrará lo mismo, así que elige un sinónimo si se nota.
- **La boca no coincide:** casi siempre el texto no es exactamente lo que dice el audio. Corrige el texto y corre `E tiempos`.
