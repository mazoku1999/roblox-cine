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

Por defecto todo se dibuja en tu computadora, gratis. Si tienes una cuenta de [Modal](https://modal.com), puede repartir el video entre varias tarjetas gráficas:

```bash
python -m pip install modal
python -m modal token new --profile micuenta
python skills/roblox-cine/scripts/estudio.py final mi-video --en modal --cuenta micuenta
```

Un video de 25 segundos en 1080x1920 salió en 97 segundos con 10 gráficas y costó US$0.40. Dice el costo antes de empezar y se apaga solo al terminar.

## Aviso

Proyecto independiente. No está afiliado a Roblox Corporation ni respaldado por ella. Incluye [three.js](https://threejs.org) (licencia MIT).
