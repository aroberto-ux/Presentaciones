#!/usr/bin/env python3
"""Guion para generar la voz en ElevenLabs (u otra voz sintética) a partir de una animación ya hecha.

Flujo «animación primero»: cada fotograma donde empieza una frase lleva en sus notas
«… — NARRACIÓN: texto que se dice». Esta herramienta mide en qué segundo cae cada frase y escribe un
guion con pausas <break time="x.xs" /> para que la voz caiga sola en su escena.

    python3 herramientas/guion_voz.py "salida/Mi_video_Parte*de4.json" --titulo "Mi video" > guion_voz.txt

El flujo recomendado es el inverso (voz primero → transcribir.py → anclar los golpes); este sirve
cuando la persona quiere el guion de la voz antes de grabarla. Escribe las cifras en palabras en el
texto de NARRACIÓN («cuarenta y cinco coma tres») para que la voz no las lea mal.
"""
import argparse
import glob
import json


def mmss(s):
    return f'{int(s // 60)}:{s % 60:04.1f}'


def pausa(seg):
    """<break> de ElevenLabs (máx. 3 s por etiqueta)."""
    out = []
    while seg > 0.25:
        b = min(3.0, seg)
        out.append(f'<break time="{b:.1f}s" />')
        seg -= b
    return ' '.join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('partes', help='patrón de los JSON de las partes, en orden')
    ap.add_argument('--titulo', default='Animación')
    ap.add_argument('--velocidad', type=float, default=1.1, help='Speed de ElevenLabs (1.0 ≈ 15 caracteres/s)')
    a = ap.parse_args()
    cps = 15.0 * a.velocidad
    rutas = sorted(glob.glob(a.partes))
    lineas, partes, glob_t = [], [], 0.0
    for p, ruta in enumerate(rutas, 1):
        obj = json.load(open(ruta))
        fps = obj['anim']['fps']
        t = 0
        for s in obj['diapositivas']:
            if 'NARRACIÓN:' in s['notas']:
                cab, txt = s['notas'].split('NARRACIÓN:', 1)
                esc = cab.split(' — ')[0].split('. ', 1)[-1].strip()
                lineas.append({'parte': p, 'loc': t / fps, 'glob': glob_t + t / fps, 'esc': esc, 'txt': txt.strip()})
            t += s.get('exp', obj['anim'].get('exp', 2))
        partes.append((p, glob_t, t / fps))
        glob_t += t / fps
    for j, l in enumerate(lineas):
        l['dur'] = len(l['txt']) / cps
        l['ventana'] = (lineas[j + 1]['glob'] if j + 1 < len(lineas) else glob_t) - l['glob']
    R = ['GUION DE NARRACIÓN PARA ELEVENLABS', f'{a.titulo} · {len(rutas)} partes · duración total {mmss(glob_t)}', '',
         'CONFIGURACIÓN RECOMENDADA',
         '- Modelo: Eleven Multilingual v2 (lee bien el español y respeta las etiquetas <break>).',
         f'- Velocidad (Speed): {a.velocidad}. Los tiempos están calculados para esa velocidad.',
         '- Estabilidad 50 % · Similitud 75 % · Estilo 0–15 % · Speaker boost activado.', '',
         'CÓMO USARLO',
         '1. Genera un audio por cada bloque «PARA PEGAR EN ELEVENLABS», tal cual, con las etiquetas <break>.',
         '2. Pon cada audio en el minuto que indica su bloque (tiempo del video completo).',
         '3. Si una frase se corre, muévela al tiempo de la tabla. Luego, para afinar, transcribe el audio final',
         '   (transcribir.py) y vuelve a anclar la animación a los tiempos reales.', '']
    for p, ini, dur in partes:
        L = [l for l in lineas if l['parte'] == p and l['txt']]
        R += ['=' * 78, f'PARTE {p}  ·  {mmss(dur)}  ·  del {mmss(ini)} al {mmss(ini + dur)} del video completo', '=' * 78, '', 'TABLA DE TIEMPOS']
        for l in L:
            holgura = l['ventana'] - l['dur']
            R.append(f'  [{mmss(l["glob"])}] (parte {p}: {mmss(l["loc"])}) ~{l["dur"]:.1f} s{"  ⚠ NO CABE" if holgura < 0 else ""} · {l["esc"]}')
            R.append(f'      {l["txt"]}')
        R.append('')
        bloques, act = [], []
        for l in L:
            act.append(l)
            if l['ventana'] - l['dur'] > 3.0 and l is not L[-1]:
                bloques.append(act)
                act = []
        if act:
            bloques.append(act)
        for nb, bl in enumerate(bloques):
            R.append(f'PARA PEGAR EN ELEVENLABS · audio {p}{"abcdefghij"[nb]} → en {mmss(bl[0]["glob"])} del video completo ↓')
            R.append('')
            R.append('\n'.join(l['txt'] + ('' if l is bl[-1] else ' ' + pausa(l['ventana'] - l['dur'])) for l in bl))
            R.append('')
    print('\n'.join(R))


if __name__ == '__main__':
    main()
