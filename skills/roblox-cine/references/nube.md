# Dibujar en la nube (opcional): Beam, Daytona o Modal

Lo normal es dibujar en la computadora del usuario: es gratis. La nube sirve cuando el video es largo, hay prisa o la computadora no tiene tarjeta gráfica. **Nunca lo uses sin que el usuario lo pida o acepte el costo**: sale de su crédito.

| | `--en beam` | `--en daytona` | `--en modal` |
|---|---|---|---|
| Medido: 25 s a 1080x1920 | 3 RTX 4090: 116 s, unos US$0.20 · 1 sola: 194 s, unos US$0.11 | 1 RTX 4090: 152 s, unos US$0.07 · 2 gráficas: 106 s, unos US$0.15 | 10 L40S: 97 s, US$0.40 |
| Cómo dibuja | OpenGL normal, igual que la computadora | OpenGL normal, igual que la computadora | traducido a CUDA |
| Cuenta | plan de US$20 al mes, con ese uso incluido | saldo que sirva para «GPU Sandbox»; el gratis de bienvenida no sirve | crédito gratis mensual |

## Beam

```bash
E final mi-video --en beam --gpus 3
```

- La primera vez instala solo el programa de Beam (en `~/.cache/roblox-cine/beam`) y prepara la imagen, unos 2 minutos más. Si falta la cuenta, dice qué orden correr; el usuario acepta en su navegador.
- `--gpus` de 1 a 5 (tope del plan Developer). Una es lo más barato; tres, lo equilibrado. `--cuenta` elige otro contexto guardado de Beam.
- Imprime el costo antes de empezar y **borra sus máquinas al terminar**, también si falla. Si se corta la conexión, se apagan solas a los 5 minutos. No toca otras apps de la cuenta.
- Usa máquinas virtuales (`beam.VM`), que traen el controlador NVIDIA completo. Las funciones normales de Beam (`@function`) solo dan CUDA: ahí Chrome no ve la gráfica.

## Daytona

```bash
E final mi-video --en daytona
```

- **Una sola vez:** instalar el CLI oficial `daytona-v0`, iniciar sesión (`daytona-v0 login`, opción del navegador) y crear en su panel la plantilla `roblox-cine-4090`. Si falta algo, la orden dice exactamente qué y con qué valores. No hacen falta llaves.
- **Dos gráficas con `--gpus 2`.** Las cuentas de nivel 1 permiten una por zona: la RTX 4090 de la plantilla en EE. UU. y otra en Europa, donde el modelo lo pone Daytona (suele ser RTX PRO 6000: más rápida y más cara). Si la segunda no arranca, sigue con una.
- **Elegir el modelo:** lo fija la plantilla; para otro, cambia «GPU type» al crearla. El CLI 0.x y su MCP solo aceptan la cantidad. El CLI 2 (`daytona sandbox create-gpu --gpu-type`) sí deja elegir, pero Daytona aún no lo activa en todas las cuentas (dic 2026: `FEATURE_NOT_ENABLED`).
- **Borra la máquina al terminar**, si falla o si se cancela. Además nace con hora de caducidad, por si se corta la conexión.
- **Nunca dibuja con el procesador:** si a la máquina le faltan los nombres de las librerías de NVIDIA, los crea; si aun así no usa la gráfica, la cambia por otra en segundos, y si ninguna sirve, para y avisa. Beam hace la misma comprobación.

## Modal

```bash
E final mi-video --en modal --cuenta NOMBRE --gpus 10
```

- **Cuentas:** `E modal` lista las conectadas en esa computadora. `E modal NOMBRE` deja una fija, para no repetir `--cuenta`. `E modal NOMBRE --en modal` hace que siempre se dibuje allá, y `--en aqui` lo deshace. Si hay varias y ninguna fija, pregunta cuál.
- **Sin cuenta conectada:** `python -m pip install modal` y `python -m modal token new --profile NOMBRE`; el usuario acepta en su navegador. Tú nunca escribas ni muestres sus claves. Todas viven en `~/.modal.toml`: copiando ese archivo a otra computadora se llevan todas.
- **"Payment method":** Modal pide una tarjeta registrada para usar gráficas, aunque el crédito gratis se gaste primero. Eso lo hace el usuario en su página.
- **Costo:** se imprime antes de empezar. Medido: 25 s de video en 1080x1920 con 10 gráficas L40S, 97 segundos y US$0.40. Un minuto ronda US$1. La primera vez de cada cuenta tarda unos 3 minutos más, en preparar la máquina.
- **Usar 1 o 10 gráficas cuesta casi lo mismo;** 10 solo terminan antes. El plan gratis permite 10.
- **Se apaga solo** al terminar cada escena. Si algo se cuelga, se corta por tiempo; lo ya hecho queda guardado y no se repite.
- `--tarjeta`: `L40S` (la mejor relación), `A10`, `L4` o `T4`.

Lo que cambia: las letras *dentro* de la escena (pantalla del celular, carteles) usan fuentes parecidas, porque las de Mac o Windows no están en la nube. Si una pantalla de celular en primer plano importa mucho, dibuja ese plano aquí: corre `final` sin `--en modal` después de borrar ese archivo de `pruebas/final`. Los subtítulos, los gráficos y el sonido siempre se arman en la computadora del usuario.

**Cómo funciona.** Modal da cálculo (CUDA) pero no OpenGL ni Vulkan. `motor/graba.js` se hace pasar por WebGL y anota las órdenes de dibujo; `scripts/nube/glsl.py` traduce los shaders a CUDA, y `comun.cu` y `rt.py` rellenan los triángulos. Si agregas un shader con funciones nuevas de GLSL, prueba un plano allá: lo que falte se agrega en `scripts/nube/gl.h`.
