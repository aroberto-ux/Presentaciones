# PLANTILLA · video por golpes (beats) anclados a la voz, con piezas del collage.
# Cópiala junto a tu proyecto, cambia los tiempos y las piezas, y córrela:
#   python3 guion_golpes.py              → salida/Mi_video_Parte{n}de{N}.json
# Los tiempos (segundos) salen de transcribir.py: cada golpe empieza cuando arranca su frase.
import sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
HERR = AQUI.parent if (AQUI.parent / 'comun').exists() else Path('RUTA/A/herramientas')   # ← ajusta si la mueves
sys.path[:0] = [str(HERR), str(HERR / 'motores' / 'collage')]
from collage import *                                     # piezas (recorte, tira, sello, figura, auto…)
from comun import golpes as GOLPES
from comun import pagina as PAG
from comun.golpes import I, Escena, desplazar

TITULO = 'Mi video'
AUDIO_FIN = 15.0          # duración del audio en segundos
FPS = 12
GOLPES.configurar(fps=FPS, exp_mov=2, capa_final=lambda escena: [luz(escena.noche)])

# ── Escena 1: título ──
A = Escena('Intro', mesa_kraft() + escenario(seed=3) + calle(560, seed=5))
A.golpe(0.3, 'Hola, hoy hablamos de movilidad.',                                    # notas: lo que dice la voz
        titulo=I(letras_recortadas(640 - ancho_letras('MOVILIDAD', 72) / 2, 120, 'MOVILIDAD', 72, seed=1), 'cae', 0, 6))
A.golpe(3.2, 'Cada día más autos en la calle.',
        autos=I(lambda p: [x for i in range(max(1, round(4 * p))) for x in desplazar(auto(0, 0, ['#cf3a3f', '#1f4e79', '#e9a23b', '#2e8b57'][i], s=0.8, seed=10 + i), 150 + i * 260, 585)],
                'crece', 0, 8))                                                     # 'crece': p va de 0 a 1
# ── Escena 2: un dato ──
B = Escena('Dato', mesa_kraft())
B.golpe(7.0, 'El cuarenta y cinco por ciento usa transporte público.',
        dato=I(tarjeta_dato(420, 180, 440, '45 %', 'usa transporte público', P['verde2'], rot=-2, seed=21), 'sube', 0, 5),
        sello=I([sello(820, 470, '¡DATO!', 36, rot=-8)], 'sello', 6))
B.golpe(11.5, 'Gracias.', quitar=('dato', 'sello'),
        gracias=I(tira(470, 300, 'gracias', 56, P['papel'], rot=-2, seed=30), 'cae', 0, 5))

if __name__ == '__main__':
    for golpe, falta in GOLPES.sincronizar(AUDIO_FIN):
        print(f'⚠ no cabe «{golpe}»: faltan {falta:.2f} s (adelanta el golpe o acorta su entrada)')
    partes = PAG.partes_por_escena(GOLPES.FR)
    k = [0]
    for i, frs in enumerate(partes, 1):
        diaps = [PAG.diapositiva(f['els'], f['exp'], (f'Parte {i} · fotograma {j + 1}. ' + (f['esc'] + ' — ' + f['notas'] if f['notas'] else '')).strip(),
                                 P['kraft'], k) for j, f in enumerate(frs)]
        obj = PAG.presentacion(f'{TITULO} · Parte {i} de {len(partes)}', diaps, PAG.anim(fps=FPS, exp=2, bucle=False, vib=2))
        ruta = AQUI / 'salida' / f'Mi_video_Parte{i}de{len(partes)}.json'
        print(f'{ruta.name}: {len(diaps)} fotogramas · {PAG.duracion(diaps, FPS):.1f} s · {PAG.guardar(obj, ruta) / 1e6:.2f} MB')
