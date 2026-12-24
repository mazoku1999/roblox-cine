# roblox-cine

Probada en Mac, Windows y Linux.

Skill para agentes de IA que hace imágenes y videos de historias con personajes de bloques, con calidad de cine: ropa a partir de una imagen, expresiones, lugares a medida, cámara, voces con la boca sincronizada, música, efectos, y títulos y transiciones animados. Todo se dibuja en 3D por código.

## Instalar

```bash
npx skills add mazoku1999/roblox-cine -g
```

Con `-g` queda global: sirve en cualquier carpeta. Sin `-g` se instala solo en el proyecto donde estés. Para actualizarla, corre el mismo comando; antes respalda `biblioteca` y `references/reglas.md` si los cambiaste.

O copia la carpeta `skills/roblox-cine` a la carpeta de skills de tu agente: `~/.claude/skills` para que sea global, o `.claude/skills` dentro de un proyecto para que sea solo de ese. Después pídele algo como: "hazme un personaje con esta ropa" o "un video de 15 segundos sobre...".

## Requisitos

Mac, Windows o Linux, con Chrome (o Edge o Chromium), ffmpeg, Node 22 y Python 3.10 o más nuevo con `numpy scipy pillow`. Este comando revisa qué falta y cómo instalarlo:

```bash
python3 skills/roblox-cine/scripts/estudio.py requisitos --instala
```

Con `--instala` pone también [HyperFrames](https://github.com/heygen-com/hyperframes), que anima los títulos, transiciones y cierres. Si no lo haces, se instala solo la primera vez que un video lo use.

En Windows es `python` en lugar de `python3`. Sin tarjeta gráfica también funciona, pero dibuja con el procesador y es mucho más lento.

## Más rápido, en la nube (opcional)

Por defecto todo se dibuja en tu computadora, gratis. Si tienes cuenta en [Beam](https://beam.cloud), [Daytona](https://daytona.io) o [Modal](https://modal.com), puede usar sus tarjetas gráficas. Dice el costo antes de empezar y se apaga solo al terminar.

**Beam** (RTX 4090 con OpenGL, igual que en tu computadora). La primera vez instala lo que necesita y te dice cómo iniciar sesión:

```bash
python skills/roblox-cine/scripts/estudio.py final mi-video --en beam --gpus 3
```

**Daytona** (también RTX 4090 con OpenGL). La primera vez te dice qué instalar y qué plantilla crear:

```bash
python skills/roblox-cine/scripts/estudio.py final mi-video --en daytona --gpus 2
```

**Modal:**

```bash
python -m pip install modal
python -m modal token new --profile micuenta
python skills/roblox-cine/scripts/estudio.py final mi-video --en modal --cuenta micuenta
```

Medido con un video de 25 segundos en 1080x1920:

| | Dibujo | Costo aproximado |
|---|---|---|
| Beam, 3 gráficas | 116 s | US$0.20 |
| Beam, 1 gráfica | 194 s | US$0.11 |
| Daytona, 1 gráfica | 152 s | US$0.07 |
| Daytona, 2 gráficas | 106 s | US$0.15 |
| Modal, 10 gráficas | 97 s | US$0.40 |

## Aviso

Proyecto independiente. No está afiliado a Roblox Corporation ni respaldado por ella. Incluye [three.js](https://threejs.org) (licencia MIT).
