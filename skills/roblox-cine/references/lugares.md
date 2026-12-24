# Lugares y objetos a medida

Primero mira si un escenario listo sirve (`recursos/hojas/escenarios.jpg`): tienen más detalle. Si falta algo, agrégale `cosas`. Si no se parece a ninguno, hazlo con `interior` o `exterior`.

## Agregar objetos a cualquier lugar

```json
{ "escenario": "azotea-de-noche",
  "cosas": [ { "mueble": "mesa-redonda", "en": [0, -0.6] },
             { "mueble": "pastel", "en": [0, -0.6], "sube": 0.68, "velas": 7 },
             { "mueble": "letrero", "texto": "FELIZ DÍA", "en": [1.6, -1.8], "gira": -15 } ] }
```

- `mueble`: ver `recursos/hojas/muebles.jpg`. Cada uno tiene opciones propias (`color`, `ancho`, `texto`, `imagen`...): `recursos/catalogo.json`, en `muebles`.
- `en: [x, z]` en metros: x a la derecha, z hacia la cámara. Los personajes se paran cerca de `[0, 0.3]`, así que los muebles van con z negativa. `gira` en grados, `sube` en metros, `escala`.
- `repite: [6, [0.5, 0]]` hace una fila. `anima`: `gira, flota, mece, late, va` (cruza la escena, con `ritmo` y `recorre`).
- **Algo que no está en la lista:** `{ "formas": [...], "en": [1, -2] }`, con las mismas formas de la pieza libre de `ropero.md`, pero en metros.
- Una mesa mide 0.68 de alto, un escritorio 0.71, un buró 0.5. Úsalo en `sube` para apoyar cosas encima.

- Una cosa grande y lejana (una nube, una montaña) puede echar sombra sobre los personajes: `"sombra": false`.

## Detalles que ya vienen

Los escenarios traen cosas pequeñas en el suelo (piedritas, hojas, conchas, confeti, pétalos) y las casas están terminadas para verse de cerca: porche, faroles, canaletas, jardineras, cortinas. `"op": { "detalles": false }` los quita, para un lugar limpio o abandonado.

## Tormenta

`"clima": "tormenta"` funciona en cualquier lugar: lluvia, cielo cerrado sin estrellas, relámpagos que iluminan todo y su trueno un instante después. En interiores se ve el destello y se oye apagado. En `exterior` combínalo con `"hora": "tormenta"`. El primer relámpago cae entre el segundo 1 y el 3 del video, y luego cada 4 o 5 segundos; `luz.rayos`, en cambio, son los rayos de sol entre la neblina.

## Interior

```json
{ "lugar": "interior",
  "op": { "ancho": 6.2, "fondo": 5.2, "ambiente": "romantico", "semilla": 3,
          "pared": { "color": "#f4d8e0", "patron": "corazon", "lineas": "#ffffff" }, "piso": "madera", "colorPiso": "#8a5630",
          "ventanas": [ { "muro": "izq", "en": -0.8, "ancho": 1.5, "alto": 1.35, "cortina": "#ffb0cc" } ],
          "puertas": [ { "muro": "fondo", "en": 1.6, "color": "#6a3a20" } ] },
  "cosas": [ { "mueble": "cama", "en": [1.7, -1.8] }, { "mueble": "alfombra", "en": [-0.2, -0.6] } ] }
```

- `ambiente` pone la luz: `dia, noche, oficina, calido, neon, terror, romantico, magico`. En los oscuros agrega lámparas, velas o `neon`: son luz de verdad.
- `muro` (textura): `concreto, ladrillo, madera`. `piso`: `madera, azulejo, alfombra, concreto, marmol, tierra`. `ajedrez`: true. `brillo`: 0.5 lo hace reflejar. `vigas`, `friso`, `zocalo`: colores.
- El muro del fondo está en z −3 y los lados en x ±`ancho`/2. `en` es x en el fondo y z en los lados. Pega los muebles a la pared: z −2.7.

## Exterior

```json
{ "lugar": "exterior",
  "op": { "suelo": "pasto", "hora": "atardecer", "camino": true, "flores": true, "montes": true,
          "bosque": { "tipo": "arbol", "cuantos": 14, "estilo": "cerezo" } } }
```

- `suelo`: `pasto, pasto-seco, tierra, arena, nieve, piedra, asfalto, baldosa, madera, rosa, alien, luna, lava, nubes, hielo`. `colorSuelo` lo cambia.
- `hora`: `dia, amanecer, atardecer, noche, nublado, tormenta, rosa, alien, infierno, terror, espacio`.
- `bosque`: número u objeto con `tipo` (`arbol, pino, pino-nevado, palmera`), `cuantos`, `estilo` (`otono, cerezo, alien`) o `colores`. `casas`, `rocas`, `flores`: número o `true`. `mar`: `true` o un color. `ciudad`: edificios al fondo. `relieve`: 0 plano, 1 lomas. `luciernagas`: en la noche.
- `clima`: `lluvia`, `nieve` o `tormenta`, en la escena.

Un lugar vacío se siente falso. Pon algo cerca, algo a media distancia y algo al fondo, y al menos una luz con motivo (farol, fogata, ventana).

## Guardarlo

`E guarda <proyecto> lugar <número de escena> <nombre>`. Después, en cualquier video: `"escenario": "<nombre>"`.
