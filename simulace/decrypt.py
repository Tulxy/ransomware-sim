from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'testovaci_data'
KEY = ROOT / 'simulace' / 'Key.key'
if not KEY.is_file():
    raise SystemExit('Klíč nenalezen. Nejdříve spusťte šifrování v tomto kontejneru.')
cipher = Fernet(KEY.read_bytes())
files = sorted(p for p in DATA.iterdir() if p.is_file() and not p.is_symlink())
try:
    restored = [(path, cipher.decrypt(path.read_bytes())) for path in files]
except InvalidToken:
    raise SystemExit('Obnova selhala: chybný klíč nebo poškozený či nezašifrovaný soubor. Žádné soubory nebyly přepsány.')
for path, contents in restored:
    path.write_bytes(contents)
    print(f'{path.name}: obnoveno {len(contents)} B')
print('Obnova dokončena. Pro další pokus spusťte nový kontejner.')
