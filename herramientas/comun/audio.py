"""Leer audio de cualquier formato (mp3, wav, m4a…) como muestras mono, usando ffmpeg."""
import json
import shutil
import subprocess

import numpy as np


def leer_mono(ruta, sr=16000):
    """Devuelve (muestras float64 en [-1, 1], sr). Convierte con ffmpeg (debe estar instalado)."""
    if not shutil.which('ffmpeg'):
        raise SystemExit('Falta ffmpeg (apt install ffmpeg).')
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ruta), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32).astype(np.float64), sr


def duracion(ruta):
    """Segundos del archivo (ffprobe)."""
    s = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', str(ruta)],
                       capture_output=True, text=True, check=True).stdout
    return float(json.loads(s)['format']['duration'])


def a_wav16(ruta, destino):
    """Copia mono 16 kHz en WAV (lo que pide el reconocedor de voz)."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ruta), '-ac', '1', '-ar', '16000', str(destino)], check=True)
    return destino


def silencios(ruta, ruido_db=-38, minimo=0.12):
    """[(inicio, fin)] de los silencios (ffmpeg silencedetect)."""
    import re
    err = subprocess.run(['ffmpeg', '-i', str(ruta), '-af', f'silencedetect=noise={ruido_db}dB:d={minimo}', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    ini = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', err)]
    fin = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', err)]
    return list(zip(ini, fin))
