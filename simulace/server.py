import json
import os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from subprocess import run

ROOT = Path('/lab')
if os.environ.get('RANSOMWARE_DEMO_CONTAINER') != 'yes' or not Path('/.dockerenv').exists() or not (ROOT / '.demo-only').is_file():
    raise SystemExit('Tuto ukázku lze spustit pouze v připraveném Docker kontejneru.')

class Handler(BaseHTTPRequestHandler):
    def respond(self, data, kind='application/json; charset=utf-8', status=200):
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ('/', '/?ransom=1'):
            self.respond((ROOT / 'simulace' / 'demo.html').read_bytes(), 'text/html; charset=utf-8')
        elif self.path == '/spustit_ukazku.py':
            self.respond((ROOT / 'simulace' / 'spustit_ukazku.py').read_bytes(), 'text/x-python; charset=utf-8')
        elif self.path == '/status':
            self.respond(json.dumps({'encrypted': (ROOT / 'simulace' / 'Key.key').exists()}).encode())
        else:
            self.respond(b'Not found', 'text/plain', 404)

    def do_POST(self):
        # Formulář používá vlastní hlavičku: cizí stránka nemůže jednoduše
        # spustit simulaci odesláním běžného formuláře.
        if self.headers.get('X-Demo-Request') != '1' or self.path not in ('/encrypt', '/restore'):
            return self.respond(b'Forbidden', 'text/plain', 403)
        key = ROOT / 'simulace' / 'Key.key'
        if (self.path == '/encrypt') == key.exists():
            return self.respond(json.dumps({'error': 'Tento krok nyní není dostupný.'}).encode(), status=409)
        script = 'encrypt.py' if self.path == '/encrypt' else 'decrypt.py'
        result = run(['python', str(ROOT / 'simulace' / script)], capture_output=True, text=True, cwd=ROOT)
        if result.returncode:
            print(result.stderr, flush=True)
            return self.respond(json.dumps({'error': 'Operace selhala. Zkontrolujte výpis kontejneru.'}).encode(), status=500)
        if self.path == '/restore':
            key.unlink()
        print(result.stdout, flush=True)
        self.respond(json.dumps({'log': result.stdout}).encode())

print('Ukázka běží na portu 8000; zveřejněte jej pouze na 127.0.0.1.', flush=True)
HTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
