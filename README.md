# Simulace ransomwaru s oknem Tkinter

Výuková simulace ukazuje fiktivní stránku ke stažení. Kliknutí stáhne neškodný textový soubor a zároveň požádá server v Dockeru o zašifrování testovacích dat v kontejneru. Místní program po zjištění stavu zobrazí samostatné okno Tkinter s fiktivním výkupným. Tlačítko v okně spustí obnovu; žádná platba ani skutečná infekce neprobíhá.

## Požadavky

Docker Desktop, Python 3 s knihovnou Tkinter na Macu a terminál. Ověření Tkinteru:

```sh
python3 -c 'import tkinter; print("Tkinter je dostupný")'
```

K simulaci nepřipojujte hostitelské složky. Před sestavením image se ujistěte, že `testovaci_data` obsahuje pouze postradatelné testovací soubory.

## Spuštění

1. Spusťte Docker Desktop. V prvním terminálu:

   ```sh
   cd ~/ransomware-sim
   docker build -t ransomware-sim .
   docker run --rm -p 127.0.0.1:8080:8000 --cap-drop ALL --security-opt no-new-privileges ransomware-sim
   ```

   Terminál nechte otevřený. Obsahuje výpisy šifrování a obnovy. Pro síťovou komunikaci s prohlížečem a místním oknem nepoužívejte `--network none`; port zveřejněte pouze na `127.0.0.1`.

2. Ve druhém terminálu spusťte program, který čeká na signál z kontejneru:

   ```sh
   cd ~/ransomware-sim
   python3 simulace/ransom_okno.py
   ```

   Terminál ponechte otevřený. Okno se objeví až po zašifrování.

3. Otevřete http://localhost:8080 a klikněte na **Stáhnout soubor**. Prohlížeč zahájí stahování neškodného textového souboru a zároveň požádá server o šifrování. Stahování může prohlížeč podle svého nastavení potvrdit nebo zablokovat; nemá vliv na šifrování. Po dokončení se během několika sekund zobrazí okno Tkinter.
4. V okně klikněte na **Zaplatit a obnovit soubory**. Žádná platba neprobíhá. Server spustí dešifrování a po úspěchu se okno skryje.
5. Pro opakování znovu klikněte na stažení. Pro úplně čistý začátek ukončete kontejner stiskem Ctrl+C v prvním terminálu a znovu jej spusťte příkazem `docker run` výše. Program v druhém terminálu nechte běžet.

## Co se děje na pozadí

Server vytvoří symetrický klíč Fernet a zašifruje kopie souborů v `/lab/testovaci_data`. Při obnově se data dešifrují stejným klíčem a ověří se jejich integrita; po úspěchu se klíč odstraní. Stažený soubor nic nespouští: o šifrování žádá stránka. Místní Tkinter program jen sleduje stav a při kliknutí požádá kontejner o obnovu. Jde o zjednodušený výukový model.

## Potíže

- `Cannot connect to the Docker daemon`: spusťte Docker Desktop a vyčkejte.
- Chybí-li `tkinter`, použijte Python s podporou Tkinteru. Program nelze nahradit spuštěním uvnitř běžného kontejneru bez dalšího nastavení grafického prostředí.
- Je-li port 8080 obsazený, uvolněte ho; místní program používá právě tento port.
- Pokud se šifrování či obnova nezdaří, zkontrolujte výpis prvního terminálu. Nový kontejner poskytne čisté kopie dat z image.
- Po změnách kódu či dat znovu proveďte `docker build`. Před předvedením ověřte celý postup na školním počítači.
