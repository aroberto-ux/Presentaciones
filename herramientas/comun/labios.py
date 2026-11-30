"""Pista de labios por sílabas: un dígito por cuadro (0 boca cerrada, 1 entreabierta, 2 abierta).

Es la MISMA lógica que `labiosDesdeAudio` de stopmotion-nucleo.js (el botón 👄 de la página); si cambias
una, cambia la otra. Se guarda en `anim.labios` del JSON y la página muestra en cada cuadro la boca
`data-boca="0|1|2"` que corresponda en los personajes que hablan.

Algoritmo: envolvente en dB cada 10 ms → picos de sílaba (máximo local que sobresale ≥ 2,5 dB del valle
vecino) → boca abierta en los picos y cerrada en los valles; una boca no queda abierta más de 2 cuadros
seguidos ni repite la misma forma abierta (así «aletea» como al hablar y no se queda abierta).

    python3 herramientas/labios.py voz.mp3 --fps 12 --desde 0 --segundos 90
"""
import math

import numpy as np

PASO = 0.01   # envolvente cada 10 ms


def envolvente(x, sr):
    """dB cada 10 ms (ventana de 20 ms), suavizada con media de 3."""
    hop = int(round(sr * PASO))
    n = len(x) // hop
    e = np.empty(n)
    for k in range(n):
        seg = x[k * hop:k * hop + 2 * hop]
        e[k] = 10 * math.log10(float(np.mean(seg * seg)) + 1e-12) if len(seg) else -120.0
    es = e.copy()
    for k in range(1, n - 1):
        es[k] = (e[k - 1] + e[k] + e[k + 1]) / 3
    return es


def labios(x, sr, fps, desde, cuadros, t0=0):
    es = envolvente(x, sr)
    n = len(es)
    voz = sorted(v for v in es if v > -60)
    if not voz:
        return '0' * cuadros
    ref = voz[int(len(voz) * 0.95)]
    piso = max(ref - 30, -50)
    rango = max(1.0, ref - piso)
    norm = (es - piso) / rango
    sonora = norm > 0.2
    # picos de sílaba: máximo local en ±50 ms que sobresale ≥ 2,5 dB del valle más cercano (±80 ms)
    pico = np.zeros(n, bool)
    valle = np.zeros(n, bool)
    for k in range(n):
        if not sonora[k]:
            continue
        a, b = max(0, k - 5), min(n, k + 6)
        if es[k] >= es[a:b].max() and es[k] - es[max(0, k - 8):min(n, k + 9)].min() >= 2.5:
            pico[k] = True
    # valles entre sílabas: mínimo local en ±40 ms que queda ≥ 3 dB bajo el pico vecino (±100 ms)
    for k in range(n):
        a, b = max(0, k - 4), min(n, k + 5)
        if es[k] <= es[a:b].min() and es[max(0, k - 10):min(n, k + 11)].max() - es[k] >= 3:
            valle[k] = True
    niv = []
    for t in range(cuadros):
        ka = int(math.floor((desde + (t0 + t) / fps) / PASO))
        kb = max(ka + 1, int(math.floor((desde + (t0 + t + 1) / fps) / PASO)))
        ka, kb = min(ka, n), min(kb, n)
        if kb <= ka or sonora[ka:kb].mean() < 0.4:
            niv.append(0)
            continue
        ps = [k for k in range(ka, kb) if pico[k]]
        if ps:
            niv.append(2 if max(norm[k] for k in ps) >= 0.6 else 1)
        elif valle[ka:kb].any():
            niv.append(0)
        else:
            niv.append(1)
    # una boca no se queda abierta más de dos cuadros seguidos: al tercero se cierra (aleteo de habla)
    corrida = 0
    for t in range(cuadros):
        if niv[t]:
            corrida += 1
            if corrida == 3:
                niv[t] = 0
                corrida = 0
        else:
            corrida = 0
    # no repetir la misma boca abierta dos cuadros seguidos: la segunda pasa a la otra forma
    for t in range(1, cuadros):
        if niv[t] and niv[t] == niv[t - 1]:
            niv[t] = 1 if niv[t] == 2 else 2
    # ruido suelto en el silencio
    for t in range(1, cuadros - 1):
        if niv[t] and not niv[t - 1] and not niv[t + 1] and not sonora[min(n - 1, int((desde + (t0 + t + 0.5) / fps) / PASO))]:
            niv[t] = 0
    return ''.join(map(str, niv))
