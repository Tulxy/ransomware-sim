from pathlib import Path
from cryptography.fernet import Fernet

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'testovaci_data'
KEY = ROOT / 'simulace' / 'Key.key'

if KEY.exists():
    raise SystemExit('Klíč již existuje. Obnovte soubory nebo spusťte nový kontejner.')
files = sorted(p for p in DATA.iterdir() if p.is_file() and not p.is_symlink())
key = Fernet.generate_key()
with KEY.open('xb') as output:
    output.write(key)
print(f'Vytvořen lokální symetrický klíč: {KEY}')
for path in files:
    original = path.read_bytes()
    encrypted = Fernet(key).encrypt(original)
    path.write_bytes(encrypted)
    print(f'{path.name}: {len(original)} B → {len(encrypted)} B (zašifrováno)')
print('Hotovo. Klíč zůstává v tomto testovacím prostředí; nic se neodesílá.')
