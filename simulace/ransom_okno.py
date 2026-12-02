"""Lokální výukové okno: sleduje stav simulace v Dockeru."""
import json
import threading
import tkinter as tk
from tkinter import messagebox
from urllib.error import URLError
from urllib.request import Request, urlopen

BASE = 'http://127.0.0.1:8080'
root = tk.Tk()
root.withdraw()
root.title('Výuková simulace — soubory zašifrovány')
root.geometry('540x410')
root.resizable(False, False)
root.configure(bg='#161c2b')
visible = False
busy = False

frame = tk.Frame(root, bg='#161c2b', padx=32, pady=24)
frame.pack(fill='both', expand=True)
tk.Label(frame, text='🔒', font=('Helvetica', 30), bg='#161c2b', fg='white').pack(anchor='w')
tk.Label(frame, text='VÝUKOVÁ SIMULACE', font=('Helvetica', 11, 'bold'), bg='#161c2b', fg='#f87171').pack(anchor='w', pady=(8, 2))
tk.Label(frame, text='Vaše testovací soubory byly\nzašifrovány', font=('Helvetica', 21, 'bold'), justify='left', bg='#161c2b', fg='white').pack(anchor='w')
tk.Label(frame, text='Pro obnovení souborů požadujeme 5 000 Kč.', font=('Helvetica', 13), bg='#161c2b', fg='#e2e8f0').pack(anchor='w', pady=(16, 6))
tk.Label(frame, text='Fiktivní výkupné: žádná platba neproběhne.\nTlačítko obnoví pouze testovací data v kontejneru.', justify='left', font=('Helvetica', 11), bg='#161c2b', fg='#a8b4c7').pack(anchor='w')
status = tk.StringVar(value='')

def restore():
    global busy
    if busy:
        return
    busy = True
    button.config(state='disabled')
    status.set('Obnovuji soubory…')
    def work():
        try:
            request = Request(BASE + '/restore', method='POST', headers={'X-Demo-Request': '1'})
            with urlopen(request, timeout=20) as response:
                result = json.load(response)
            root.after(0, lambda: finish_restore(None, result.get('log', '')))
        except (URLError, OSError, ValueError) as exc:
            error = str(exc)
            root.after(0, lambda: finish_restore(error, ''))
    threading.Thread(target=work, daemon=True).start()

def finish_restore(error, log):
    global busy, visible
    busy = False
    button.config(state='normal')
    if error:
        status.set('Obnova se nezdařila. Zkontrolujte kontejner.')
        messagebox.showerror('Chyba obnovy', error, parent=root)
        return
    print(log, flush=True)
    status.set('')
    visible = False
    root.withdraw()
    print('Soubory byly obnoveny. Simulaci můžete znovu spustit na stránce.', flush=True)

button = tk.Button(frame, text='Zaplatit a obnovit soubory', command=restore, font=('Helvetica', 13, 'bold'), padx=12, pady=9)
button.pack(fill='x', pady=(18, 2))
tk.Label(frame, textvariable=status, font=('Helvetica', 10), bg='#161c2b', fg='#fca5a5').pack(anchor='w')

def check():
    def work():
        try:
            with urlopen(BASE + '/status', timeout=3) as response:
                encrypted = json.load(response)['encrypted']
            root.after(0, lambda: show_if_needed(encrypted))
        except (URLError, OSError, ValueError, KeyError):
            pass
    threading.Thread(target=work, daemon=True).start()
    root.after(2000, check)

def show_if_needed(encrypted):
    global visible
    if encrypted and not visible:
        visible = True
        root.deiconify()
        root.lift()
        root.attributes('-topmost', True)
        root.after(500, lambda: root.attributes('-topmost', False))
    elif not encrypted and visible and not busy:
        visible = False
        root.withdraw()

def hide_window():
    global visible
    visible = False
    root.withdraw()

root.protocol('WM_DELETE_WINDOW', hide_window)
print('Čekám na zašifrování testovacích dat. Ukončení: Ctrl+C v tomto terminálu.', flush=True)
check()
root.mainloop()
