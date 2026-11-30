"""Rutas del repositorio, Chrome sin interfaz y un servidor estático temporal.

Todas las herramientas que abren la página o un lienzo en el navegador usan esto, así no dependen
de rutas fijas de una máquina concreta.
"""
import contextlib
import functools
import http.server
import os
import re
import threading
from pathlib import Path

HERRAMIENTAS = Path(__file__).resolve().parent.parent   # .../herramientas
RAIZ = HERRAMIENTAS.parent                               # carpeta de la página (index.html, slides.js…)
PRUEBAS = HERRAMIENTAS / 'pruebas'


def ruta_chrome():
    """Chrome con códecs propietarios (H.264 en WebCodecs). Si no hay, Playwright usa su Chromium."""
    for c in (os.environ.get('CHROME'), '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable',
              '/opt/google/chrome/chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'):
        if c and os.path.exists(c):
            return c
    return None


def lanzar(p, **kw):
    """p = sync_playwright() abierto. Devuelve el navegador."""
    ruta = ruta_chrome()
    return p.chromium.launch(executable_path=ruta, **kw) if ruta else p.chromium.launch(**kw)


@contextlib.contextmanager
def servidor(raiz=RAIZ):
    """Sirve `raiz` en 127.0.0.1 (puerto libre) mientras dura el bloque. Devuelve la URL base."""
    class Manejador(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Manejador, directory=str(raiz)))
    hilo = threading.Thread(target=srv.serve_forever, daemon=True)
    hilo.start()
    try:
        yield f'http://127.0.0.1:{srv.server_address[1]}'
    finally:
        srv.shutdown()


MOCKS = {'firebase-app.js': 'mock-app.js', 'firebase-auth.js': 'mock-auth.js', 'firebase-firestore.js': 'mock-firestore.js'}


def contexto_pagina(navegador, base, **kw):
    """Contexto de navegador para abrir la página SIN tocar Firebase de verdad: los módulos de Firebase
    se reemplazan por los simulados de herramientas/pruebas (guardan en memoria) y todo lo externo
    (fuentes de Google, etc.) se bloquea."""
    ctx = navegador.new_context(viewport={'width': 1400, 'height': 900}, accept_downloads=True, **kw)

    def ruta(r):
        u = r.request.url
        for nombre, mock in MOCKS.items():
            if u.endswith('/' + nombre):
                return r.fulfill(path=str(PRUEBAS / mock), content_type='text/javascript')
        return r.continue_() if u.startswith(base) else r.abort()

    ctx.route(re.compile('.*'), ruta)
    return ctx
