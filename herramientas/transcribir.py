#!/usr/bin/env python3
"""Transcribe una narración con tiempos: el punto de partida para sincronizar una animación.

    python3 herramientas/transcribir.py voz.mp3                 # modelo small (mejor), español
    python3 herramientas/transcribir.py voz.mp3 --modelo base   # más rápido
    → voz.transcripcion.json  {"dur": s, "segs": [{"ini", "fin", "txt"}], "sil": [[ini, fin], …]}
    → voz.transcripcion.txt   una línea por frase: «  7.35-  8.98 Eliminar el caos vehicular.»

Cómo funciona: ffmpeg detecta los silencios (-38 dB, ≥ 0,12 s), cada tramo de voz entre silencios se
reconoce por separado con Whisper (sherpa-onnx, sin GPU). Así cada frase trae su segundo de inicio, que
es justo lo que se usa como ANCLA de un golpe (ver comun/golpes.py).

El modelo se descarga solo la primera vez desde las versiones de sherpa-onnx en GitHub
(Hugging Face puede estar bloqueado en algunos entornos) a herramientas/.modelos/.
Requisitos: pip install sherpa-onnx numpy ; ffmpeg.
"""
import argparse
import json
import os
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun.audio import leer_mono, silencios, a_wav16  # noqa: E402

MODELOS = Path(__file__).resolve().parent / '.modelos'
URL = 'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-{m}.tar.bz2'
MAX_TRAMO = 25.0      # Whisper ve 30 s como máximo: tramos más largos se parten


def modelo(nombre):
    carpeta = MODELOS / f'sherpa-onnx-whisper-{nombre}'
    if not (carpeta / f'{nombre}-tokens.txt').exists():
        MODELOS.mkdir(parents=True, exist_ok=True)
        tar = MODELOS / f'whisper-{nombre}.tar.bz2'
        print(f'Descargando el modelo Whisper «{nombre}»…', file=sys.stderr)
        urllib.request.urlretrieve(URL.format(m=nombre), tar)
        with tarfile.open(tar) as t:
            try:
                t.extractall(MODELOS, filter='data')
            except TypeError:   # Python < 3.11.4
                t.extractall(MODELOS)
        tar.unlink()
    return carpeta


def reconocedor(nombre, idioma, hilos=4):
    import sherpa_onnx
    m = modelo(nombre)
    enc = m / f'{nombre}-encoder.int8.onnx'
    dec = m / f'{nombre}-decoder.int8.onnx'
    return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=str(enc), decoder=str(dec), tokens=str(m / f'{nombre}-tokens.txt'),
                                                      language=idioma, task='transcribe', num_threads=hilos)


def tramos_de_voz(sil, dur):
    segs, t = [], 0.0
    for a, b in sil:
        if a - t > 0.05:
            segs.append([t, a])
        t = b
    if dur - t > 0.05:
        segs.append([t, dur])
    out = []
    for a, b in segs:            # partir los tramos que Whisper no alcanza a ver completos
        k = max(1, int((b - a) // MAX_TRAMO) + (1 if (b - a) % MAX_TRAMO else 0))
        paso = (b - a) / k
        out += [[a + i * paso, a + (i + 1) * paso] for i in range(k)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio')
    ap.add_argument('--modelo', default='small', choices=['tiny', 'base', 'small', 'medium'])
    ap.add_argument('--idioma', default='es')
    ap.add_argument('--ruido', type=float, default=-38, help='umbral de silencio en dB (sube a -32 si hay ruido de fondo)')
    ap.add_argument('--salida', help='ruta del .json (por defecto, junto al audio)')
    a = ap.parse_args()
    x, sr = leer_mono(a.audio)
    dur = len(x) / sr
    with tempfile.TemporaryDirectory() as tmp:
        wav = a_wav16(a.audio, os.path.join(tmp, 'v.wav'))
        sil = silencios(wav, a.ruido)
    rec = reconocedor(a.modelo, a.idioma)
    res = []
    for ini, fin in tramos_de_voz(sil, dur):
        s = rec.create_stream()
        try:   # versiones nuevas cortan el texto a 6 tokens/s si no se sube este tope
            s.set_option('max_tokens_per_second', '30')
        except Exception:
            pass
        s.accept_waveform(sr, x[int(ini * sr):int(fin * sr)].astype('float32'))
        rec.decode_stream(s)
        txt = s.result.text.strip()
        res.append({'ini': round(ini, 3), 'fin': round(fin, 3), 'txt': txt})
        print(f'{ini:7.2f}-{fin:7.2f} {txt}')
    salida = Path(a.salida) if a.salida else Path(a.audio).with_suffix('.transcripcion.json')
    salida.write_text(json.dumps({'dur': dur, 'segs': res, 'sil': sil}, ensure_ascii=False, indent=1))
    salida.with_suffix('.txt').write_text(''.join(f'{r["ini"]:7.2f}-{r["fin"]:7.2f} {r["txt"]}\n' for r in res))
    print(f'\n{len(res)} frases · {dur:.2f} s → {salida}', file=sys.stderr)


if __name__ == '__main__':
    main()
