"""Školní ukázka: požádá místní Docker kontejner o práci s testovacími daty."""
import json
import sys
import urllib.error
import urllib.request
import webbrowser

URL = 'http://127.0.0.1:8080'
request = urllib.request.Request(URL + '/encrypt', method='POST', headers={'X-Demo-Request': '1'})
try:
    with urllib.request.urlopen(request, timeout=15) as response:
        result = json.load(response)
except (urllib.error.URLError, TimeoutError, OSError) as exc:
    print('Simulaci nelze spustit. Ověřte, že běží připravený Docker kontejner na portu 8080.')
    print(f'Podrobnosti: {exc}')
    sys.exit(1)
print(result.get('log', ''))
print('Testovací data v kontejneru jsou zašifrována. Otevírám stránku ukázky.')
if not webbrowser.open(URL + '/?ransom=1'):
    print('Otevřete v prohlížeči:', URL)
