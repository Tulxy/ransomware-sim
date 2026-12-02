#!/bin/bash
set -u
cd "$(dirname "$0")" || exit 1

if ! docker info >/dev/null 2>&1; then
  echo 'Docker neběží. Spusť Docker Desktop a počkej, až bude připravený.'
  exit 1
fi
if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
  echo 'Python 3 nemá dostupný Tkinter.'
  exit 1
fi
if ! docker image inspect ransomware-sim >/dev/null 2>&1; then
  echo 'Image ransomware-sim zatím neexistuje. Sestavuji ji…'
  docker build -t ransomware-sim . || exit 1
fi
container_name="ransomware-sim-demo-$$"
echo 'Spouštím testovací kontejner…'
if ! container_id=$(docker run -d --rm --name "$container_name" -p 127.0.0.1:8080:8000 --cap-drop ALL --security-opt no-new-privileges ransomware-sim); then
  echo 'Kontejner se nepodařilo spustit. Pokud je obsazený port 8080, zkontroluj docker ps a zastav předchozí kontejner simulace.'
  exit 1
fi
cleanup() {
  trap - EXIT INT TERM
  echo 'Ukončuji testovací kontejner…'
  docker stop "$container_id" >/dev/null 2>&1 || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo 'Otevři http://localhost:8080 a klikni na stažení.'
echo 'Pro ukončení celé ukázky stiskni Ctrl+C v tomto terminálu.'
python3 simulace/ransom_okno.py
