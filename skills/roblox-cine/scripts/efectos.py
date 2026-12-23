"""Efectos de sonido hechos por código: animales, pasos, clima y objetos. Sin muestras de nadie."""
import numpy as np
from instrumentos import *
r = np.random.default_rng(21)
ru = lambda s: r.standard_normal(int(s * SR)); tt = lambda s: np.arange(int(s * SR)) / SR
def ladrido(f0=430, d=0.17, aspero=0.6):
    """golpe corto de garganta: tono que sube y cae, formantes de hocico y aire"""
    t = tt(d + 0.12); n = len(t); u = np.clip(t / d, 0, 1); f = f0 * (0.72 + 0.5 * np.sin(np.pi * np.clip(u * 1.25, 0, 1)) ** 0.8 - 0.28 * u) * (1 + 0.02 * filtro(r.standard_normal(n), "low", 90) * 6); fa = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * fa + 0.3 * k) / k ** 0.75 for k in range(1, 16)); s *= 1 + aspero * np.sin(fa * 0.5); s = s * 0.16 + 0.35 * r.standard_normal(n) * np.exp(-t / 0.05)
    y = sum(a * lfilter(*iirpeak(fc / (SR / 2), q), s) for fc, q, a in [(620, 2.6, 1.0), (1180, 3.2, 1.0), (2100, 4, 0.55), (3300, 4, 0.22)]); env = (1 - np.exp(-t / 0.006)) * np.where(t < d * 0.55, 1, np.exp(-(t - d * 0.55) / 0.045)); return np.tanh(y * env * 1.6)
def quejido(d=0.7, a=760, b=980, c=640):
    t = tt(d); u = t / d; f = np.interp(u, [0, 0.35, 1], [a, b, c]) * (1 + 0.012 * np.sin(2 * np.pi * 7.5 * t)); fa = 2 * np.pi * np.cumsum(f) / SR; y = np.sin(fa) + 0.42 * np.sin(2 * fa) + 0.2 * np.sin(3 * fa) + 0.06 * filtro(r.standard_normal(len(t)), "band", [900, 4000]); return y * np.sin(np.pi * u) ** 0.7
def jadeo(d=0.16, saca=True): t = tt(d); return filtro(ru(d), "band", [900, 3600] if saca else [1500, 5200]) [: len(t)] * np.sin(np.pi * t / d) ** 1.3
def cohete(lejos=0.0):
    t = tt(2.3); y = np.sin(2 * np.pi * np.cumsum(34 + 62 * np.exp(-t / 0.06)) / SR) * np.exp(-t / 0.36) * 1.1 + filtro(r.standard_normal(len(t)), "low", 900 - 500 * lejos) * np.exp(-t / 0.13) * 1.5 + filtro(r.standard_normal(len(t)), "band", [800, 5000]) * np.exp(-t / 0.03) * (0.9 - 0.7 * lejos)
    ch = np.zeros(len(t))
    for q in r.uniform(0.18, 1.7, 90): i = int(q * SR); m = min(300, len(t) - i); ch[i:i + m] += r.standard_normal(m) * np.exp(-np.arange(m) / 40) * np.exp(-q / 0.8) * r.uniform(0.2, 1)
    return y + filtro(ch, "high", 2200) * (0.42 - 0.25 * lejos)
def silbido(d=0.65): t = tt(d); f = 900 + 1900 * (t / d) ** 0.7; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + filtro(ru(d), "band", [1500, 5000]) * 0.4)[: len(t)] * (t / d) ** 0.6 * np.clip((d - t) / 0.05, 0, 1)
def pisada(tipo):
    d = 0.16; t = tt(d); x = r.standard_normal(len(t)); B0 = {"agua": ([500, 5200], 0.05), "hoja": ([1400, 7500], 0.045), "tierra": ([120, 1300], 0.03), "nieve": ([700, 3400], 0.06), "piso": ([160, 1900], 0.02)}[tipo]
    y = filtro(x, "band", B0[0]) * np.exp(-t / B0[1]) * (1 - np.exp(-t / 0.003)); y += np.sin(2 * np.pi * (95 if tipo != "nieve" else 70) * t) * np.exp(-t / 0.025) * 0.5
    if tipo in ("hoja", "nieve"): y *= 1 + 0.9 * filtro(r.standard_normal(len(t)), "low", 220) * 7
    return y
def pasos(P, a, b, hz, tipo, db, pan=0.0, fase=0.0):
    t = a + fase / hz
    while t < b: pon(P, t + r.uniform(-0.012, 0.012), pisada(tipo), db + r.uniform(-3, 1.5), pan + r.uniform(-0.1, 0.1)); t += 1 / hz
def viento(d, lo=180, hi=900, v=0.35): t = tt(d); x = filtro(r.standard_normal((2, len(t))), "band", [lo, hi]); s = filtro(r.standard_normal((2, len(t))), "band", [hi * 0.9, hi * 1.25]); g = 0.6 + v * np.sin(2 * np.pi * 0.31 * t + 1) + 0.3 * v * np.sin(2 * np.pi * 0.83 * t); return x * g + s * 0.5 * np.clip(g - 0.55, 0, 1) * 1.6
def olas(d): t = tt(d); x = filtro(r.standard_normal((2, len(t))), "band", [200, 4200]); return x * (0.35 + 0.65 * np.sin(np.pi * ((t / 3.1 + 0.15) % 1)) ** 2.2)
def pajaro(): n = r.integers(2, 5); y = []; [y.extend([(lambda t, f0, a: np.sin(2 * np.pi * np.cumsum(f0 + a * np.sin(2 * np.pi * t / t[-1] * r.uniform(0.6, 1.6))) / SR) * np.sin(np.pi * t / t[-1]))(tt(r.uniform(0.05, 0.12)), r.uniform(2700, 4600), r.uniform(200, 800)), np.zeros(int(r.uniform(0.02, 0.07) * SR))]) for _ in range(n)]; return np.concatenate(y)
def grillos(d): t = tt(d); return np.sin(2 * np.pi * 4350 * t) * np.clip(np.sin(2 * np.pi * 27 * t), 0, 1) ** 2 * (np.sin(2 * np.pi * 1.35 * t) > 0.1)
def fuego(d):
    t = tt(d); y = filtro(r.standard_normal((2, len(t))), "band", [90, 700]) * (0.6 + 0.3 * np.sin(2 * np.pi * 0.7 * t)) * 0.4
    for q in r.uniform(0, d - 0.05, int(d * 13)): i = int(q * SR); m = min(700, len(t) - i); y[int(r.integers(0, 2)), i:i + m] += filtro(r.standard_normal(m), "high", 1300) * np.exp(-np.arange(m) / r.uniform(25, 130)) * r.uniform(0.1, 0.55)
    return np.tanh(y * 2.2) / 2.2
def papel(d=0.4, tira=False): t = tt(d); x = filtro(r.standard_normal(len(t)), "band", [1300, 8500]); g = np.abs(filtro(r.standard_normal(len(t)), "low", 38 if not tira else 90)); return x * g / g.max() * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.5
def zumbido(d, a, b): t = tt(d); return filtro(ru(d), "band", [a, b])[: len(t)] * np.sin(np.pi * t / d) ** 2
def cencerro(): t = tt(1.4); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in [(612, 1, 0.35), (1530, 0.6, 0.2), (2410, 0.35, 0.12)])
def cascabel(): t = tt(0.22); return sum(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / 0.05) for f in (5200, 6350, 7400, 8900))
def vaca(): t = tt(1.1); f = np.interp(t, [0, 0.25, 0.8, 1.1], [120, 158, 150, 112]); fa = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(k * fa) / k for k in range(1, 22)); return sum(a * lfilter(*iirpeak(fc / (SR / 2), 3), s) for fc, a in [(330, 1), (720, 0.6), (1500, 0.16)]) * np.sin(np.pi * t / 1.1) ** 0.5
def gaviota(): y = []; [y.extend([(lambda t: np.tanh(sum(np.sin(k * 2 * np.pi * np.cumsum(np.interp(t / t[-1], [0, 0.25, 1], [900, 1480, 980])) / SR) / k for k in (1, 2, 3)) * 1.2) * np.sin(np.pi * t / t[-1]) ** 0.6)(tt(0.26)), np.zeros(int(0.07 * SR))]) for _ in range(3)]; return np.concatenate(y)

def trueno(d=3.2):
    t = tt(d); x = filtro(r.standard_normal((2, len(t))), "low", 320) * np.exp(-t / 0.9) * (1 + 0.8 * np.abs(filtro(r.standard_normal(len(t)), "low", 7)) * 30); c = filtro(r.standard_normal((2, len(t))), "band", [700, 5000]) * np.exp(-t / 0.09) * 0.7; return np.tanh((x + c) * 1.3) * np.clip(t / 0.01, 0, 1) * np.clip((d - t) / 0.4, 0, 1)
def puerta():
    t = tt(0.7); g = np.sin(2 * np.pi * np.cumsum(230 + 60 * np.sin(2 * np.pi * 3 * t)) / SR) * filtro(np.abs(r.standard_normal(len(t))), "low", 40) * (t < 0.42) * 0.3; b = np.where(t > 0.45, np.sin(2 * np.pi * 88 * (t - 0.45)) * np.exp(-(t - 0.45) / 0.06) + 0.5 * filtro(r.standard_normal(len(t)), "band", [200, 1800]) * np.exp(-np.clip(t - 0.45, 0, 9) / 0.03), 0); return g + b
def toque(n=3): y = np.zeros(int((0.2 * n + 0.2) * SR)); u = tt(0.16); k = np.sin(2 * np.pi * 190 * u) * np.exp(-u / 0.022) + 0.5 * filtro(r.standard_normal(len(u)), "band", [300, 2400]) * np.exp(-u / 0.012); [y.__setitem__(slice(int(i * 0.2 * SR), int(i * 0.2 * SR) + len(u)), y[int(i * 0.2 * SR):int(i * 0.2 * SR) + len(u)] + k) for i in range(n)]; return y
def brillo(): y = np.zeros((2, int(1.8 * SR))); [y.__setitem__((slice(None), slice(int(i * 0.055 * SR), int(i * 0.055 * SR) + c.shape[1])), y[:, int(i * 0.055 * SR):int(i * 0.055 * SR) + c.shape[1]] + c) for i, c in enumerate(campana(q, 0.4, 0.5) for q in ("A5", "D6", "F#6", "A6"))]; return y
def suspiro(d=0.75): t = tt(d); return filtro(ru(d), "band", [500, 3800])[: len(t)] * np.sin(np.pi * (t / d) ** 0.6) ** 1.5
def maullido(): t = tt(0.62); f = np.interp(t, [0, 0.12, 0.4, 0.62], [520, 760, 690, 430]); fa = 2 * np.pi * np.cumsum(f * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))) / SR; s = sum(np.sin(k * fa) / k for k in range(1, 12)); return sum(a * lfilter(*iirpeak(fc / (SR / 2), 3), s) for fc, a in [(900, 1), (1900, 0.7), (3100, 0.3)]) * np.sin(np.pi * np.clip(t / 0.62, 0, 1)) ** 0.6
