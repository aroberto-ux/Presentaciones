#!/usr/bin/env python3
"""Renderiza fotogramas a PNG con el Chrome headless del sandbox (vía CDP crudo, sin dependencias).
Pensado para correr en UN solo proceso (el sandbox borra /tmp entre comandos): lanza Chrome, captura
todos los instantes pedidos de un JSON y guarda los PNG en preview/.

    python3 preview_chrome.py salida/Parte1.json --t 2,10,21 --prefijo p1
"""
import argparse, base64, hashlib, json, os, re, socket, struct, subprocess, sys, time, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))
HOST, PORT = '127.0.0.1', 9222
W, H = 1280, 720
CHROME = '/usr/local/bin/chrome'


def http(path, method='GET'):
    req = urllib.request.Request(f'http://{HOST}:{PORT}{path}', method=method)
    with urllib.request.urlopen(req, timeout=10) as r:
        txt = r.read().decode()
        return json.loads(txt) if txt.strip()[:1] in '{[' else txt


class WS:
    def __init__(self, url):
        path = url.split(f'{HOST}:{PORT}', 1)[1]
        self.s = socket.create_connection((HOST, PORT), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f'GET {path} HTTP/1.1\r\nHost: {HOST}:{PORT}\r\nUpgrade: websocket\r\n'
                        f'Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            buf += self.s.recv(4096)
        self._buf = buf.split(b'\r\n\r\n', 1)[1]
        self._id = 0

    def send(self, method, params=None):
        self._id += 1
        data = json.dumps({'id': self._id, 'method': method, 'params': params or {}}).encode()
        mask = os.urandom(4)
        n = len(data)
        hdr = bytearray([0x81])
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack('>H', n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack('>Q', n)
        hdr += mask
        self.s.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
        return self._id

    def _frame(self):
        def rd(n):
            while len(self._buf) < n:
                self._buf += self.s.recv(1 << 16)
            out, self._buf = self._buf[:n], self._buf[n:]
            return out
        rd(1); b1 = rd(1)[0]
        ln = b1 & 0x7f
        if ln == 126:
            ln = struct.unpack('>H', rd(2))[0]
        elif ln == 127:
            ln = struct.unpack('>Q', rd(8))[0]
        return rd(ln)

    def wait(self, want):
        while True:
            m = json.loads(self._frame())
            if m.get('id') == want:
                return m

    def close(self):
        self.s.close()


def svg_de(d, nivel, slide_css):
    els = sorted(d['el'].values() if isinstance(d['el'], dict) else d['el'], key=lambda e: e.get('z', 0))
    cuerpo = ''
    for e in els:
        h = e['h']
        mb = re.search(r'data-boca="(\d)"', h)
        if mb and mb.group(1) != str(nivel):
            continue
        cuerpo += h
    # XHTML (foreignObject) es estricto: autocerrar <br> y <img> solo para el PREVIEW (el JSON no se toca)
    cuerpo = re.sub(r'<br\s*>', '<br/>', cuerpo)
    cuerpo = re.sub(r'(<img\b[^>]*[^/])>', r'\1/>', cuerpo)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<foreignObject x="0" y="0" width="{W}" height="{H}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="position:relative;width:{W}px;height:{H}px;'
            f'background:{d.get("bg", "#fff")};overflow:hidden;'
            f"font-family:'Comic Sans MS','Comic Relief',sans-serif\">{cuerpo}</div>"
            f'</foreignObject></svg>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('archivo')
    ap.add_argument('--t', required=True)
    ap.add_argument('--prefijo', default='p')
    ap.add_argument('--salida', default=os.path.join(AQUI, 'preview'))
    a = ap.parse_args()
    obj = json.load(open(a.archivo))
    anim = obj.get('anim', {})
    fps, exp_def, lab = anim.get('fps', 12), anim.get('exp', 2), anim.get('labios', '')
    D = obj['diapositivas']
    inicio, c = [], 0
    for d in D:
        inicio.append(c)
        c += d.get('exp', exp_def)
    total = c
    slide_css = ''
    os.makedirs(a.salida, exist_ok=True)
    proc = subprocess.Popen(
        [CHROME, '--headless=old', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
         '--disable-crashpad', f'--remote-debugging-port={PORT}', '--user-data-dir=/tmp/cdp_prof',
         'about:blank'], env={**os.environ, 'HOME': '/tmp/cdp_home'},
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(20):
            try:
                http('/json/version'); break
            except Exception:
                time.sleep(1)
        try:
            tab = http('/json/new', method='PUT')
        except Exception:
            tab = [t for t in http('/json/list') if t.get('type') == 'page'][0]
        ws = WS(tab['webSocketDebuggerUrl'])
        ws.wait(ws.send('Page.enable'))
        ws.wait(ws.send('Emulation.setDeviceMetricsOverride',
                        {'width': W, 'height': H, 'deviceScaleFactor': 1, 'mobile': False}))
        hechos = []
        for t in [float(x) for x in a.t.split(',')]:
            q = int(t * fps)
            i = max((k for k, s in enumerate(inicio) if s <= q), default=0) if q < total else len(D) - 1
            nivel = lab[q] if q < len(lab) else '0'
            svg = svg_de(D[i], nivel, slide_css)
            url = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()
            ws.wait(ws.send('Page.navigate', {'url': url}))
            time.sleep(0.8)
            r = ws.wait(ws.send('Page.captureScreenshot', {'format': 'png',
                        'clip': {'x': 0, 'y': 0, 'width': W, 'height': H, 'scale': 1}}))
            data = r.get('result', {}).get('data')
            if not data:
                print('  sin data en t=', t); continue
            nombre = os.path.join(a.salida, f'{a.prefijo}_{t:06.1f}s_f{i + 1}.png')
            open(nombre, 'wb').write(base64.b64decode(data))
            hechos.append(nombre)
            print(f'  t={t:.1f}s f{i + 1} → {os.path.basename(nombre)}')
        ws.close()
    finally:
        proc.kill()
    print(f'{len(hechos)} PNG en {a.salida}')


if __name__ == '__main__':
    main()
