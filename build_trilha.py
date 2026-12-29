#!/usr/bin/env python3
"""Trilha própria (sem licença de terceiros) para o Reels Lila Pitanga.

Sintetiza um leito suave em Fá maior: pad quente, arpejo tipo kalimba,
baixo discreto e um shaker bem leve. 100 BPM, 27,5 s, casando com o vídeo.

Saída: audio/trilha-lila-pitanga.wav (44,1 kHz, estéreo)
"""
from pathlib import Path

import numpy as np
from scipy.io import wavfile

SR = 44100
DUR = 27.5
BPM = 100.0
BEAT = 60.0 / BPM

BASE = Path(__file__).parent
OUT = BASE / "audio" / "trilha-lila-pitanga.wav"
OUT.parent.mkdir(exist_ok=True)

N = int(SR * DUR)
mix = np.zeros((N, 2), dtype=np.float64)

# ---------------------------------------------------------------- utilidades
def nota(nome):
    """MIDI -> Hz (ex.: 'F3' = 53)."""
    nomes = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5,
             'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10,
             'Bb': 10, 'B': 11}
    oitava = int(nome[-1])
    return 440.0 * 2 ** ((nomes[nome[:-1]] + 12 * (oitava + 1) - 69) / 12)


def env_ad(n, ataque, decai, total):
    """Envelope ataque/decai exponencial."""
    t = np.arange(n) / SR
    a = np.clip(t / max(ataque, 1e-4), 0, 1)
    d = np.exp(-np.maximum(t - ataque, 0) / decai)
    tail = np.clip((total - t) / 0.05, 0, 1)
    return a * d * tail


def add(esq_dir, sinal, t0, ganho=1.0):
    i0 = int(t0 * SR)
    if i0 >= N:
        return
    n = min(len(sinal), N - i0)
    seg = sinal[:n] * ganho
    pain = np.ones(n) * esq_dir      # -1 = esquerda, +1 = direita
    mix[i0:i0 + n, 0] += seg * (1 - 0.22 * (pain + 1) / 2)
    mix[i0:i0 + n, 1] += seg * (1 - 0.22 * (1 - pain) / 2)


def pluck(freq, dur=0.9, brilho=1.0):
    """Kalimba: seno + parciais, ataque curto, decaimento rápido."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t)
         + 0.34 * brilho * np.sin(2 * np.pi * freq * 2.01 * t) * np.exp(-t / 0.12)
         + 0.14 * brilho * np.sin(2 * np.pi * freq * 3.02 * t) * np.exp(-t / 0.07))
    return s * env_ad(n, 0.004, 0.28, dur)


def pad(freqs, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        s += np.sin(2 * np.pi * f * t)
        s += 0.5 * np.sin(2 * np.pi * f * 1.003 * t)      # leve desafinação
        s += 0.22 * np.sin(2 * np.pi * f * 2 * t)
    ataque = np.clip(t / 0.45, 0, 1) ** 1.5
    saida = np.clip((dur - t) / 0.5, 0, 1) ** 1.2
    return (s / len(freqs)) * ataque * saida


def baixo(freq, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(2 * np.pi * freq * 2 * t)
    return s * env_ad(n, 0.02, 0.55, dur)


# ---------------------------------------------------------------- harmonia
# Fá maior: F - Am - Bb - C   (2,4 s cada = 1 compasso em 100 BPM)
acordes = [
    (['F3', 'A3', 'C4', 'E4'], 'F2', ['F4', 'A4', 'C5', 'E5']),
    (['A3', 'C4', 'E4', 'G4'], 'A2', ['A4', 'C5', 'E5', 'G5']),
    (['Bb3', 'D4', 'F4', 'A4'], 'Bb2', ['Bb4', 'D5', 'F5', 'A5']),
    (['C4', 'E4', 'G4', 'Bb4'], 'C2', ['C5', 'E5', 'G5', 'Bb5']),
]
compasso = 4 * BEAT           # 2,4 s

passo = 0
t = 0.0
while t < DUR - 1.2:
    pad_notas, raiz, arp = acordes[passo % len(acordes)]

    # pad quente ao fundo
    add(0.0, pad([nota(n) for n in pad_notas], compasso + 0.4), t, ganho=0.085)

    # baixo: fundamento no 1º e 3º tempo
    add(-0.1, baixo(nota(raiz), BEAT * 1.8), t, ganho=0.16)
    add(-0.1, baixo(nota(raiz), BEAT * 1.2), t + 2 * BEAT, ganho=0.11)

    # arpejo de kalimba em colcheias, com padrão que respira
    padrao = [0, 2, 1, 3, 2, 0, 3, 1]
    for i, idx in enumerate(padrao):
        ti = t + i * BEAT / 2
        if ti >= DUR - 0.6:
            break
        if i in (0, 3, 5, 6) or passo > 6:
            add((-0.35 if i % 2 else 0.35),
                pluck(nota(arp[idx]), 0.9, brilho=1.0),
                ti, ganho=0.17 if i in (0, 4) else 0.11)

    # shaker leve nos contratempos
    for i in range(4):
        sh = int(SR * 0.05)
        ruido = np.random.default_rng(passo * 10 + i).normal(0, 1, sh)
        ruido = np.convolve(ruido, np.ones(6) / 6, mode="same")
        ruido *= np.linspace(1, 0, sh) ** 2.2
        add(0.5, ruido, t + i * BEAT + BEAT / 2, ganho=0.045)

    t += compasso
    passo += 1

# ------------------------- nivelar o leito musical ANTES de somar os efeitos
mix *= 0.20 / max(np.sqrt(np.mean(mix ** 2)), 1e-9)

# ---------------------------------------------------------------- efeitos
# Tempos vindos da montagem do vídeo (build_video_anim.py):
XFADE = 0.5
DURS = [2.0, 6.0, 6.0, 6.0, 6.0, 4.0]
PRICE_FRAC = 0.464          # fração da cena em que o preço entra

inicios = [0.0]
t_acc = 0.0
for _d in DURS[:-1]:
    t_acc += _d - XFADE
    inicios.append(t_acc)

cortes = inicios[1:]                                  # onde as cenas se cruzam
precos = [inicios[i] + PRICE_FRAC * DURS[i] for i in (1, 2, 3, 4)]


def whoosh(dur=0.55):
    """Varredura de ruído (passa-baixa subindo) para a troca de cena."""
    n = int(SR * dur)
    rng = np.random.default_rng(11)
    ruido = rng.normal(0, 1, n)
    y = np.zeros(n)
    z = 0.0
    for i in range(n):
        u = i / (n - 1)
        corte = 0.02 + 0.93 * np.exp(-((u - 0.55) ** 2) / 0.055)
        z += np.clip(corte, 0.004, 0.95) * (ruido[i] - z)
        y[i] = z
    u = np.arange(n) / n
    env = np.clip(u / 0.42, 0, 1) ** 2 * np.clip((1 - u) / 0.5, 0, 1) ** 1.6
    y *= env
    return y / (np.abs(y).max() + 1e-9)


def sino(freq, dur=0.75, decai=0.16):
    """Sino curto tipo kalimba, para o acento do preço."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t)
         + 0.45 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t / 0.09)
         + 0.20 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t / 0.05))
    return s * np.exp(-t / decai) * np.clip(t / 0.003, 0, 1)


def tum(dur=0.22):
    """Batidinha grave bem discreta, junto do acento."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 82 * np.exp(-t / 0.06) + 52
    fase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(fase) * np.exp(-t / 0.055) * np.clip(t / 0.004, 0, 1)


# whoosh em cada corte de cena (pico do efeito cai no instante do corte)
for tc in cortes:
    add(-0.15, whoosh(0.55), tc - 0.26, ganho=0.52)

# acento quando o selo de preço entra: sino + grave
for tp in precos:
    add(0.30, sino(nota('C6'), 0.8, 0.15), tp, ganho=0.33)
    add(0.30, sino(nota('G6'), 0.7, 0.12), tp + 0.075, ganho=0.22)
    add(0.0, tum(), tp - 0.01, ganho=0.26)

print('cortes:', [round(c, 2) for c in cortes])
print('acentos de preço:', [round(p, 2) for p in precos])

# ---------------------------------------------------------------- acabamento
# fade in / fade out
fi, fo = int(SR * 0.5), int(SR * 2.0)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]

# limitador macio (tanh): preserva o leito e só arredonda os picos dos efeitos
k = 0.92
mix = k * np.tanh(mix / k)

wavfile.write(OUT, SR, (mix * 32767).astype(np.int16))
print("trilha:", OUT, f"{OUT.stat().st_size / 1024 / 1024:.2f} MB", "duração", DUR, "s")
