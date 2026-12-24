# Formato de historia.json

Contenido: [General](#general) · [Personajes](#personajes) · [Escenas](#escenas) · [Planos](#planos) · [Encuadres](#encuadres) · [Cámara](#cámara) · [Actuación](#actuación-con) · [Objetos en la mano](#objetos-en-la-mano) · [Celular](#pantallas-del-celular) · [Diálogos](#diálogos-dice) · [Tiempos](#cuándo-pasa-algo) · [Música y sonidos](#música-y-sonidos) · [Subtítulos](#subtítulos)

## General

| Clave | Qué es |
|---|---|
| `titulo` | nombre del video y del archivo final |
| `formato` | `vertical` (1080×1920, por defecto), `horizontal` (1920×1080), `cuadrado` (1080×1080) o `4:5` (1080×1350) |
| `idioma` | `es` (por defecto) o `en`: cambia la transcripción y la forma de las bocas |
| `personajes` | quiénes existen; el nombre que les pongas se usa en todo lo demás |
| `voces` | voces de quien habla sin aparecer: `{"narrador": {"tts": "mac"}}` |
| `voz` | voz por defecto para quien no tenga la suya |
| `musica`, `subtitulos`, `escenas` | ver abajo |

## Personajes

El cuerpo y la cara son siempre los mismos. Cambia todo lo demás. **La ropa, las telas, los emblemas, las máscaras y el pelo están en `ropero.md`.**

```json
"leo": { "base": "bacon", "pelo": "#2b1810", "piel": "#c98f66", "peinado": "puas", "marcas": ["pecas"],
         "ropa": { "torso": ["#7a4af0", ["estrella", "#ffd23a", 128, 120, 40]], "corta": 1 },
         "mas": ["mochila", ["tenis", { "color": "#ffffff" }]], "sin": ["lentes"], "escala": 0.85,
         "voz": { "tts": "mac" } }
```

- `base`: una ficha del catálogo (`recursos/hojas/personajes.jpg`), otro personaje de la historia o uno guardado en la biblioteca. Se mezcla con lo que cambies. Sin `base`, se arma desde cero con `tipo`, `ropa` y `mas`.
- `tipo`: `boy` o `girl` (forma de la cara y del pelo).
- `mas` agrega prendas y accesorios, y si ya estaba, lo reemplaza. `sin` los quita, `acc` reemplaza toda la lista.
- Otras claves de `ropa`: `corta`, `sinManga`, `short`, `descalzo`, `falda: {color, orilla, largo, vuelo}`, `metal`.
- `escala`: 0.75 a 0.85 para un niño junto a adultos.
- **Para que alguien cambie de ropa o de edad**, crea otro personaje basado en el primero y escribe solo la diferencia: `"leo-sin-gorra": { "base": "leo", "sin": ["gorra"] }`. Hereda todo, también la voz. Funciona igual con animales.
- **Guardar:** `E guarda <proyecto> personaje leo` lo deja en la biblioteca con su voz. `E biblioteca` muestra lo guardado.

Animales: `{ "animal": "perro", "nombre": "CANELA", "color": "#c98a4a", "acc": ["collar", ["bufanda", {"color": "#2f7a5a"}]], "escala": 1 }`. 

En `con`, los animales aceptan `emocion`, `pose` (`pie`, `sentado`, `acostado`, `salta`, `vuela`), `vista`, `mira`, `en`, `camina`, `ojos: "cerrados"` y `cambia`, con transiciones suaves. El perro actúa de verdad: con `triste`, `llanto` o `miedo` baja orejas y cola; con `alegre` o `amor` saca la lengua y mueve la cola; con `duda` ladea la cabeza. Los demás respiran, caminan, saltan o vuelan, sin cambiar de cara. Accesorios: `collar, cascabel, tachas, bufanda, panuelo, corbatin, mono, arnes, montura, cabezada, navidad, flores`.

## Escenas

```json
{ "escenario": "calle-de-noche-con-lluvia", "con": {...}, "planos": [...] }
```

- `escenario`: lugar con hora, clima, luz y cámara ya probados (`recursos/hojas/escenarios.jpg`), o uno guardado en la biblioteca. Es la opción segura.
- `cosas`: muebles y objetos que se agregan a cualquier lugar. `"lugar": "interior"` o `"exterior"` lo arma a medida. Ver `lugares.md`.
- O `lugar` (`calle`, `parque`, `cuarto`...) con `op` (opciones del lugar), `clima` (`lluvia`, `nieve`, `tormenta`) y `luz`. También puedes partir de un escenario y cambiarle algo: `"escenario": "parque-de-noche", "clima": "lluvia"`.
- `luz` ajusta la del lugar: pon solo lo que cambia y lo demás se conserva. `base`: `atardecer`, `manana`, `bosque`, `noche` o `estudio`. Campos útiles: `solDir` (z negativa deja el sol detrás de ellos), `solCol`, `solFuerza`, `cenit` y `horizonte` (colores del cielo), `niebla`, `exposicion` (1 normal), `rayos`, `relleno: {dir, color, fuerza}` (luz de la cara).
- `op` comunes: `noche`, `hora: "dia"`, `lluvia`, `nieve`, `mojado`, `estacion: "verano"`, `fogata`. Míralas en el escenario parecido dentro de `motor/escenarios.js`.
- `marca: [x, z]`: dónde se paran. `ambiente`: volumen del sonido del lugar (0 lo apaga, 1 normal).

## Planos

| Clave | Qué hace |
|---|---|
| `id` | nombre corto y único; sirve para rehacerlo o referirse a él |
| `encuadre` | ver tabla de abajo; por defecto `medio` |
| `de` | a quién mira la cámara. Si no está, a quien habla |
| `quien` | quiénes están en cuadro. Si no está, los de `de` |
| `dice` | diálogos |
| `dur` | duración fija en segundos. Si no está, sale de los diálogos |
| `antes`, `despues` | aire antes de la primera línea y después de la última |
| `camara`, `altura`, `angulo`, `cerca`, `foco`, `lente`, `giro`, `corre` | ver Cámara |
| `con` | actuación en este plano |
| `separacion` | metros entre personajes |
| `entra`, `sale` | `corte`, `negro`, `blanco`, `flash`. El primero y el último ya entran y salen de negro |
| `sonidos` | efectos puntuales |
| `letrero` | texto grande y elegante que aparece y se va: `"10 años después"`, o `{"texto": "...", "en": 0.2, "dura": 1.5, "altura": 0.3}` |

## Encuadres

`primerisimo` (ojos y boca) · `primer` (cara y hombros) · `medio` (hasta la cintura) · `americano` (hasta las rodillas) · `entero` · `dos` (dos personas) · `grupo` (tres o más) · `espalda` (de espaldas, mirando el lugar) · `general` (el lugar completo con ellos) · `detalle` (la mano con su objeto).

`general` usa la cámara del lugar y abarca a todos los de `quien`. No sigue a quien camina, salvo con `"camara": "sigue"`. Con `cerca` mayor que 1.2 puede cortar a alguien.

En `medio`, `americano` y `entero`, si `de` es una lista, la cámara se abre hasta que quepan todos.

`detalle` necesita `mano`. Con `"pov": true` se ve desde los ojos del personaje (celular y foto). Para reloj, pulsera o anillo, que no se agarran, usa `"objeto": "reloj"` y ponlo en `mas`.

## Cámara

- `camara`: `fija, acerca, aleja, sube, baja, izquierda, derecha, orbita, sigue, temblor, golpe`. Se pueden combinar en lista y ajustar con `-suave` o `-fuerte`: `["acerca-fuerte", "derecha"]`.
  - `sigue` acompaña a quien camina. `temblor` es cámara en mano nerviosa. `golpe` es un acercamiento de golpe con sonido, en `golpeEn`.
- `altura`: `baja` (se ve poderoso), `muy-baja`, `alta` (se ve vulnerable), `muy-alta`, `cenital`, o grados: positivos la suben, negativos la bajan.
- `angulo`: grados alrededor del personaje. 45 es tres cuartos, 80 perfil. Positivo lleva la cámara a la derecha; negativo, a la izquierda. No pases de 90: los lugares están construidos hacia el frente.
- `cerca`: 1.2 acerca un 20 %, 0.85 abre.
- `foco`: `["mano", "cara", 1.1]` pasa el foco de la mano a la cara en el segundo 1.1.
- `corre: [x, y]`: mueve la cámara en metros. Con y positiva la cámara sube y el personaje queda más abajo. `giro`: inclina la cámara, en grados.

## Actuación (`con`)

```json
"con": { "ella": { "emocion": "triste", "pose": "sentado", "mira": "el", "vista": "abajo",
                   "cambia": [["palabra:nunca", { "emocion": "llanto" }], ["fin", { "vista": "frente" }]] } }
```

- `emocion`: más de 50, todas en `recursos/hojas/emociones.jpg` (`E catalogo emociones`). Cambia la cara, las cejas, la postura, la energía y las lágrimas. Elige la precisa: `decepcion` no es `triste`, `desprecio` no es `enojo`.
  - **Mezcla:** `"enojo/llanto"` usa ojos y cejas de la primera, y boca de la segunda. Sirve para quien finge: `"triste/feliz"`.
  - **A medida:** `{ "base": "triste", "ojos": "medio", "cejas": [4, -10, -4, 6], "boca": "onda", "extras": ["sudor"] }`. Cejas: alto e inclinación de la izquierda, y luego de la derecha; inclinación positiva es enojo, negativa es pena. Los valores salen de `E catalogo ojos-cara`, `bocas-cara` y `extras-cara`. Para verla: `E ficha <proyecto> <id> --emociones '{...}'`.
- `pose`: ver `recursos/hojas/poses.jpg`. Para el cariño: `acaricia` (de rodillas, a un animal o un niño), `abraza`, `abraza-agachado`. Para abrazar a otra persona usa `contacto`. Las de sentarse ponen un banquito; para otro asiento, `silla` (altura en metros) y `asiento: 0` si el lugar ya tiene uno, o un color. `acostado` se ve mejor con `"altura": "alta"`.
- `contacto`: gestos entre dos personas, con el cuerpo apoyado de verdad y la ropa que lleven: `abrazo`, `mano` (de la mano), `hombro` (mano al hombro), `choca` (chocar palmas). Va en quien lo hace: `"ella": {"contacto": "abrazo"}`. Con más de dos en cuadro, o para que empiece después: `{"tipo": "abrazo", "a": "el", "en": "palabra:perdón"}`. Se colocan solos; quien abraza queda de cara a la cámara. Para caminar de la mano, dale `camina` a los dos con el mismo recorrido, separados 1.1 m.
  - Con animales: `acaricia` y `abraza-agachado` ponen al animal al alcance y las manos en su cuerpo.
- `mira`: otro personaje, `camara`, `izquierda`, `derecha`, `perfil`, `atras` o grados. Si no está, miran a la persona con quien hablan aunque no salga en cuadro, y los ejes se respetan solos. `a`: a quién le habla, si no es obvio.
- `vista`: `frente`, `abajo`, `arriba`, `suelo`.
- `en: [x, z]`: lugar exacto respecto a la marca, en metros (x derecha, z hacia la cámara).
- `camina: {"de": [x, z], "a": [x, z], "desde": 0, "hasta": 2}`: camina o corre según la velocidad, con sus pasos sonando.
- `llora`: 0 a 1. `ojos`: `cerrados`, o hacia dónde mira sin mover la cabeza: `izquierda, derecha, arriba, abajo` o `[x, y]` de −1 a 1. Desviar la mirada dice más que un diálogo. `gesto: 0` apaga las manos al hablar. Todos parpadean solos, a destiempo; `parpadea: false` lo quita (alguien poseído, una estatua). `seco: 1` si la lluvia no lo moja.
- `cambia`: lista de `[cuándo, qué cambia]`. Acepta `emocion`, `pose`, `mira`, `vista`, `llora`, `modo`. Cada cambio se mantiene hasta el siguiente. `tarda` es la duración de la transición (0.38).

## Objetos en la mano

`"mano": "flores"` o `"mano": { "obj": "flores", "modo": "ofrece", "o": {"colores": ["#fff"]} }`.

- Objetos: `celular, taza, vaso, flores, rosa, foto, cajaAnillo, llave, lapiz, helado, libro, palomitas, pizza, balon, globo, paraguas, microfono, espada, varita, hacha, escoba, lampara`.
- `modo`: `sostiene` (normal), `ofrece`, `muestra` (celular, libro y foto hacia la cámara), `abajo`, `arriba`, `comparte` (paraguas entre dos).
- `saca: 0.1`: lo saca y lo levanta en ese segundo.
- `texto`: nombre en el `vaso`, título del `libro` (`"MI|DIARIO"` en dos renglones) o leyenda de la `foto`.
- `foto` lleva `"imagen": "img/foto.jpg"`. Para una foto de los mismos personajes: `E retrato <proyecto> muelle-en-el-lago ella,el img/foto.jpg`.

## Pantallas del celular

```json
"mano": { "obj": "celular", "pantalla": { "app": "chat", "con": "Mamá", "hora": "22:47",
          "msgs": [["Mamá", "¿ya comiste?"], ["yo", "sí ma"], ["Mamá", "te guardé un plato", 1.2]],
          "escribiendo": [2.4, 4], "leido": "Leído 22:46" } }
```

- `chat`: `msgs` es `[quién, texto, segundo en que llega]`; sin segundo, ya estaba. `yo` es el dueño. `escribe` pone texto en la barra con el teclado abierto (`escribeEn`). `oscuro: 1` para modo oscuro. Los mensajes nuevos suenan solos.
- `llamada`: `{"app": "llamada", "con": "Mamá"}` vibra. `entrante: 0` es llamada en curso.
- `bloqueo`: `notifs: [["Ella", "ya no me busques", 0.8]]`, `hora`, `fecha`, `fondo: ["#141a3c", "#6a3f8a"]`.
- `foto`: `imagen`, `titulo`, `detalle`.

Para leer la pantalla usa `"encuadre": "detalle", "pov": true` y da tiempo: 1 s por cada 12 letras.

## Diálogos (`dice`)

`[["ella", "Llegaste tarde..."], ["el", "Lo sé.", {"pausa": 0.6}]]`

Opciones de cada línea: `pausa` (silencio antes), `en` (segundo exacto dentro del plano), `velocidad` (1.1 más rápido), `archivo` y `tramo: [ini, fin]` (grabación propia), `voz` (cambia algo solo en esa línea), `tono`.

La puntuación dirige la voz: `...` hace una pausa, `¿?` y `¡!` cambian la entonación. Lo que va entre corchetes, `[susurra]`, es una instrucción para los TTS que la entienden (ElevenLabs v3) y no se dice ni sale en los subtítulos.

Un narrador declarado en `voces` se oye sin mover la boca de nadie. Úsalo poco: el usuario prefiere que la historia la cuenten los personajes hablando.

## Cuándo pasa algo

En `cambia`, `golpeEn`, `foco` y `sonidos`, el momento puede ser: segundos (`1.2`), `"palabra:perdimos"` (cuando se dice), `"frase:2"` (empieza la segunda línea), `"frase:1.fin"`, o `"fin"`. Usa palabras y frases: si cambia la voz, todo se reacomoda solo.

## Música y sonidos

```json
"musica": { "animo": "triste", "giro": "foto", "despues": "tierna", "sube": ["abrazo"], "volumen": 1 }
```

- `animo`: `triste, tierna, romantica, alegre, epica, suspenso, ninguna`. La música se compone por código, cambia de acorde en los cortes y baja sola cuando alguien habla. Se puede monetizar.
- `giro`: plano donde cambia al ánimo de `despues`. `sube`: planos donde crece; si no está, el último.
- Canción del usuario: `{"archivo": "cancion.mp3", "desde": 34.5, "volumen": 0.9}`. Avísale si la canción es de otra persona: puede bloquear la monetización.
- Pista propia ya mezclada (música con efectos): `{"archivo": "pista.wav", "nivela": false}`. Respeta tus niveles y solo baja un poco cuando alguien habla. Sin `nivela: false`, los efectos suaves se inflan y el volumen sube y baja en cada frase.
- `sonidos` en un plano: `[["ladrido", 0.5], ["trueno", "palabra:nunca", -12], ["mi-audio.wav", 0]]` (nombre, momento, volumen en dB). Lista: `E catalogo sonidos`.
- Ya suenan solos: lluvia, viento, ciudad, gente, pájaros, grillos, olas, fuego, pasos, gotas en el paraguas, notificaciones, vibración, papel y golpes de cámara.

## Subtítulos

`"subtitulos": "clasico"` (`clasico, limpio, rosa, comic`) o con ajustes: `{"estilo": "clasico", "palabras": 2, "altura": 0.72, "resalta": "FF5A7A"}`. Salen de los tiempos reales de la voz, palabra por palabra. Van apagados si no los pides.

## Gráficos

`graficos`: títulos, transiciones, cierres, contadores y partículas animados encima del video. Ver `references/graficos.md`.
