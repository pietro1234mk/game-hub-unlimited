import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_NAME = "Cheat Universa Mod"
CHEAT_CATEGORIES = [
    ("God Mode", "Invincibilità: richiede un pacchetto specifico per il gioco."),
    ("Noclip / Attraversa muri", "Movimento senza collisioni: supporto da verificare."),
    ("Vita infinita", "HP al massimo: supporto da verificare."),
    ("One-Shot Kill", "Danno elevato: supporto da verificare."),
    ("Soldi infiniti", "Valuta di gioco: supporto da verificare."),
    ("Gemme infinite", "Valuta premium: supporto da verificare."),
    ("Tempo infinito", "Timer: supporto da verificare."),
    ("Risorse illimitate", "Munizioni, mana o stamina: supporto da verificare."),
    ("Auto-Detect Valuta", "Non disponibile senza un'integrazione specifica; nessuna scansione memoria."),
    ("Sblocca Armi", "Richiede un pacchetto compatibile."),
    ("Sblocca Tutto", "Richiede un pacchetto compatibile."),
]

class Manager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME + " 1.0.0")
        self.geometry("900x680")
        self.minsize(760, 560)
        self.mod_dir = tk.StringVar()
        self.cheat_dir = tk.StringVar()
        self.status = tk.StringVar(value="Seleziona le cartelle del mod loader per iniziare.")
        self._build()
        self.refresh()

    def _build(self):
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text=APP_NAME, font=("Segoe UI", 22, "bold")).pack(anchor="w")
        ttk.Label(root, text="Gestore esterno di mod e pacchetti cheat compatibili", foreground="#666").pack(anchor="w", pady=(0, 12))

        paths = ttk.LabelFrame(root, text="Cartelle di destinazione", padding=10)
        paths.pack(fill="x", pady=5)
        self._path_row(paths, "Cartella mod", self.mod_dir, self.pick_mod)
        self._path_row(paths, "Cartella pacchetti cheat", self.cheat_dir, self.pick_cheats)

        panes = ttk.Panedwindow(root, orient="horizontal")
        panes.pack(fill="both", expand=True, pady=10)
        mods = ttk.LabelFrame(panes, text="MOD — ON / OFF", padding=10)
        cheats = ttk.LabelFrame(panes, text="CHEAT — ON / OFF", padding=10)
        panes.add(mods, weight=1)
        panes.add(cheats, weight=1)
        self.mod_list = self._list_area(mods)
        self.cheat_list = self._list_area(cheats)

        actions = ttk.Frame(root)
        actions.pack(fill="x")
        ttk.Button(actions, text="Importa cartella mod…", command=lambda: self.import_folder("mod")).pack(side="left", padx=(0, 6))
        ttk.Button(actions, text="Importa pacchetto cheat…", command=lambda: self.import_folder("cheat")).pack(side="left", padx=6)
        ttk.Button(actions, text="Attiva / Disattiva selezionato", command=self.toggle_selected).pack(side="left", padx=6)
        ttk.Button(actions, text="Aggiorna", command=self.refresh).pack(side="right")
        ttk.Label(root, textvariable=self.status, wraplength=850).pack(anchor="w", pady=(10, 0))

        cat = ttk.LabelFrame(root, text="Catalogo categorie cheat (richiedono un pacchetto compatibile)", padding=8)
        cat.pack(fill="x", pady=(10, 0))
        self.cat_text = tk.Text(cat, height=5, wrap="word", state="disabled", font=("Segoe UI", 9))
        self.cat_text.pack(fill="x")
        self.cat_text.configure(state="normal")
        for name, desc in CHEAT_CATEGORIES:
            self.cat_text.insert("end", f"• {name}: {desc}\n")
        self.cat_text.configure(state="disabled")

    def _path_row(self, parent, label, variable, command):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=3)
        ttk.Label(row, text=label, width=25).pack(side="left")
        ttk.Entry(row, textvariable=variable).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(row, text="Scegli…", command=command).pack(side="left")

    def _list_area(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        lb = tk.Listbox(frame, height=12, exportselection=False)
        sb = ttk.Scrollbar(frame, orient="vertical", command=lb.yview)
        lb.configure(yscrollcommand=sb.set)
        lb.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return lb

    def pick_mod(self):
        p = filedialog.askdirectory(title="Scegli la cartella mod del gioco")
        if p:
            self.mod_dir.set(p)
            self.refresh()

    def pick_cheats(self):
        p = filedialog.askdirectory(title="Scegli la cartella dei pacchetti cheat")
        if p:
            self.cheat_dir.set(p)
            self.refresh()

    def _valid_dir(self, value):
        return bool(value and os.path.isdir(value))

    def import_folder(self, kind):
        target = self.mod_dir.get() if kind == "mod" else self.cheat_dir.get()
        if not self._valid_dir(target):
            messagebox.showwarning(APP_NAME, "Seleziona prima una cartella di destinazione esistente.")
            return
        source = filedialog.askdirectory(title="Seleziona la cartella del pacchetto")
        if not source:
            return
        source = os.path.abspath(source)
        target = os.path.abspath(target)
        if source == target or os.path.commonpath([source, target]) == source:
            messagebox.showerror(APP_NAME, "Non puoi importare una cartella dentro se stessa.")
            return
        name = os.path.basename(source.rstrip(os.sep))
        dest = os.path.join(target, name)
        if os.path.exists(dest) or os.path.exists(dest + ".disabled"):
            messagebox.showerror(APP_NAME, "Esiste già un pacchetto con questo nome. Rinominalo o rimuovi quello esistente.")
            return
        try:
            shutil.copytree(source, dest, symlinks=False)
            self.status.set(f"Importato: {name}. Verifica che il pacchetto sia compatibile con gioco e mod loader.")
            self.refresh()
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Importazione non riuscita: {exc}")

    def _items(self, folder):
        if not self._valid_dir(folder):
            return []
        rows = []
        try:
            for name in sorted(os.listdir(folder), key=str.lower):
                full = os.path.join(folder, name)
                if os.path.isdir(full) and not name.startswith("."):
                    disabled = name.endswith(".disabled")
                    display = name[:-9] if disabled else name
                    rows.append((display, disabled, full))
        except OSError:
            pass
        return rows

    def refresh(self):
        self.mod_list.delete(0, "end")
        self.cheat_list.delete(0, "end")
        self.mod_rows = self._items(self.mod_dir.get())
        self.cheat_rows = self._items(self.cheat_dir.get())
        for name, disabled, _ in self.mod_rows:
            self.mod_list.insert("end", f"[{'OFF' if disabled else 'ON'}] {name}")
        for name, disabled, _ in self.cheat_rows:
            self.cheat_list.insert("end", f"[{'OFF' if disabled else 'ON'}] {name}")

    def toggle_selected(self):
        selection = self.mod_list.curselection()
        rows = self.mod_rows
        folder = self.mod_dir.get()
        if not selection:
            selection = self.cheat_list.curselection()
            rows = self.cheat_rows
            folder = self.cheat_dir.get()
        if not selection:
            messagebox.showinfo(APP_NAME, "Seleziona prima un pacchetto nella lista mod o cheat.")
            return
        _, disabled, path = rows[selection[0]]
        new_path = path[:-9] if disabled else path + ".disabled"
        if os.path.exists(new_path):
            messagebox.showerror(APP_NAME, "Impossibile cambiare stato: esiste già la cartella di destinazione.")
            return
        try:
            os.rename(path, new_path)
            self.status.set(("Attivato" if disabled else "Disattivato") + ": " + os.path.basename(new_path))
            self.refresh()
        except OSError as exc:
            messagebox.showerror(APP_NAME, f"Modifica stato non riuscita: {exc}")

if __name__ == "__main__":
    Manager().mainloop()
