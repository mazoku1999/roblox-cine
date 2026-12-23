# Ropero: vestir a cualquiera sin programar

Contenido: [Cómo armar un traje](#cómo-armar-un-traje) · [Prendas](#prendas) · [Telas](#telas) · [Estampar el pecho](#estampar-el-pecho-y-la-espalda) · [Pieza libre](#pieza-libre) · [Pelo y cara](#pelo-y-cara)

Todo va en el personaje, dentro de `historia.json`. Mira `recursos/hojas/prendas.jpg`, `estampados.jpg`, `simbolos.jpg` y `peinados.jpg` antes de elegir. `E catalogo opciones` da los nombres; `recursos/catalogo.json` trae las opciones de cada prenda con su valor por defecto. La validación avisa si una opción no existe.

## Cómo armar un traje

De adentro hacia afuera: piel y pelo → `ropa` (lo pegado al cuerpo) → `mas` (lo que tiene volumen).

```json
"heroe": {
  "tipo": "boy", "piel": "#1b1b20", "peinado": "rapado", "pelo": "#1b1b20",
  "ropa": {
    "torso": ["#1b1b1f", "telarana", { "simbolo": "arana", "color": "#d01a22", "x": 128, "y": 104, "tam": 104 }],
    "manga": "#16393f",
    "pantalon": { "color": "#1b1b1f", "patron": "malla", "lineas": "#c4cad2" }
  },
  "mas": [
    ["mascara", { "color": { "color": "#1f1f22", "patron": "telarana" }, "ojos": { "forma": "picudos", "borde": "#a30f13" } }],
    ["capucha", { "color": "#a30f13", "forro": "#3f0d0e", "punta": 0.7 }],
    ["chaqueta", { "color": "#16393f", "forro": "#a30f13", "ribete": "#a30f13", "abierta": 0.8, "vuelta": 0.3, "cuello": "" }],
    ["shorts", { "color": "#22262e" }], "cinto", ["tenis", { "color": "#a30f13", "puntera": "#a30f13", "sueltas": true }],
    ["guantes", { "color": "#333335", "punta": "#a30f13" }]
  ]
}
```

Así se escribe un traje completo tomado de un dibujo.

`ropa` acepta tela en `torso`, `manga`, `pantalon`, `medias`, `zapatos` y `guantes`. Para trajes disparejos agrega `Izq` o `Der` (como se ven en pantalla): `mangaIzq`, `pantalonDer`, `zapatosIzq`.

## Prendas

| Qué | Prendas | Opciones que más cambian el resultado |
|---|---|---|
| Arriba | `chaqueta`, `sudadera`, `chamarra` (cuero), `bomber`, `acolchada`, `frac`, `abrigo`, `gabardina`, `bata`, `kimono`, `tunica` | `abierta` 0 a 1 · `largo` 0 cintura, 0.6 muslo, 1.3 rodilla, 1.85 suelo · `cuello`: `alto, mao, solapa, peludo, capucha, cruzado` o vacío · `mangas`: `largas, cortas, remangadas, anchas, no` · `forro` · `vuelta` (ancho del forro visible) · `ribete` · `punos` · `cierre` · `botones` · `bolsillos` (`"parche"`) · `inflada` · `faja` · `logo` y `espalda` (un sello, ver abajo) |
| Vestidos | `vestido` | `largo`, `vuelo`, `olanes` (pisos), `tul`, `orilla`, `cinta`, `mono`, `escote`: `redondo, v, corazon, barco, strapless` · `mangas`: `globo, largas, no` |
| Abajo | `pantalones`, `shorts`, `cargo` | `largo` 0.5 a 1 · `ancho` 1 a 1.4 · `forma`: `recto, campana, globo` · `rotos` · `franja` · `ribete` |
| Pies | `tenis`, `botas`, `tacones`, `sandalias` | `suela`, `agujetas`, `sueltas`, `logo`, `luces`, `plataforma` · botas: `cana` 0.25 a 1, `hebillas`, `vuelta`, `pelo`, `tacon`, `puntera` |
| Cabeza | `capucha`, `mascara`, `casco`, `gafas`, `orejitas`, `cuernitos` | capucha: `punta`, `orejas` (`gato, oso, conejo, zorro`), `abajo`, `cordones` · máscara: `tipo` (`completa, pasamontanas, media, medica, antifaz, calavera, zorro, demonio, led`), `ojos`, `capas`, `filtros` · casco: `tipo` (`moto, abierto, espartano, robot`), `visor`, `transparente`, `franja`, `adorno` (`cresta, cuernos, antenas, aleta, gato`) · gafas de aviador: `arriba` (en la frente o en los ojos), `marco`, `lente`, `correa` |
| Armadura | `coraza`, `hombreras`, `brazales`, `grebas` | `color`, `adorno`, `gema`, `simbolo` · hombreras: `tipo` (`redonda, picos, placas, pelo`) |
| Detalles | `cinto`, `guantes`, `cola`, `alasDe`, `aura` | cinto: `hebilla`, `simbolo`, `bolsas`, `cadena` · cola: `gato, zorro, demonio, dragon, conejo` · alas: `angel, murcielago, mariposa, hada, dragon, mecanicas` · aura: `fuego, electrica, brillos, corazones, sombra, hielo` |

También sirven los accesorios de siempre (`gorra`, `bufanda`, `lentes`, `capa`...), en `personajes.jpg` y `E catalogo accesorios`.

- **Una máscara completa tapa la boca.** Los ojos de la máscara sí actúan. Si el personaje habla mucho, usa `media`, `antifaz` o `led`, o escribe un momento en que se la quita: otro personaje con `"base"` y `"sin": ["mascara"]`.
- `ojos` de la máscara: `{ "forma": ..., "color", "borde", "ancho", "tam", "brilla" }`. Formas: `arana, picudos, redondos, ovalados, rasgados, felices, triangulo, corazon, estrella, equis, cuadrados, visor`.
- La máscara `led` muestra emociones y boca en pixeles (`luz` es su color); es la mejor para robots y DJ. Se leen mejor las de ojos y cejas marcados: `feliz, risa, enojo, sorpresa, susto, panico, amor, guino, dormido, mareado`.
- `ojos` y `capas` valen en las máscaras que tapan la cara; `boca`, en `pasamontanas`; `filtros`, en `completa` y `media`; `luz`, solo en `led`.
- El vinilo refleja el fondo: en un lugar claro los bordes se ven blancos. Para un impermeable discreto usa `plastico`.
- Colas, alas y auras se mueven solas. Faldas y abrigos siguen a las piernas al caminar o sentarse.
- Con pantalón largo, las agujetas quedan tapadas.

## Telas

Donde va un color puede ir una tela:

```json
{ "color": "#a81c2c", "patron": "escoces", "lineas": "#1c2a4a", "escala": 1.2, "gira": 0, "acabado": "satin" }
```

- `patron`: ver `estampados.jpg`. También vale el nombre de un símbolo (`"patron": "corazon"` lo repite), `texto` con `"texto": "BTS"`, `imagen` con `"imagen": "img/logo.png"`, y `degradado` con `"hasta"` y `"medio"`.
- `lineas`: segundo color. `color3`: tercero, en los que lo usan. `escala`: 2 lo hace el doble de fino.
- `acabado`: `mate, satin, seda, cuero, vinilo, metal, mate_metal, plastico, goma, terciopelo, neon, espejo, cristal, tul`. `brilla`: luz propia.

Los colores muy saturados suben bajo la luz del set. Si se ve más chillón que la referencia, oscurécelo un 10 a 15 %.

## Estampar el pecho y la espalda

`torso` es `[tela, capa, capa...]`. El pecho mide 256 × 256: 128 es el centro, y hacia abajo crece.

- Dibujo del catálogo: `"camisa"`, `["corbata", "#7a1f2a"]`, `"musculos"`, `"tirantes"`, `"telarana"`...
- **Símbolo:** `{ "simbolo": "rayo", "color": "#ffd23a", "x": 128, "y": 120, "tam": 110, "borde": "#1c1c22", "gira": 10 }`.
- **Cualquier dibujo:** `{ "trazo": "M10 0L90 50L10 100Z", "caja": 100, "color": "#fff", "x": 128, "y": 120, "tam": 90 }`. Escribe el emblema de la referencia como trazo SVG dentro de una caja de 100 × 100. `"linea": 6` dibuja solo el contorno. `"par": 1` lo repite en espejo.
- **Texto:** `{ "texto": "07", "tam": 90, "color": "#fff", "borde": "#000" }`. **Imagen del usuario:** `{ "imagen": "img/logo.png", "tam": 120 }`.
- **Zona de otro color:** `{ "zona": [[0,0],[90,0],[60,256],[0,256]], "tela": {...}, "espejo": 1 }`.
- `"atras": true` lo pone también en la espalda; `"atras": "solo"`, solo ahí.

## Pieza libre

Para lo que no está en ninguna lista: una mochila cohete, un collar de dientes, una antena, un brazo de robot.

```json
["pieza", { "en": "espalda", "formas": [
  { "cilindro": [0.2, 0.24, 1.1], "en": [0.35, 0, -0.3], "color": "#c9ccd4", "material": "metal", "espejo": true },
  { "cono": [0.2, 0.35], "en": [0.35, 0.7, -0.3], "color": "#e8483c", "espejo": true },
  { "esfera": [0.14, 0.3, 0.14], "en": [0.35, -0.75, -0.3], "color": "#ffb030", "brilla": 3, "espejo": true }
], "anima": "" }]
```

- `en` (de la pieza): `cabeza, sombrero, cuello, pecho, espalda, cintura, hombros, brazos, antebrazos, manos, muslos, piernas, pies`. En singular con `-izq` o `-der`, solo un lado: `antebrazo-der`. En plural va a los dos, en espejo.
- **Dónde está el cero de cada parte:** `cabeza` en su centro (la cara en z 0.7, el pelo hasta 0.95); `sombrero` en lo alto de la cabeza; `cuello` entre los hombros; `pecho` al frente del pecho y `espalda` atrás, los dos a media altura; `cintura` al centro del cinturón (el frente en z 0.5); brazos, manos, piernas y pies en el centro de su bloque, de 1 × 1. Una chaqueta sobresale 0.1 del cuerpo, un abrigo abierto 0.2 y una capucha caída 0.45 por atrás: una mochila va en `espalda` con z −0.45.
- Orientación: `cilindro`, `cono` y `torno` van parados (eje y); `aro` mira al frente. `gira: [90, 0, 0]` los acuesta hacia la cámara.
- Formas: `caja [ancho, alto, fondo]`, `esfera`, `domo`, `cilindro [r arriba, r abajo, alto]`, `cono [r, alto]`, `aro [radio, grueso]`, `torno [[r, y]...]`, `tubo [[x,y,z]...]` con `grosor` (`[0.1, 0.02]` lo adelgaza), `trazo` y `simbolo` (recortados en 3D, con `alto` y `grosor`), `texto`, `imagen`, y `grupo: [formas...]`, que las mueve y gira juntas: `{ "grupo": [ {...}, {...} ], "en": [0, 0.5, -0.3], "gira": [0, 0, 20] }`.
- Cada forma: `en` (su centro), `gira` en grados, `color` o `tela`, `material` (`metal, cuero, tela, madera, punto, concreto`), `brilla`, `redondo`, `escala`, `espejo`, `repite: [veces, [dx,dy,dz], [gx,gy,gz]]`.
- `anima`: `flota, gira, mece, late`. `esconde`: `["pelo"]` o `["cara"]`.
- Medidas: la cabeza mide 1.4 de ancho y el pecho 2 × 1.86 × 1. +x es la derecha de la pantalla y +z hacia la cámara. En `cabeza` el cero es el centro, y la cara está en z 0.7.

## Pelo y cara

- `peinado`: ver `peinados.jpg`. `pelo2`: segundo color, `"#ff7ab8"` (puntas) o `{ "color": "#8a4af0", "modo": "mitad" }` (`puntas, mitad, mechas, fleco`). `broche`: color o `false`.
- `ojos`: color del iris. `labios`, `cejas`: color.
- `marcas`: siempre visibles: `pecas, cicatriz, curita, lunar, ojeras, sonrojo, tiznado`, `["maquillaje", "#d04a8a"]`, `["pintura", "#c8202a"]`.

La forma de la cara, la cabeza y el cuerpo no se cambia.
