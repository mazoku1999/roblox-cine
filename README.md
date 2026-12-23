# roblox-cine

Skill para agentes de IA que hace imágenes y videos de historias con personajes de bloques, con calidad de cine: ropa a partir de una imagen, expresiones, lugares a medida, cámara, voces con la boca sincronizada, música y efectos. Todo se dibuja en 3D por código.

## Instalar

```bash
npx skills add mazoku1999/roblox-cine
```

O copia la carpeta `skills/roblox-cine` a la carpeta de skills de tu agente (`~/.claude/skills`, `.agents/skills`...). Después pídele algo como: "hazme un personaje con esta ropa" o "un video de 15 segundos sobre...".

## Requisitos

- Chrome o Chromium, `ffmpeg`, Node 22 o más nuevo, y Python 3.10 o más nuevo con `pip install numpy scipy pillow`.
- Hecha y probada en Mac con chip Apple. En Linux es experimental: sin tarjeta gráfica dibuja con el procesador, mucho más lento, y las voces gratis de prueba (`say`) solo existen en Mac.
- Si no encuentra Chrome, indica su ruta con la variable `CHROME`.

## Aviso

Proyecto independiente. No está afiliado a Roblox Corporation ni respaldado por ella. Incluye [three.js](https://threejs.org) (licencia MIT).
