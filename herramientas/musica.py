#!/usr/bin/env python3
# Música de fondo ORIGINAL (sintetizada aquí mismo, sin derechos de terceros): ukelele tipo Karplus-Strong,
# bajo y percusión suave a 104 BPM, alegre y discreta para no tapar la voz.
#   python3 herramientas/musica.py 300 [salida.wav]     → 300 s de música (+1 s de cola)
# Para mezclarla bajo una narración: ffmpeg -i voz.mp3 -i musica.wav -filter_complex
#   "[1]volume=0.18[m];[0][m]amix=inputs=2:duration=first" mezcla.m4a
import numpy as np, wave, sys
if '-h' in sys.argv or '--help' in sys.argv:
    print('uso: python3 herramientas/musica.py SEGUNDOS [salida.wav]  — música original de fondo (ukelele, bajo, percusión)')
    sys.exit(0)
SR = 44100
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 312.0
SALIDA = sys.argv[2] if len(sys.argv) > 2 else 'musica-original.wav'
BPM = 104
beat = 60 / BPM
rng = np.random.default_rng(7)
N = int(SR * (DUR + 1))
L = np.zeros(N); R = np.zeros(N)

def nota_hz(m): return 440 * 2 ** ((m - 69) / 12)

def pluck(f, dur, brillo=0.5):
    n = int(SR * dur); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.994 + 0.005 * brillo)
    return out * np.exp(-np.linspace(0, 3.5, n))

cache = {}
def pl(m, dur, brillo=0.5):
    k = (m, round(dur, 3), brillo)
    if k not in cache: cache[k] = pluck(nota_hz(m), dur, brillo)
    return cache[k]

def mezclar(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i] * g
    L[i:i + len(s)] += s * (1 - pan) / 2 * 2 ** 0.5 / 1.0 * 0.7
    R[i:i + len(s)] += s * (1 + pan) / 2 * 2 ** 0.5 / 1.0 * 0.7

# progresión I–V–vi–IV en Do, y una parte B (IV–I–V–vi) para variar
ACORDES = {'C': [60, 64, 67, 72], 'G': [59, 62, 67, 71], 'Am': [57, 60, 64, 69], 'F': [57, 60, 65, 69], 'Dm': [57, 62, 65, 69], 'Em': [59, 64, 67, 71]}
BAJO = {'C': 36, 'G': 43, 'Am': 45, 'F': 41, 'Dm': 38, 'Em': 40}
A = ['C', 'G', 'Am', 'F']; B_ = ['F', 'C', 'G', 'Am']; C_ = ['Dm', 'G', 'Em', 'Am']
ESCALA = [60, 62, 64, 67, 69, 72, 74, 76]
patron = [1, 0, 1, 1, 0, 1, 1, 0]          # rasgueo en corcheas: abajo-arriba
compas = 4 * beat
t = 0.0; c = 0
while t < DUR:
    seccion = (c // 8) % 4
    prog = A if seccion in (0, 2) else (B_ if seccion == 1 else C_)
    ac = prog[c % 4]
    # ukelele rasgueado
    for k, on in enumerate(patron):
        if not on: continue
        tt = t + k * beat / 2
        for j, m in enumerate(ACORDES[ac] if k % 2 == 0 else ACORDES[ac][::-1]):
            mezclar(pl(m, 0.9, 0.6), tt + j * 0.012, 0.16 if k % 2 == 0 else 0.11, -0.25)
    # bajo
    for k, off in enumerate((0, 2, 2.5)):
        f = nota_hz(BAJO[ac] + (7 if k == 2 else 0))
        n = int(SR * beat * 0.9); tt = np.arange(n) / SR
        sig = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 3.2)
        mezclar(sig, t + off * beat, 0.32, 0.1)
    # percusión: bombo suave y shaker
    for k in range(4):
        n = int(SR * 0.18); tt = np.arange(n) / SR
        if k in (0, 2):
            kick = np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 18)
            mezclar(kick, t + k * beat, 0.45)
        for h in (0, 0.5):
            m = int(SR * 0.06)
            sh = rng.normal(0, 1, m) * np.exp(-np.linspace(0, 6, m))
            sh = np.diff(sh, prepend=0)
            mezclar(sh, t + (k + h) * beat, 0.05 if h else 0.03, 0.35)
    # melodía (secciones 1 y 3), pentatónica, determinista
    if seccion in (1, 3):
        for k in range(8):
            if rng.random() < 0.62:
                m = ESCALA[int(rng.integers(0, len(ESCALA)))] + 12
                mezclar(pl(m, 0.6, 0.9), t + k * beat / 2, 0.13, 0.3)
    t += compas; c += 1

# fundido de entrada/salida y normalización suave
mx = np.zeros(N); fade = int(SR * 2.5)
env = np.ones(N); env[:int(SR * 0.5)] = np.linspace(0, 1, int(SR * 0.5))
fin = int(DUR * SR); env[fin - fade:fin] = np.linspace(1, 0, fade); env[fin:] = 0
L *= env; R *= env
pico = max(np.abs(L).max(), np.abs(R).max())
L = L / pico * 0.72; R = R / pico * 0.72     # deja margen para la narración
datos = (np.stack([L, R], 1)[:fin] * 32767).astype(np.int16)
with wave.open(SALIDA, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(datos.tobytes())
print('ok', datos.shape[0] / SR, 's')
