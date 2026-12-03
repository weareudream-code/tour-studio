#!/usr/bin/env python3
"""Tour Studio, local edition.  python3 studio/server.py  ->  http://localhost:8787
Houses live as plain JSON in db/ and uploads/results in media/, so Claude Code can read and write them directly:
  db/projects/<id>.json                 the house (address, stages, staging options, price, pitch...)
  db/projects/<id>/files/<fid>.json     an upload  {kind: photo|video|plan, asset: "<id>/<name>", name, size, type}
  db/projects/<id>/outputs/<oid>.json   a result   {stage, kind: image|video|compare|link, asset, before?, label, sub, order}
  media/<id>/<name>                     the actual files (served at /_blob/<id>/<name>)
The page refreshes every 2 seconds, so anything Claude writes shows up on its own."""
import json, os, re, secrets, mimetypes, sys, shutil
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB, MEDIA, STUDIO = os.path.join(ROOT, 'db'), os.path.join(ROOT, 'media'), os.path.join(ROOT, 'studio')
SEG = re.compile(r'^[A-Za-z0-9_\-.~:@+]{1,200}$')
def segs(path):
    p = [s for s in (path or '').split('/') if s]
    if not p or any(s in ('.', '..') or not SEG.match(s) for s in p): raise ValueError('bad path')
    return p
def doc_file(path):
    p = segs(path)
    if len(p) % 2: raise ValueError('a document path needs an even number of segments')
    return os.path.join(DB, *p) + '.json'
def col_dir(path):
    p = segs(path)
    if not len(p) % 2: raise ValueError('a collection path needs an odd number of segments')
    return os.path.join(DB, *p)
def merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and v.get('__delete__') is True: a.pop(k, None)
        elif isinstance(v, dict) and isinstance(a.get(k), dict): merge(a[k], v)
        else: a[k] = v
    return a
def read_json(f):
    with open(f, encoding='utf-8') as fh: return json.load(fh)
def write_json(f, data):
    os.makedirs(os.path.dirname(f), exist_ok=True); tmp = f + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh: json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, f)
def page():
    body = open(os.path.join(STUDIO, 'index.html'), encoding='utf-8').read()
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style>'
            '<script src="/shim.js"></script></head><body>' + body + '</body></html>').encode()

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body=b'', ctype='application/json'):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
    def body(self):
        n = int(self.headers.get('Content-Length') or 0); return self.rfile.read(n) if n else b''
    def route(self, method):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}; path = unquote(u.path)
        try:
            if method == 'GET' and path in ('/', '/index.html'): return self.send(200, page(), 'text/html; charset=utf-8')
            if method == 'GET' and path == '/shim.js': return self.send(200, open(os.path.join(STUDIO, 'shim.js'), 'rb').read(), 'text/javascript')
            if method == 'GET' and path.startswith('/_blob/'):
                f = os.path.join(MEDIA, *segs(path[7:]))
                if not os.path.isfile(f): return self.send(404, {'error': 'not found'})
                data = open(f, 'rb').read(); return self.send(200, data, mimetypes.guess_type(f)[0] or 'application/octet-stream')
            if path == '/api/col':
                d = col_dir(q['path'])
                if method == 'GET':
                    out = []
                    if os.path.isdir(d):
                        for n in sorted(os.listdir(d)):
                            if n.endswith('.json'):
                                try: out.append({'id': n[:-5], 'data': read_json(os.path.join(d, n))})
                                except Exception: pass
                    if q.get('order'):
                        k = q['order']; out.sort(key=lambda x: (x['data'].get(k) is None, str(x['data'].get(k, ''))), reverse=q.get('dir') == 'desc')
                    return self.send(200, out)
                if method == 'POST':
                    i = secrets.token_hex(6); write_json(os.path.join(d, i + '.json'), json.loads(self.body() or b'{}')); return self.send(200, {'id': i})
            if path == '/api/doc':
                f = doc_file(q['path'])
                if method == 'GET':
                    return self.send(200, {'exists': os.path.isfile(f), 'data': read_json(f) if os.path.isfile(f) else None})
                if method == 'PUT': write_json(f, json.loads(self.body() or b'{}')); return self.send(200, {'ok': True})
                if method == 'PATCH':
                    if not os.path.isfile(f): return self.send(400, {'code': 'invalid_argument', 'message': 'document does not exist'})
                    write_json(f, merge(read_json(f), json.loads(self.body() or b'{}'))); return self.send(200, {'ok': True})
                if method == 'DELETE':
                    if os.path.isfile(f): os.remove(f)
                    return self.send(200, {'ok': True})
            if path == '/api/upload':
                if method == 'POST':
                    pid = segs(q.get('pid') or 'misc')[0]
                    name = re.sub(r'[^A-Za-z0-9_.-]+', '-', q.get('name') or 'file').strip('-')[:120] or 'file'
                    base, ext = os.path.splitext(name); d = os.path.join(MEDIA, pid); os.makedirs(d, exist_ok=True)
                    final = name; n = 1
                    while os.path.exists(os.path.join(d, final)): n += 1; final = f'{base}-{n}{ext}'
                    data = self.body()
                    if len(data) > 500 * 1024 * 1024: return self.send(413, {'code': 'too_large', 'message': 'over 500 MB'})
                    open(os.path.join(d, final), 'wb').write(data)
                    i = f'{pid}/{final}'
                    return self.send(200, {'id': i, 'url': '/_blob/' + i, 'sizeBytes': len(data), 'contentType': self.headers.get('Content-Type') or mimetypes.guess_type(final)[0] or 'application/octet-stream'})
                if method == 'DELETE':
                    f = os.path.join(MEDIA, *segs(q['id']))
                    if os.path.isfile(f): os.remove(f); return self.send(200, {'deleted': True})
                    return self.send(200, {'deleted': False})
            return self.send(404, {'error': 'not found'})
        except (ValueError, KeyError) as e: return self.send(400, {'code': 'invalid_argument', 'message': str(e)})
        except Exception as e: return self.send(500, {'code': 'unavailable', 'message': str(e)})
    def do_GET(self): self.route('GET')
    def do_POST(self): self.route('POST')
    def do_PUT(self): self.route('PUT')
    def do_PATCH(self): self.route('PATCH')
    def do_DELETE(self): self.route('DELETE')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', sys.argv[1] if len(sys.argv) > 1 else 8787))
    os.makedirs(DB, exist_ok=True); os.makedirs(MEDIA, exist_ok=True)
    print(f'Tour Studio running at http://localhost:{port}  (Ctrl+C to stop)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
