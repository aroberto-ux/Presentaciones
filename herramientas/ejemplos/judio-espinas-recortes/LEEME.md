# Ejemplo: «El músico de las espinas» (recortes planos, 7:37)

Cuento de los hermanos Grimm («El judío en las espinas») animado al estilo recortes de papel (South Park /
`eod-unal-recortes`): personajes originales de cartulina con luz y sombra, fondos de paisaje, violín mágico que
obliga a bailar, juicio y desenlace. 12 fps, dos partes, bocas listas para sincronizar con la voz.

> **Nota sobre el original.** El cuento de Grimm es abiertamente antisemita: el villano es «el judío». Para esta
> animación el personaje se reescribió como un **usurero avaro** sin ningún rasgo étnico ni religioso. La trama
> (el criado mal pagado, el violín que hace bailar, la bolsa de oro, el juicio y el castigo del avaro) se conserva
> íntegra; solo se quitó la marca antisemita. Si se prefiere otra solución, se cambia en `piezas_cuento.py`
> (el personaje `usurero`) y en los textos de `guion.py`.

```bash
# genera las dos partes (flujo «animación primero», sin audio todavía)
python3 herramientas/ejemplos/judio-espinas-recortes/guion.py

# revisa las partes sin navegador (geometría + saneamiento del HTML embebido)
python3 herramientas/ejemplos/judio-espinas-recortes/revisar_local.py \
        herramientas/ejemplos/judio-espinas-recortes/salida/*.json

# escribe el guion de voz para ElevenLabs a partir de las notas « — NARRACIÓN:» de cada frase
python3 herramientas/guion_voz.py \
        "herramientas/ejemplos/judio-espinas-recortes/salida/El_musico_de_las_espinas_Parte*de2.json" \
        --titulo "El músico de las espinas" > guion_elevenlabs.txt
```

| Parte | Empieza en el video | Dura | Escenas |
|---|---|---|---|
| 1 | 0:00.0 | 3:46.5 | 1 · Portada → 9 · El disparo |
| 2 | 3:46.5 | 3:50.5 | 10 · ¡A bailar! → 17 · Colorín colorado |

Total: **485 fotogramas · 7:37.0 · 12 fps**. La diapositiva más pesada son 62 KB (muy por debajo del límite de 950 KB).

## Archivos

- `guion.py` — todo el video. 17 escenas con el motor de golpes (`comun/golpes.py`): cada `golpe(t, '— NARRACIÓN: …', …)`
  fija en qué segundo entra una frase y qué hace cada personaje; el motor interpola el movimiento entre golpes.
- `piezas_cuento.py` — personajes y utilería originales de este cuento: `mozo`, `amo`, `enano`, `usurero`, `juez`
  (envueltos sobre `recortes.pj()` para añadir capucha, gorro, birrete y barriga), más violín, arco, cerbatana, dardo,
  bolsa de oro, pájaro, matorral de espinas, horca y escalera.
- `revisar_local.py` — validador sin navegador: comprueba posición, atributos SVG demasiado largos, `id`/`url(#)`,
  etiquetas prohibidas, fuentes, salidas de cuadro en pausas, saltos de px/frame y desborde de texto estimado. Con el
  subcomando `svg` exporta una hoja de contactos HTML (`hojas/`) con el HTML real dentro de `<foreignObject>` para
  abrir en el navegador.
- `preview_chrome.py` — captura PNGs de instantes concretos usando el Chrome del entorno por CDP (solo para revisar;
  no toca el JSON). Uso: `python3 preview_chrome.py salida/<parte>.json --t <segundos> --prefijo p1`.
- `guion_elevenlabs.txt` — guion de narración con pausas `<break>` listo para pegar en ElevenLabs (lo genera
  `herramientas/guion_voz.py`; Multilingual v2, velocidad 1.1).
- `salida/` — las dos partes JSON que se importan en la página.
- `hojas/` — hojas de contactos HTML de fotogramas clave.

## Cómo importarlo en la página

1. Abre la página de Presentaciones.
2. Importa `salida/El_musico_de_las_espinas_Parte1de2.json` y `…Parte2de2.json`.
3. La parte 1 arranca en 0:00.0 y la parte 2 en 3:46.5 del video completo.

## Flujo de voz (opcional)

El video está hecho con el flujo **«animación primero»**: las notas de cada frase llevan el texto hablado
(`— NARRACIÓN: …`) pero todavía no hay audio, así que las bocas usan el patrón genérico. Para ponerle voz:

1. Genera los audios con `guion_elevenlabs.txt` (un bloque por cada «PARA PEGAR EN ELEVENLABS»).
2. Colócalos en el minuto que indica cada bloque.
3. Para afinar la sincronía de labios, transcribe el audio final (`herramientas/transcribir.py`) y vuelve a anclar
   los golpes a los tiempos reales.
