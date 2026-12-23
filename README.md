# roblox-cine

Probada en Mac, Windows y Linux.

Skill para agentes de IA que hace imágenes y videos de historias con personajes de bloques, con calidad de cine: ropa a partir de una imagen, expresiones, lugares a medida, cámara, voces con la boca sincronizada, música y efectos. Todo se dibuja en 3D por código.

## Instalar

```bash
npx skills add mazoku1999/roblox-cine
```

O copia la carpeta `skills/roblox-cine` a la carpeta de skills de tu agente (`~/.claude/skills`, `.agents/skills`...). Después pídele algo como: "hazme un personaje con esta ropa" o "un video de 15 segundos sobre...".

## Requisitos

Mac, Windows o Linux, con Chrome (o Edge o Chromium), ffmpeg, Node 22 y Python 3.10 o más nuevo con `numpy scipy pillow`. Este comando revisa qué falta y cómo instalarlo:

```bash
python3 skills/roblox-cine/scripts/estudio.py requisitos
```

En Windows es `python` en lugar de `python3`. Sin tarjeta gráfica también funciona, pero dibuja con el procesador y es mucho más lento.

## Aviso

Proyecto independiente. No está afiliado a Roblox Corporation ni respaldado por ella. Incluye [three.js](https://threejs.org) (licencia MIT).
