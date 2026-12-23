"""Qwen3-TTS (Apache 2.0) en una GPU de Modal: voces nuevas desde una descripción, o líneas con una voz de referencia propia.
   MODAL_PROFILE=<cuenta> modal run voz_modal.py --guion pedido.json   (lo llama voces.py)
   Lee los modelos del volumen roblox-cine-voces en modo solo lectura; si no existen ahí, los baja a la máquina temporal."""
import json, os, time
from pathlib import Path
import modal

app = modal.App("roblox-cine-voces"); vol = modal.Volume.from_name(os.environ.get("VOZ_VOLUMEN", "roblox-cine-voces"), create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.11").apt_install("ffmpeg", "sox", "libsndfile1")
         .pip_install("torch==2.7.1", "torchaudio==2.7.1", index_url="https://download.pytorch.org/whl/cu128")
         .pip_install("transformers==4.57.3", "accelerate==1.12.0", "einops", "soundfile", "librosa", "onnxruntime==1.20.1", "sox==1.5.0", "numpy<2.3", "huggingface_hub<1.0")
         .pip_install("qwen-tts==0.1.1", "faster-qwen3-tts==0.3.2", extra_options="--no-deps"))

@app.function(image=image, gpu="A10G", volumes={"/vol": vol.read_only()}, timeout=1200, memory=16384, max_containers=1, scaledown_window=2)
def hablar(g: dict):
    import numpy as np, torch
    from faster_qwen3_tts import FasterQwen3TTS
    t0 = time.time(); out = []; M = {}
    def modelo(n):
        if n not in M:
            r = f"/vol/voz/{n}"
            if not os.path.exists(r + "/config.json"): from huggingface_hub import snapshot_download; r = snapshot_download(f"Qwen/{n}")
            M.clear(); torch.cuda.empty_cache(); M[n] = FasterQwen3TTS.from_pretrained(r, device="cuda", dtype=torch.bfloat16, attn_implementation="sdpa")
        return M[n]
    pcm = lambda a: (np.clip(np.asarray(a, np.float32).reshape(-1), -0.98, 0.98) * 32767).astype(np.int16).tobytes()
    for p in g["personajes"]:
        if p.get("ref_wav"):
            m = modelo("Qwen3-TTS-12Hz-1.7B-Base"); open("/tmp/ref.wav", "wb").write(p["ref_wav"])
            for k, t in enumerate(p["lineas"]):
                torch.manual_seed(p.get("semilla", 11) + k); pz, sr = [], 24000
                for a, sr, _ in m.generate_voice_clone_streaming(text=t, language=g["idioma"], ref_audio="/tmp/ref.wav", ref_text=p["ref_texto"], chunk_size=8, max_new_tokens=900, temperature=0.6, top_k=30, top_p=0.9, repetition_penalty=1.05, xvec_only=False, append_silence=True): pz.append(np.asarray(a, np.float32).reshape(-1))
                out.append((f"{p['id']}_{k + 1}", pcm(np.concatenate(pz)), int(sr)))
        else:
            m = modelo("Qwen3-TTS-12Hz-1.7B-VoiceDesign")
            for i in range(g.get("tomas", 3)): torch.manual_seed(p.get("semilla", 11) + i * 37); w, sr = m.generate_voice_design(text=" ... ".join(p["lineas"]), instruct=p["voz"] + " Leave a long natural pause between sentences.", language=g["idioma"], temperature=p.get("temp", 0.8)); out.append((f"{p['id']}_toma{i + 1}", pcm(w[0]), int(sr)))
    return out, time.time() - t0

@app.local_entrypoint()
def main(guion: str):
    import wave
    g = json.loads(Path(guion).read_text()); c = Path(guion).parent
    for p in g["personajes"]:
        if p.get("ref"): p["ref_wav"] = Path(p.pop("ref")).read_bytes()
    A, seg = hablar.remote(g)
    for n, b, sr in A:
        with wave.open(str(c / f"{n}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b)
    print(f"GPU usada {seg:.0f} s, unos US${seg / 3600 * 1.15:.3f}")
