# Dirección: cómo contar para que la gente se quede

## La historia

Lo que mejor funciona: **escenas con diálogo entre personajes**, con algo concreto en juego, no un narrador explicando.

1. **0 a 1.5 s, el gancho.** Una frase o imagen que abre una pregunta: "Llegaste tarde... otra vez", un perro solo bajo la lluvia, una pantalla con "ya no me busques". Nada de presentaciones ni títulos.
2. **El choque.** Dos personas quieren cosas distintas. Frases cortas, de 3 a 9 palabras, con lo importante al final. Que callen algo.
3. **El giro.** Un objeto, un mensaje o una frase cambia lo que creíamos.
4. **El cierre.** Una imagen que se queda: el abrazo, la foto, la silla vacía. Mejor si invita a verlo otra vez o a la parte 2.

Un objeto que vuelve (la foto, el collar, el paraguas) vale más que tres frases. Escribe como se habla en Latinoamérica, sin palabras de libro. Lee cada línea en voz alta: si suena a doblaje, córtala.

## Los planos

- **Cambia de tamaño en cada corte.** General, luego medio, luego primer plano. Dos planos iguales seguidos parecen un error.
- **La emoción se ve en la cara:** para la frase que duele, `primer` o `primerisimo`. Guárdalo para ese momento.
- **Quien escucha también actúa.** Un plano de reacción sin diálogo, de 0.8 a 1.5 s, después de la frase fuerte, pega más que la frase.
- **Muestra el objeto** con `detalle` o con `foco: ["mano", "cara", t]`.
- **Duración:** 1.2 a 3.5 s por plano. Más largo solo si algo cambia adentro: usa `cambia`, camina o mueve la cámara.
- **Empieza o termina con `general` o `entero`** para que se sepa dónde están y se luzca el lugar.
- Dos personas hablando: `dos` para situar, luego uno y otro. No tienes que cuidar los ejes; el motor los mira hacia lados opuestos.

## La cámara dice algo

| Momento | Cámara |
|---|---|
| Se da cuenta de algo | `acerca-fuerte` en `primer` |
| Susto, revelación | `golpe` con `golpeEn: "palabra:..."` |
| Soledad, final | `["aleja", "sube"]` en `entero` o `general` |
| Discusión, miedo | `temblor` |
| Poder, amenaza | `altura: "baja"` |
| Fragilidad | `altura: "alta"` |
| Paseo, llegada | `sigue` |
| Calma, ternura | `acerca-suave`, `orbita-suave` |

Si todo se mueve, nada destaca. Deja `fija` alguna.

## La actuación

- Pon `emocion` a todos los que salen, no solo a quien habla.
- Cambia de emoción **dentro** del plano con `cambia` y una palabra. Es lo que hace que parezcan vivos: triste, escucha la frase, y rompe en llanto.
- `vista: "abajo"` antes de decir algo difícil y `"frente"` al decirlo.
- Dales algo en la mano o algo que hacer. Personajes quietos y de pie parecen juguetes.
- Las lágrimas funcionan una o dos veces por video.

## Lugar y luz

La lluvia de noche, el atardecer y la nieve levantan cualquier escena. Elige el lugar por lo que se siente, no por lógica. Mantén el mismo escenario dentro de una escena y cambia para saltar en el tiempo. Contraste que funciona: recuerdo cálido (`parque-en-otono`) contra presente frío (`calle-de-noche-con-lluvia`).

## Ritmo por duración

| Video | Planos | Líneas |
|---|---|---|
| 8 s | 3 a 4 | 2 a 3 |
| 15 s | 5 a 7 | 4 a 6 |
| 30 s | 10 a 14 | 8 a 12 |
| 60 s | 20 a 26 | 15 a 22 |

Para TikTok con pago por vistas se necesita más de un minuto. Dilo si el usuario quiere monetizar.
