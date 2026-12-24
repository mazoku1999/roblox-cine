---
name: roblox-cine
description: Hace videos e imágenes estilo Roblox con calidad de cine para TikTok, Reels, Shorts y YouTube (vertical, horizontal o cuadrado), en 3D por código y con personajes que hablan con lipsync. De una idea, guion, audio, foto o dibujo saca el resultado terminado - reconstruye la ropa de una imagen de referencia, crea personajes, peinados, máscaras, expresiones, lugares y objetos a medida, dirige la cámara, hace que se abracen y se tomen de la mano sin atravesarse, pone voces con cualquier TTS, arma música y efectos, agrega títulos, transiciones y cierres animados con HyperFrames, revisa el resultado y guarda personajes y lugares para reusarlos. Úsala siempre que el usuario pida un video, historia, corto, dramita, serie, "storytime", personaje, avatar, ropa, imagen o miniatura estilo Roblox, "bacon hair", muñequitos de bloques o LEGO; que pase una imagen para vestir a un personaje; que quiera animar un guion o audio con ellos; cambiar ropa, voz, lugar o diálogos de uno ya hecho, aunque no mencione Roblox. No es para programar juegos en Roblox Studio.
---

# Roblox Cine

Convierte lo que te pasen en imágenes o videos de cine con personajes de Roblox que actúan y hablan. Escribes **un solo archivo**, `historia.json`: quién sale, cómo va vestido, dónde, qué dicen y qué sienten. El motor hace el resto: encuadre, lente, foco, cámara, luz en la cara, gestos, mirada, boca, telas que se mueven, lluvia, efectos y música.

Funciona en Mac, Windows y Linux con Chrome (o Edge o Chromium), ffmpeg, Node 22 y Python con numpy, scipy y Pillow. La primera vez corre `E requisitos --instala`: dice qué falta, cómo instalarlo, y pone HyperFrames y su skill si no están. Nada se paga, salvo las voces o la nube que el usuario decida pagar.

`E` es una función de la terminal. Defínela al inicio de cada comando, porque no se conserva entre uno y otro:

```bash
E() { python3 ~/.claude/skills/roblox-cine/scripts/estudio.py "$@"; }; E validar mi-video
```

Si esta skill está en otra carpeta (por ejemplo `.agents/skills/roblox-cine`), usa esa ruta en lugar de `~/.claude/skills/roblox-cine`.

En Windows usa `python` en lugar de `python3` y Git Bash; en PowerShell: `function E { python "$HOME\.claude\skills\roblox-cine\scripts\estudio.py" @args }`.

**Sin tarjeta gráfica** (servidores, máquinas virtuales) dibuja con el procesador y se nota: una imagen tarda minutos y un video, horas. Avísale al usuario, ofrécele imágenes o un video muy corto, y revisa todo en `cuadros` antes de renderizar. Baja las muestras solo; `ESTUDIO_CALIDAD=alta` lo evita. Las órdenes largas, en segundo plano. Si tiene cuenta de Modal, puede dibujar allá en minutos: `references/nube.md`.

Trabaja en una carpeta del proyecto del usuario, nunca dentro de la skill.

## Según lo que te pasen

El usuario prefiere ver resultados a contestar preguntas. Reconoce qué te dio, elige lo que falte y muéstralo. Entrega solo lo que pidió: si dijo "dame solo la imagen", no hagas video.

| Te pasa | Qué haces |
|---|---|
| **Una imagen de un personaje o ropa** | [Desde una referencia](#desde-una-referencia) |
| **Una imagen de un lugar** | Anota piso, paredes, luz, hora y objetos. Escenario parecido más `cosas`, o `interior`/`exterior` (`references/lugares.md`) |
| **Una idea, una frase o un tema** | Escribe la historia (`references/direccion.md`) y sigue los [Pasos](#pasos) |
| **Un guion o diálogos suyos** | Respeta sus palabras. Tú pones planos, emociones y pausas |
| **Un audio con voces** | Son las voces: `"tts": "archivo"`, con `tramo` por línea (`references/voces.md`) |
| **Una canción** | Úsala como música y escribe una historia sobre lo que cuenta. No escribas su letra |
| **Un video de referencia** | Saca cuadros con ffmpeg, míralos, y copia ritmo, encuadres y estructura; no sus personajes ni su texto |
| **Un personaje por su nombre** ("la de antes", "el héroe") | `E biblioteca`: si está guardado, `"base": "nombre"` |
| **Una corrección** ("la capucha se ve rara") | Cambia solo eso, vuelve a renderizar solo esa ficha o ese plano, compáralo con el anterior y revisa que no se repita en otros ángulos |
| **Un gusto nuevo** ("siempre ponle...", "ya no uses...") | Aplícalo y agrégalo a `references/reglas.md`, para no hacerlo repetir |

Pregunta solo lo que cambie el trabajo de verdad, como gastar dinero. `references/reglas.md` resume lo que ya aprobó y rechazó: léelo siempre.

## Desde una referencia

1. **Mirarla.** Si es un archivo, `E referencia <imagen> <proyecto>/pruebas/referencia.jpg` amplía cabeza, torso, piernas y pies, y da los colores de cada zona. Mírala con Read. Si solo la ves en el chat, trabaja con lo que ves. Los colores de sombras y del fondo también salen en la lista: descártalos.
2. **Hacer la lista**, de la cabeza a los pies: pelo, cara, cada prenda (forma, largo, qué tan abierta, forro, cuello, puños), estampados, emblemas, calzado, accesorios. Incluye los detalles que le dan carácter, como agujetas sueltas o un borde de otro color.
3. **Traducir** cada cosa con `references/ropero.md`: `ropa` para lo pegado, `mas` para lo que tiene volumen, `trazo` para emblemas, `pieza` para lo que no exista. No pegues la imagen encima: reconstrúyela.
4. **Revisar.** `E ficha <proyecto> <personaje>` lo muestra de frente, lado, espalda, cara y pies en segundos. `E compara <proyecto> <personaje> <imagen>` lo pone junto a la referencia. Recorre tu lista punto por punto y corrige lo que falte. Suele tomar dos o tres vueltas.
5. **Entregar** con `E imagenes`, en una pose que tenga que ver con él y un lugar que le quede, más la ficha si pidió ver cómo es. Ofrece guardarlo con `E guarda <proyecto> personaje <id> <nombre>`.

Las manos son bloques y la cabeza no cambia de forma: es el estilo que aprobó. Dile en una línea qué adaptaste por eso. Si es un personaje de una marca (Marvel, anime, Disney), avisa que en un video monetizado puede traer reclamos y ofrece una versión propia con otros colores y emblema.

## Pasos

1. **Crear.** `E nuevo <proyecto>` deja una `historia.json` mínima. Reescríbela. Antes, lee una completa: `ejemplos/tormenta/historia.json` (8 s, dos personajes, ropa a medida y tormenta). El formato está en `references/formato.md`. Mira la hoja que necesites en `recursos/hojas/` antes de elegir: `personajes, prendas, estampados, simbolos, peinados, emociones, poses, encuadres, objetos, escenarios, muebles, animales`. Los nombres válidos salen de `E catalogo <parte>`.
2. **Validar.** `E validar <proyecto>` encuentra nombres y opciones mal escritos y propone los correctos.
3. **Personajes.** Si son nuevos, `E ficha <proyecto>` primero: un error en la ropa se repite en todos los planos. `E ficha <proyecto> <id> --caras` muestra sus emociones.
4. **Voces de prueba.** `E voces <proyecto> --borrador` usa voces gratis de la computadora, una por personaje. Los tiempos y las bocas ya quedan reales.
5. **Cuadros.** `E cuadros <proyecto>` tarda segundos y deja `pruebas/hoja.jpg` con tres cuadros por plano. **Mírala con Read** y corrige, empezando por los `AVISO`: caras visibles, nadie cortado, objetos bien agarrados, emociones que se entienden, planos distintos entre sí. Repite solo lo cambiado con `--planos a,b`; esa tanda queda en `pruebas/hoja-parcial.jpg`, no en `hoja.jpg`. Aquí se gana la calidad: es cien veces más barato que en el video.
6. **Mostrar los cuadros** si la historia es nueva o larga (más de 30 s), o si pidió aprobar. Si pidió el video directo, sigue.
7. **Voces de verdad.** Cualquier TTS, uno distinto por personaje: `references/voces.md`. Si cuesta dinero, `E voces` se detiene y muestra el costo. Díselo, espera su sí y repite con `--autorizado`. Si ya lo autorizó en su mensaje para ese proveedor, no preguntes otra vez, solo dile cuánto fue.
8. **Gráficos** (si ayudan a contar o a retener): título al inicio, transición en un salto de tiempo, cierre con pregunta. `references/graficos.md`; se revisan con `E graficos <proyecto>`.
9. **Borrador.** `E borrador <proyecto>` da el video chico con todo el sonido (1 min por cada 15 s). `E revisar <proyecto> --borrador` lo comprueba.
10. **Final.** `E final <proyecto>` renderiza en tamaño completo. Con buena tarjeta gráfica tarda de 10 a 20 s por segundo de video: córrelo en segundo plano y avisa cuánto falta. Guarda cada plano: si cambias uno, solo rehace ese. Si el video es largo o hay prisa, se puede hacer en la nube con `--en beam`, `--en daytona` o `--en modal`; es opcional, cuesta crédito y se pide permiso (`references/nube.md`).
11. **Revisar.** `E revisar <proyecto>` mide tamaño, duración, volumen, cuadros negros, palabras y sincronía. Después **mira `pruebas/revision.jpg`**. Entrega solo con todo en ✓ y la hoja bien.
12. **Entregar.** Manda el archivo del video en el chat, para verlo o descargarlo ahí mismo, no solo un enlace. Di qué revisaste y cuánto costó. No digas que una voz "suena natural": puedes medirla, pero no oírla.

**Solo imágenes:** pasos 1 a 3 y 5, con un plano por imagen, `"entra": "corte"` y `"sale": "corte"`, y luego `E imagenes <proyecto> --planos a,b`. Salen en `imagenes/`.

## Mapa de historia.json

```json
{
  "titulo": "Me olvidaste",
  "formato": "vertical",
  "personajes": {
    "sofi": { "base": "alumna", "pelo": "#2b1810", "peinado": "coletas", "mas": [["bomber", { "color": "#e8486a" }]], "voz": { "tts": "elevenlabs", "id": "..." } },
    "canela": { "animal": "perro", "nombre": "CANELA" }
  },
  "musica": { "animo": "triste", "giro": "abrazo", "despues": "tierna" },
  "subtitulos": "clasico",
  "escenas": [
    { "escenario": "parque-en-otono",
      "cosas": [ { "mueble": "maleta", "en": [-0.9, 0.1] } ],
      "con": { "sofi": { "emocion": "triste" } },
      "planos": [
        { "id": "espera", "encuadre": "general", "quien": ["sofi", "canela"], "camara": "acerca" },
        { "id": "dice", "encuadre": "primer", "de": "sofi", "dice": [["sofi", "Pensé que no ibas a volver."]] }
      ] }
  ]
}
```

Lo que no pongas se decide solo. Lo que pongas manda. `con` en la escena vale para todos sus planos; en el plano, solo para ese. `formato`: `vertical`, `horizontal`, `cuadrado` o `4:5`. Sin `subtitulos`, no hay.

## Qué leer

| Para | Lee |
|---|---|
| Todas las claves, encuadres, cámara, actuación, celular, música | `references/formato.md` |
| Ropa, telas, emblemas, máscaras, piezas, pelo | `references/ropero.md` |
| Cuartos, exteriores y objetos a medida | `references/lugares.md` |
| Títulos, transiciones, cierres y partículas | `references/graficos.md` |
| Escribir y dirigir | `references/direccion.md` |
| Voces | `references/voces.md` |
| Dibujar en gráficas de Beam, Daytona o Modal | `references/nube.md` |
| Lo que el usuario ya decidió | `references/reglas.md` |
| Un movimiento o efecto que nada de esto logra | `references/extender.md` (`extra.js`) |

Programa solo cuando ropero, piezas y lugares no alcancen. Si lo que programaste sirve para otros videos, pásalo a `motor/` con sus opciones: así la próxima vez ya existe.

## Errores comunes

- **"Falta tu permiso":** no es un fallo; es el freno antes de gastar. Sigue el paso 7.
- **Se va la memoria o el disco:** el final usa 2 procesos a la vez; más puede llenar la memoria. Revisa `df -h` antes de un video de más de un minuto. Con `--obreros 1` va más lento y seguro.
- **"REVISAR: el transcriptor no reconoce el texto":** la voz dijo otra cosa o salió mal. Rehaz esa toma antes de renderizar.
- **Un plano se ve raro:** renderiza solo ese con `--planos id --por 5` y mira qué pasa en el tiempo.
- **Brazos, ropa y personas** ya no se atraviesan: el motor ensaya cada plano, aparta los brazos y separa a la gente lo justo. Si avisa que alguien "queda muy encima", dale otro lugar con `en`. Para que se toquen a propósito usa `contacto`.
- **Dos prendas se atraviesan:** baja `ancho` o `vuelo`, o quita la de adentro si no se ve. Revisa de lado y de espalda.
