# Gráficos animados (HyperFrames)

El 3D cuenta la historia; los gráficos la rematan: el título que engancha, el salto de tiempo, el cierre que pide un comentario. Van en `historia.json`, en `graficos`, y los anima HyperFrames con fondo transparente encima del video. Si no está instalado, se instala solo la primera vez (necesita internet y Node 22). `E requisitos --instala` lo deja listo de antes, con su skill.

```json
"graficos": [
  { "tipo": "titulo", "texto": "Volveré", "sub": "cuida mi bufanda", "plano": "mudanza", "dura": 1.7 },
  { "tipo": "bloques", "plano": "diez-despues", "en": "corte", "color": "#e0803a" },
  { "tipo": "fecha", "texto": "10 años después", "plano": "diez-despues", "en": 0.5 },
  { "tipo": "corazones", "plano": "abrazo", "en": 0.4, "color": "#ff4f7b" },
  { "tipo": "cierre", "texto": "¿Tú volverías por él?", "sub": "Cuéntame", "plano": "abrazo", "en": "fin", "dura": 1.8 }
]
```

| `tipo` | Qué es | Cuándo |
|---|---|---|
| `titulo` | Letras con cuerpo que entran una por una; `sub` opcional | Los primeros 2 segundos |
| `fecha` | Rótulo que se escribe solo | "3:00 AM", "10 años después" |
| `nombre` | Placa que entra por la izquierda; `sub` para el dato | Presentar a alguien |
| `golpe` | Estallido de cómic | Un susto, un portazo, "¡NO!" |
| `bloques` | Cortina de bloques que tapa y destapa | Cambiar de lugar o de tiempo |
| `capitulo` | La misma cortina con texto | "Parte 2" |
| `cierre` | Oscurece y pregunta; `sub` es un botón | Los últimos 2 segundos |
| `contador` | Número que sube: `de`, `a` y `texto` | "3650 días esperando" |
| `corazones`, `estrellas`, `confeti` | Lluvia de figuras | Amor, magia, triunfo |
| `barras` | Franjas negras de cine | Un momento serio |
| `propio` | Tu propio HTML: `"html": "graficos/algo.html"` | Lo que no esté arriba |

- **Cuándo entra:** `plano` y `en` (segundos desde que empieza el plano). `en` acepta `"palabra:nunca"`, `"fin"` (termina con el plano) y `"corte"` (centrado en el corte donde empieza el plano: es lo que necesita `bloques`). Sin `plano`, `en` son segundos del video.
- **Opciones:** `dura`, `color`, `lugar` (`arriba`, `centro`, `abajo`), `tam` (1 es normal), `semilla`.
- **Revisa siempre** con `E graficos <proyecto>`: deja `pruebas/graficos.jpg`, cada gráfico sobre su plano. Mira que no tape caras ni choque con los subtítulos, que van a media altura baja.
- **Mide:** dos o tres por cada 15 segundos. Un gráfico en cada plano cansa.
- Van debajo de los subtítulos y en su propio archivo: cambiar uno no vuelve a dibujar el 3D.

## A medida (`propio`)

Un HTML con `<style>`, marcas y `<script>`. Usa `ID` como identificador: se reemplaza por uno único. En el guion ya existe `tl`, una línea de tiempo de GSAP en pausa que empieza en 0. Nada de `Math.random()`, relojes ni red. Fuentes que ya vienen: Inter, Montserrat, Archivo Black, Space Mono, Playfair Display, League Gothic.

```html
<style>#ID{left:10%;top:40%}#ID .x{font:900 120px "Archivo Black";color:#fff}</style>
<div class="x">3:00 AM</div>
<script>tl.fromTo("#ID .x",{opacity:0,y:60},{opacity:1,y:0,duration:.4,ease:"power4.out"},0);tl.to("#ID .x",{opacity:0,duration:.2},1.7);</script>
```

Para algo más grande (una intro completa, un mapa, letras de canción con diseño propio), lee la skill `hyperframes` y arma su proyecto aparte.
