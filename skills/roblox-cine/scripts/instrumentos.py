"""Instrumentos hechos por código (sin muestras de nadie): piano de fieltro, cuerdas, chelo, pizzicato, campanitas, golpes y reverberación."""
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, iirpeak, lfilter
SR = 44100; R = np.random.default_rng(7)
def nota(n):
    b = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}[n[0]]; i = 1
    while n[i] in "#b": b += 1 if n[i] == "#" else -1; i += 1
    return 440 * 2 ** ((b + 12 * (int(n[i:]) + 1) - 69) / 12)
F = lambda n: nota(n) if isinstance(n, str) else n
def filtro(x, tipo, fc, o=2, ida=False):
    s = butter(o, np.array(fc) / (SR / 2), tipo, output="sos"); return (sosfiltfilt if ida else sosfilt)(s, x, axis=-1)
def reverb(seg=3.0, brillo=5200, pre=0.022, sem=3):
    r = np.random.default_rng(sem); n = int(seg * SR); t = np.arange(n) / SR; ir = []
    for _ in range(2):
        x = r.standard_normal(n); y = np.zeros(n)
        for lo, hi, k in [(90, 400, 0.85), (400, 1600, 1.0), (1600, brillo, 0.62)]: y += filtro(x, "band", [lo, hi]) * np.exp(-6.9 * t / (seg * k)) * (1 if lo < 1600 else 0.6)
        y *= np.clip(t / 0.012, 0, 1); ir.append(np.concatenate([np.zeros(int(pre * SR)), y]))
    ir = np.array(ir); return ir / np.sqrt((ir ** 2).sum(1, keepdims=True))
def convolucion(x, ir): return np.array([fftconvolve(x[i], ir[i])[: x.shape[1]] for i in (0, 1)])
def piano(f, dur, vel=0.6, cola=1.0):
    """fieltro: ataque blando, pocos agudos, tres cuerdas apenas desafinadas y el golpecito del martillo"""
    f = F(f); n = int((dur + 2.6 * cola) * SR); t = np.arange(n) / SR; y = np.zeros((2, n)); B = 0.00035 * (f / 261) ** 1.3; dec = 7.5 * (220 / f) ** 0.62
    for k in range(1, 15):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 7500: break
        a = np.exp(-(k - 1) * (0.78 - 0.34 * vel)) * (abs(np.sin(k * np.pi * 0.118)) + 0.12) / (1 + (fk / 2400) ** 2)
        T = dec / (1 + 0.28 * (k - 1)); env = 0.62 * np.exp(-6.9 * t / T) + 0.38 * np.exp(-6.9 * t / (T * 0.22))
        for c, (det, pan) in enumerate([(-0.55, 0.42), (0.0, 0.5), (0.6, 0.58)]):
            s = np.sin(2 * np.pi * fk * 2 ** (det / 1200) * t + R.uniform(0, 6.28)) * env * a / 3; y[0] += s * np.cos(pan * np.pi / 2); y[1] += s * np.sin(pan * np.pi / 2)
    at = 0.007 + 0.006 * (1 - vel); y *= 1 - np.exp(-t / at * 2.2); g = filtro(R.standard_normal(n), "band", [120, 900]) * np.exp(-t / 0.018) * 0.05 * vel; y += g
    s = np.clip((t - dur) / (0.55 * cola), 0, 1); y *= np.exp(-4.2 * s) * np.clip((n / SR - t) / 0.2, 0, 1); p = np.clip((np.log2(f / 261) * 0.10), -0.22, 0.22); y[0] *= 1 - p; y[1] *= 1 + p
    return y * vel ** 1.15
def _sierra(f, n, corte):
    """onda de sierra limitada en banda por suma de armónicos con fase continua (f es un arreglo)"""
    fase = 2 * np.pi * np.cumsum(f) / SR + R.uniform(0, 6.28); y = np.zeros(n); fm = f.mean()
    for k in range(1, max(2, int(min(corte * 2.4, 9000) / fm)) + 1): y += np.sin(k * fase) / k / (1 + (k * fm / corte) ** 2.2)
    return y
def cuerdas(f, dur, vel=0.5, at=0.5, rel=0.9, brillo=1700, voces=6, crece=0.0, tremolo=0):
    f = F(f); n = int((dur + rel) * SR); t = np.arange(n) / SR; y = np.zeros((2, n))
    for v in range(voces):
        d = R.uniform(-8, 8); vib = 5.0 + R.uniform(-0.5, 0.7); pr = 5.5 * np.clip((t - 0.25) / 0.8, 0, 1); fr = f * 2 ** ((d + pr * np.sin(2 * np.pi * vib * t + R.uniform(0, 6.28)) + 2.5 * np.sin(2 * np.pi * 0.31 * t + v)) / 1200)
        s = _sierra(fr, n, brillo * (0.8 + 0.4 * vel)); p = 0.12 + 0.76 * v / max(1, voces - 1); y[0] += s * np.cos(p * np.pi / 2); y[1] += s * np.sin(p * np.pi / 2)
    y += filtro(R.standard_normal((2, n)), "band", [900, 4200]) * 0.018; env = np.clip(t / at, 0, 1) ** 1.4 * np.where(t > dur, np.exp(-3.6 * (t - dur) / rel), 1) * np.clip((n / SR - t) / 0.08, 0, 1); env *= 1 + crece * np.clip(t / dur, 0, 1) ** 1.6
    if tremolo: env *= 0.62 + 0.38 * np.abs(np.sin(np.pi * tremolo * t + 0.4 * np.sin(3 * t)))
    y = filtro(y, "high", 110 if f > 180 else 45); return y * env * vel * 0.17
def chelo(f, dur, vel=0.6, desde=None):
    f = F(f); n = int((dur + 0.35) * SR); t = np.arange(n) / SR; g = np.ones(n) if desde is None else (F(desde) / f) ** (np.exp(-t / 0.05)); vib = 13 * np.clip((t - 0.22) / 0.5, 0, 1) * np.sin(2 * np.pi * (5.3 + 0.25 * np.sin(1.3 * t)) * t); s = _sierra(f * g * 2 ** (vib / 1200), n, 1500) + 0.035 * R.standard_normal(n)
    y = s * 0.35
    for fc, q, a in [(230, 3, 0.9), (420, 4, 0.8), (680, 5, 0.5), (1150, 5, 0.28), (2300, 4, 0.1)]: b, a2 = iirpeak(fc / (SR / 2), q); y += a * lfilter(b, a2, s)
    env = (1 - np.exp(-t / 0.075)) * (0.82 + 0.18 * np.sin(np.pi * np.clip(t / dur, 0, 1))) * np.where(t > dur, np.exp(-(t - dur) / 0.09), 1); y = filtro(y * env, "low", 4200); return np.array([y * 0.74, y * 0.66]) * vel * 0.2
def pizz(f, vel=0.5):
    f = F(f); n = int(1.1 * SR); P = int(SR / f); x = filtro(R.standard_normal(P), "low", 3200); buf = x / (np.abs(x).max() + 1e-9); y = np.empty(n); prev = 0.0
    b = np.concatenate([buf, np.zeros(n)]); r = 0.988 if f < 300 else 0.982
    for i in range(P, n + P, P): m = min(P, len(b) - i); q = b[i - P:i][:m]; b[i:i + m] = r * 0.5 * (q + np.concatenate([[b[i - P - 1] if i > P else 0], q[:-1]]))
    y = b[:n] * np.exp(-np.arange(n) / SR / 0.32); return np.array([y * 0.62, y * 0.78]) * vel * 0.42
def campana(f, vel=0.4, dec=1.7):
    f = F(f); n = int(dec * 1.6 * SR); t = np.arange(n) / SR; y = sum(a * np.sin(2 * np.pi * f * m * t + R.uniform(0, 6)) * np.exp(-t / (dec * d)) for m, a, d in [(1, 1, 0.42), (2.004, 0.22, 0.3), (2.76, 0.3, 0.17), (5.4, 0.12, 0.08)]) * (1 - np.exp(-t / 0.0012)); y *= np.clip((n / SR - t) / 0.1, 0, 1); return np.array([y * 0.8, y * 0.6]) * vel * 0.24
def golpe(vel=0.7, f0=78, f1=41, dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR; fr = f1 + (f0 - f1) * np.exp(-t / 0.055); y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.34) + filtro(R.standard_normal(n), "band", [60, 320]) * np.exp(-t / 0.07) * 0.6; y *= (1 - np.exp(-t / 0.003)) * np.clip((dur - t) / 0.1, 0, 1); return np.array([y, y]) * vel * 0.62
def subida(dur, vel=0.4, lo=500, hi=6500):
    n = int(dur * SR); t = np.arange(n) / SR; x = R.standard_normal((2, n)); y = filtro(x, "band", [lo, hi]) * (t / dur) ** 3.2; return y * vel * 0.16
class Pista:
    def __init__(s, seg): s.n = int(seg * SR); s.x = np.zeros((2, s.n))
    def pon(s, t, y, g=1.0):
        i = int(round(t * SR)); y = np.atleast_2d(y); y = np.vstack([y, y]) if y.shape[0] == 1 else y
        if i < 0: y = y[:, -i:]; i = 0
        m = min(y.shape[1], s.n - i)
        if m > 0: s.x[:, i:i + m] += y[:, :m] * g
        return s
