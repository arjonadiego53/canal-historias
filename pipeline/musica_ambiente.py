"""Genera música de fondo propia (sin derechos de terceros) para assets/music/.

Uso:
    python -m pipeline.musica_ambiente            # crea 3 pistas de 150 s
Son ambientes oscuros de suspenso: pad en tonalidad menor, bajo, pulso lento y campanas sueltas.
Puedes agregar a assets/music/ cualquier .mp3 libre de derechos (YouTube Audio Library, Pixabay Music);
el pipeline elige uno al azar en cada video.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

from .config import ROOT

SR = 44100
NOTAS = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(nota: str, octava: int) -> float:
    return 440.0 * 2 ** ((NOTAS[nota] + 12 * (octava + 1) - 69) / 12)


def pad(freqs, dur, rng):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for f in freqs:
        for det in (-0.004, 0.0, 0.0045):  # tres voces desafinadas = coro cálido
            ph = rng.uniform(0, 2 * np.pi)
            for k, a in ((1, 1.0), (2, 0.35), (3, 0.18), (4, 0.08)):
                out += a * np.sin(2 * np.pi * f * (1 + det) * k * t + ph * k)
    env = np.minimum(1, t / 2.5) * np.minimum(1, (dur - t) / 2.5)  # entra y sale suave
    return out * env * (0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * t))


def golpe(f0, dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 1.5 * np.exp(-t * 18))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)


def campana(f, dur=4.0):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 2)) * np.exp(-t * 1.1)


def pista(nombre, raiz, acordes, seg_acorde, bpm_pulso, semilla, dur=150):
    rng = np.random.default_rng(semilla)
    n = int(dur * SR)
    izq, der = np.zeros(n), np.zeros(n)
    escala = [0, 2, 3, 5, 7, 8, 10]  # menor natural
    base = NOTAS[raiz]
    t0, i = 0.0, 0
    while t0 < dur:
        grados = acordes[i % len(acordes)]
        fr = [hz(list(NOTAS)[(base + escala[g % 7]) % 12], 3 + g // 7) for g in grados]
        p = pad(fr, seg_acorde + 2.5, rng) * 0.05
        a, b = int(t0 * SR), min(n, int(t0 * SR) + len(p))
        izq[a:b] += p[: b - a]
        der[a:b] += np.roll(p, 300)[: b - a]
        bajo = pad([fr[0] / 2], seg_acorde + 2.5, rng) * 0.07
        izq[a:b] += bajo[: b - a]
        der[a:b] += bajo[: b - a]
        t0 += seg_acorde
        i += 1
    paso = 60 / bpm_pulso
    for k, tp in enumerate(np.arange(4, dur - 2, paso)):  # pulso de tensión
        g = golpe(hz(raiz, 1)) * (0.30 if k % 2 == 0 else 0.18)
        a = int(tp * SR)
        b = min(n, a + len(g))
        izq[a:b] += g[: b - a]
        der[a:b] += g[: b - a]
    for tp in np.arange(6, dur - 6, 1.0):  # campanas sueltas, al azar
        if rng.random() < 0.13:
            c = campana(hz(list(NOTAS)[(base + escala[rng.integers(0, 7)]) % 12], 5)) * 0.05
            a = int(tp * SR)
            b = min(n, a + len(c))
            pan = rng.uniform(0.2, 0.8)
            izq[a:b] += c[: b - a] * (1 - pan)
            der[a:b] += c[: b - a] * pan
    ruido = np.convolve(rng.standard_normal(n), np.ones(60) / 60, mode="same") * 0.006  # aire
    izq += ruido
    der += np.roll(ruido, 1000)
    est = np.stack([izq, der], axis=1)
    est /= np.abs(est).max() * 1.1
    tmp = ROOT / "assets" / "music" / f"{nombre}.wav"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((est * 32767).astype(np.int16).tobytes())
    mp3 = tmp.with_suffix(".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af",
                    "aecho=0.8:0.7:120|260:0.25|0.15,afade=t=in:d=2,loudnorm=I=-16:TP=-1.5",
                    "-b:a", "128k", str(mp3)], check=True)
    tmp.unlink()
    print("✓", mp3.relative_to(ROOT))


def main():
    pista("abismo-tension", "A", [(0, 2, 4), (5, 7, 9), (3, 5, 7), (4, 6, 8)], 8, 60, 7)
    pista("abismo-misterio", "D", [(0, 2, 4), (3, 5, 7), (5, 7, 9), (6, 8, 10)], 10, 50, 21)
    pista("abismo-oscuro", "E", [(0, 2, 4), (1, 3, 5), (0, 2, 4), (5, 7, 9)], 9, 72, 42)


if __name__ == "__main__":
    main()
