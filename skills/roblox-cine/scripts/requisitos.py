"""Revisa que la computadora tenga lo necesario (Mac, Windows o Linux) y dice cómo instalar lo que falte."""
import importlib.util, os, shutil, subprocess, sys
from pathlib import Path
def revisa():
    so = 0 if sys.platform == "darwin" else 1 if os.name == "nt" else 2; mal = []; sale = lambda a: subprocess.run([shutil.which(a[0]), *a[1:]], capture_output=True, text=True).stdout if shutil.which(a[0]) else ""
    def di(ok, que, *como): print(("✓ " if ok else "✗ ") + que + ("" if ok else "  →  " + como[so])); ok or mal.append(que)
    v = sale(["node", "-v"]).strip().lstrip("v"); di(v and int(v.split(".")[0]) >= 22, f"Node 22 o más nuevo ({v or 'no está'})", "brew install node", "winget install OpenJS.NodeJS.LTS", "https://nodejs.org (nvm install 22)")
    f = sale(["ffmpeg", "-hide_banner", "-filters"]); di(bool(f), "ffmpeg", "brew install ffmpeg", "winget install Gyan.FFmpeg", "sudo apt install ffmpeg"); f and " ass " not in f and print("• Tu ffmpeg no pone subtítulos ni letreros. Si los quieres: " + ("brew install ffmpeg-full && brew link --overwrite --force ffmpeg-full", "winget install Gyan.FFmpeg", "sudo apt install ffmpeg")[so])
    di(sys.version_info >= (3, 10), f"Python 3.10 o más nuevo ({sys.version.split()[0]})", "brew install python", "winget install Python.Python.3.12", "sudo apt install python3")
    fa = [p for m, p in (("numpy", "numpy"), ("scipy", "scipy"), ("PIL", "pillow")) if not importlib.util.find_spec(m)]; di(not fa, "numpy, scipy y pillow", *[f'"{sys.executable}" -m pip install {" ".join(fa)}'] * 3)
    r = subprocess.run([shutil.which("node"), str(Path(__file__).with_name("render.mjs")), "navegador"], capture_output=True, text=True) if v else None; b = (r.stdout.strip().splitlines() or [""])[-1] if r and not r.returncode else ""; di(bool(b), f"Navegador para dibujar ({b or 'no encontré Chrome, Edge ni Chromium'})", "instala Google Chrome", "instala Google Chrome", "npx -y playwright install --with-deps chromium  (o indica su ruta en la variable CHROME)")
    di(so < 2 or bool(shutil.which("espeak-ng") or shutil.which("espeak")), "Voz gratis de prueba", "", "", "sudo apt install espeak-ng")
    if v:
        import graficos; "--instala" in sys.argv and graficos.instala(True); h, k = graficos.hay(), graficos.skill(); print(f"{'✓' if h else '•'} HyperFrames para títulos y transiciones" + ("" if h else ": se instala solo la primera vez que lo uses, o ya con «requisitos --instala»")); h and not k and print("• Falta la skill de HyperFrames (para gráficos a medida): «requisitos --instala»")
    print(("✓" if importlib.util.find_spec("modal") else "•") + " Modal, opcional, para dibujar en gráficas de la nube" + ("" if importlib.util.find_spec("modal") else f': "{sys.executable}" -m pip install modal'))
    print("Todo listo." if not mal else "Falta lo marcado con ✗."); return 1 if mal else 0
if __name__ == "__main__": sys.exit(revisa())
