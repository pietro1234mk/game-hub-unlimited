import json
import os
import re
import webbrowser
import urllib.parse
import shutil
import tempfile
import zipfile
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from datetime import datetime
from uuid import uuid4

APP_NAME = "Cheat Universa Mod"
APP_VERSION = "1.0.4"
DATA_DIR = Path.home() / ".cheat_universa_mod"
MANIFEST_DIR = DATA_DIR / "packages"
BACKUP_DIR = DATA_DIR / "backups"
DISABLED_DIR = DATA_DIR / "disabled"

CHEAT_CATALOG = [
    ("God Mode", "Invulnerabilità; richiede supporto specifico del gioco."),
    ("Noclip / Attraversa muri", "Attraversamento degli oggetti; richiede supporto specifico."),
    ("Vita infinita", "HP al massimo; richiede supporto specifico del gioco."),
    ("One-Shot Kill", "Un colpo elimina un nemico; richiede supporto specifico."),
    ("Soldi infiniti", "Modifica valuta comune; richiede supporto specifico."),
    ("Gemme infinite", "Modifica valuta premium; richiede supporto specifico."),
    ("Tempo infinito", "Pausa o modifica timer; richiede supporto specifico."),
    ("Risorse illimitate", "Munizioni, mana, energia o stamina; richiede supporto specifico."),
    ("Auto-Detect Valuta", "Riconoscimento della valuta solo tramite integrazioni documentate del gioco."),
    ("Sblocca armi", "Sblocco tramite mod consentita e compatibile."),
    ("Sblocca tutto", "Sblocco tramite mod consentita e compatibile."),
]
CHEAT_CATEGORIES = [item[0] for item in CHEAT_CATALOG]

def steam_game_folders():
    home = Path.home()
    steam_roots = [
        Path("C:/Program Files (x86)/Steam"), Path("C:/Program Files/Steam"),
        home / ".steam/steam", home / ".local/share/Steam",
        home / "Library/Application Support/Steam",
    ]
    common_dirs = set()
    for root in steam_roots:
        if not root.is_dir():
            continue
        common_dirs.add(root / "steamapps" / "common")
        vdf = root / "steamapps" / "libraryfolders.vdf"
        if vdf.is_file():
            try:
                content = vdf.read_text(encoding="utf-8", errors="ignore")
                for raw in re.findall(r'"path"\s+"([^"]+)"', content):
                    library = Path(raw.replace("\\", "/"))
                    common_dirs.add(library / "steamapps" / "common")
            except OSError:
                pass
    found = set()
    for folder in common_dirs:
        if folder.is_dir():
            try:
                found.update(p for p in folder.iterdir() if p.is_dir())
            except OSError:
                continue
    return sorted(found, key=lambda p: (p.name.lower(), str(p).lower()))

def safe_member_path(name):
    p = Path(name.replace("\\", "/"))
    return not p.is_absolute() and all(part not in ("..", "") for part in p.parts)

def extract_package(zip_path, destination):
    with zipfile.ZipFile(zip_path) as archive:
        files = []
        for info in archive.infolist():
            if info.is_dir():
                continue
            if not safe_member_path(info.filename):
                raise ValueError("Archivio non sicuro: contiene un percorso non valido.")
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise ValueError("Archivio non supportato: contiene collegamenti simbolici.")
            files.append(info)
        if not files:
            raise ValueError("Lo ZIP non contiene file installabili.")
        archive.extractall(destination, members=files)
    extracted = [Path(destination) / Path(i.filename.replace("\\", "/")) for i in files]
    # Riconosce la cartella contenitore tipica degli ZIP delle mod senza appiattire
    # la struttura interna (es. ModName/mods/file -> mods/file).
    relative = [p.relative_to(destination) for p in extracted]
    first_parts = {p.parts[0] for p in relative if len(p.parts) > 1}
    has_root_files = any(len(p.parts) == 1 for p in relative)
    if len(first_parts) == 1 and not has_root_files:
        wrapper = Path(destination) / next(iter(first_parts))
        if wrapper.is_dir():
            return wrapper
    return Path(destination)

class Manager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} {APP_VERSION}")
        self.geometry("1040x760")
        self.minsize(850, 620)
        self.mod_dir = tk.StringVar()
        self.cheat_dir = tk.StringVar()
        self.status = tk.StringVar(value="Scegli la cartella del gioco: puoi anche rilevare i giochi Steam.")
        self.package_rows = []
        self._configure_theme()
        self._build()
        self.refresh_packages()

    def _configure_theme(self):
        # Tema ttk uniforme per ridurre differenze visive tra Windows, macOS e Linux
        # e sostituire gli accenti rosa/di sistema con uno stile neutro.
        style = ttk.Style(self)
        try:
            if "clam" in style.theme_names():
                style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#f3f5f8")
        style.configure("TLabel", background="#f3f5f8", foreground="#202938")
        style.configure("TLabelframe", background="#f3f5f8", bordercolor="#cbd3df")
        style.configure("TLabelframe.Label", background="#f3f5f8", foreground="#202938", font=("TkDefaultFont", 9, "bold"))
        style.configure("TButton", padding=(9, 6), background="#e3e9f2", foreground="#172033")
        style.map("TButton", background=[("active", "#d2dceb"), ("pressed", "#c5d2e4")])
        style.configure("TEntry", fieldbackground="#ffffff", foreground="#202938")
        style.configure("TCombobox", fieldbackground="#ffffff", background="#e3e9f2", foreground="#202938")
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground="#202938", rowheight=25)
        style.configure("Treeview.Heading", background="#e3e9f2", foreground="#172033", font=("TkDefaultFont", 9, "bold"))
        style.configure("Vertical.TScrollbar", background="#e3e9f2", troughcolor="#f3f5f8", arrowcolor="#334155")

    def _build(self):
        self.configure(background="#f3f5f8")
        root = ttk.Frame(self, padding=14)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text=APP_NAME, font=("Segoe UI", 22, "bold")).pack(anchor="w")
        ttk.Label(root, text="Installazione ZIP, backup, gestione ON/OFF e verifica dei file installati.",
                  foreground="#666").pack(anchor="w", pady=(0, 10))

        detect = ttk.LabelFrame(root, text="Rilevamento giochi Steam", padding=8)
        detect.pack(fill="x", pady=5)
        ttk.Button(detect, text="Rileva giochi Steam", command=self.detect_steam).pack(side="left")
        self.game_choice = tk.StringVar()
        self.game_combo = ttk.Combobox(detect, textvariable=self.game_choice, state="readonly")
        self.game_combo.pack(side="left", fill="x", expand=True, padx=8)
        ttk.Button(detect, text="Usa gioco selezionato", command=self.use_selected_game).pack(side="left")

        paths = ttk.LabelFrame(root, text="Cartelle di installazione", padding=8)
        paths.pack(fill="x", pady=5)
        self._path_row(paths, "Cartella mod / gioco", self.mod_dir, self.pick_mod)
        self._path_row(paths, "Cartella plugin / cheat", self.cheat_dir, self.pick_cheats)

        actions = ttk.LabelFrame(root, text="Installazione automatica", padding=8)
        actions.pack(fill="x", pady=6)
        ttk.Button(actions, text="Installa MOD da ZIP…", command=lambda: self.install_zip("mod")).pack(side="left", padx=4)
        ttk.Button(actions, text="Installa pacchetto CHEAT da ZIP…", command=lambda: self.install_zip("cheat")).pack(side="left", padx=4)
        ttk.Button(actions, text="Importa cartella…", command=self.import_folder).pack(side="left", padx=4)
        ttk.Button(actions, text="Cerca MOD online", command=lambda: self.search_online("mod")).pack(side="left", padx=4)
        ttk.Button(actions, text="Cerca CHEAT online", command=lambda: self.search_online("cheat")).pack(side="left", padx=4)
        ttk.Button(actions, text="Aggiorna elenco", command=self.refresh_packages).pack(side="right", padx=4)

        manager = ttk.LabelFrame(root, text="Pacchetti installati — seleziona per ON / OFF / DISINSTALLA", padding=8)
        manager.pack(fill="both", expand=True, pady=6)
        frame = ttk.Frame(manager)
        frame.pack(fill="both", expand=True)
        self.package_list = tk.Listbox(frame, height=13, exportselection=False)
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.package_list.yview)
        self.package_list.configure(yscrollcommand=sb.set)
        self.package_list.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        controls = ttk.Frame(manager)
        controls.pack(fill="x", pady=(8, 0))
        ttk.Button(controls, text="ACCENDI", command=lambda: self.set_enabled(True)).pack(side="left", padx=4)
        ttk.Button(controls, text="SPEGNI", command=lambda: self.set_enabled(False)).pack(side="left", padx=4)
        ttk.Button(controls, text="DISINSTALLA", command=self.uninstall_selected).pack(side="left", padx=4)
        ttk.Button(controls, text="VERIFICA FILE", command=self.verify_selected).pack(side="left", padx=4)

        info = ttk.LabelFrame(root, text="Catalogo cheat integrato", padding=8)
        info.pack(fill="x", pady=5)
        catalog = ttk.Treeview(info, columns=("effect", "support"), show="headings", height=5)
        catalog.heading("effect", text="Cheat / funzione")
        catalog.heading("support", text="Descrizione e compatibilità")
        catalog.column("effect", width=190, minwidth=150, stretch=False)
        catalog.column("support", width=760, minwidth=350, stretch=True)
        for cheat_name, description in CHEAT_CATALOG:
            catalog.insert("", "end", values=(cheat_name, description))
        catalog.pack(fill="x", expand=True)
        ttk.Label(info, text=("Catalogo incluso nell'app: le voci sono integrate come catalogo, non come trainer già attivi. "
                              "Per attivare un effetto serve un pacchetto/mod specifico e compatibile con quel gioco e la sua versione. "
                              "Nessuna app può garantire che ogni mod funzioni su ogni gioco."),
                  foreground="#805600", wraplength=950).pack(anchor="w", pady=(6, 0))
        ttk.Label(root, textvariable=self.status, wraplength=980).pack(anchor="w", pady=(6, 0))

    def _path_row(self, parent, label, variable, command):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=3)
        ttk.Label(row, text=label, width=25).pack(side="left")
        ttk.Entry(row, textvariable=variable).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(row, text="Sfoglia…", command=command).pack(side="left")

    def detect_steam(self):
        games = steam_game_folders()
        self.detected_games = games
        self.game_combo["values"] = [p.name for p in games]
        if games:
            self.game_combo.current(0)
            self.status.set(f"Trovati {len(games)} giochi/cartelle Steam. Selezionane uno e premi Usa gioco selezionato.")
        else:
            self.status.set("Nessuna cartella Steam standard trovata. Seleziona manualmente la cartella del gioco.")

    def use_selected_game(self):
        index = self.game_combo.current()
        if index < 0 or index >= len(getattr(self, "detected_games", [])):
            messagebox.showinfo(APP_NAME, "Prima rileva e seleziona un gioco Steam.")
            return
        path = str(self.detected_games[index])
        self.mod_dir.set(path)
        self.status.set("Cartella gioco selezionata: " + path)

    def pick_mod(self):
        p = filedialog.askdirectory(title="Scegli cartella del gioco o destinazione mod")
        if p:
            self.mod_dir.set(p)

    def pick_cheats(self):
        p = filedialog.askdirectory(title="Scegli cartella plugin/cheat del gioco")
        if p:
            self.cheat_dir.set(p)

    def target_for(self, kind):
        value = self.mod_dir.get() if kind == "mod" else self.cheat_dir.get()
        if not value or not Path(value).is_dir():
            messagebox.showwarning(APP_NAME, "Seleziona prima una cartella di destinazione valida.")
            return None
        return Path(value).resolve()

    def install_zip(self, kind):
        target = self.target_for(kind)
        if target is None:
            return
        zip_path = filedialog.askopenfilename(title="Seleziona pacchetto ZIP", filetypes=[("Archivio ZIP", "*.zip")])
        if not zip_path:
            return
        package_name = Path(zip_path).stem
        package_id = uuid4().hex
        backup_root = BACKUP_DIR / package_id
        disabled_root = DISABLED_DIR / package_id
        manifest_path = MANIFEST_DIR / f"{package_id}.json"
        entries = []
        try:
            MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
            BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            DISABLED_DIR.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix="cheat-universa-") as tmp:
                source_root = extract_package(zip_path, tmp)
                files = [p for p in source_root.rglob("*") if p.is_file()]
                if not files:
                    raise ValueError("Non ci sono file nell'archivio.")
                for source in files:
                    rel = source.relative_to(source_root)
                    if any(part in ("", ".", "..") for part in rel.parts):
                        raise ValueError("Percorso file non valido.")
                    destination = target / rel
                    if destination.resolve() == target or target not in destination.resolve().parents:
                        raise ValueError("Percorso di installazione non valido.")
                    backup = None
                    if destination.exists():
                        if not destination.is_file():
                            raise ValueError(f"Conflitto: {rel} è già una cartella.")
                        backup = backup_root / rel
                        backup.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(destination, backup)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, destination)
                    entries.append({"relative": str(rel), "backup": str(backup) if backup else None})
            manifest = {
                "id": package_id, "name": package_name, "kind": kind,
                "target": str(target), "enabled": True, "entries": entries,
                "installed_at": datetime.now().isoformat(timespec="seconds")
            }
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
            self.status.set(f"{kind.upper()} installato: {package_name} ({len(entries)} file). Backup creati dove necessario.")
            self.refresh_packages()
            messagebox.showinfo(APP_NAME, f"Installazione completata: {package_name}\nFile installati: {len(entries)}")
        except Exception as exc:
            # Ripristina i file già toccati se l'installazione fallisce a metà.
            for item in reversed(entries):
                dest = target / item["relative"]
                backup = Path(item["backup"]) if item["backup"] else None
                try:
                    if dest.exists():
                        dest.unlink()
                    if backup and backup.exists():
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(backup, dest)
                except OSError:
                    pass
            shutil.rmtree(backup_root, ignore_errors=True)
            messagebox.showerror(APP_NAME, f"Installazione non riuscita: {exc}")

    def search_online(self, kind):
        game = Path(self.mod_dir.get()).name if self.mod_dir.get() else ""
        if not game or game in (".", "/"):
            game = self.game_choice.get().strip()
        if not game:
            messagebox.showinfo(APP_NAME, "Seleziona prima un gioco Steam o la sua cartella.")
            return
        term = f"{game} {'mods' if kind == 'mod' else 'single player trainer or cheat mod'}"
        url = "https://www.google.com/search?q=" + urllib.parse.quote(term)
        webbrowser.open(url)
        self.status.set("Ricerca aperta nel browser. Controlla sempre fonte, versione e compatibilità.")

    def import_folder(self):
        source = filedialog.askdirectory(title="Seleziona la cartella pacchetto MOD")
        if not source:
            return
        target = self.target_for("mod")
        if target is None:
            return
        source = Path(source).resolve()
        name = source.name
        dest = target / name
        if dest.exists():
            messagebox.showerror(APP_NAME, "Esiste già una cartella con questo nome.")
            return
        package_id = uuid4().hex
        manifest_path = MANIFEST_DIR / f"{package_id}.json"
        try:
            files = [p for p in source.rglob("*") if p.is_file() and not p.is_symlink()]
            if not files:
                raise ValueError("La cartella non contiene file installabili.")
            MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, dest, symlinks=False)
            entries = [{"relative": str((Path(name) / p.relative_to(source)).as_posix()), "backup": None}
                       for p in files]
            manifest = {"id": package_id, "name": name, "kind": "mod", "target": str(target),
                        "enabled": True, "entries": entries,
                        "installed_at": datetime.now().isoformat(timespec="seconds")}
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
            self.status.set(f"Cartella importata e registrata: {name}. Ora è gestibile da ON/OFF e DISINSTALLA.")
            self.refresh_packages()
        except Exception as exc:
            shutil.rmtree(dest, ignore_errors=True)
            manifest_path.unlink(missing_ok=True)
            messagebox.showerror(APP_NAME, f"Importazione non riuscita: {exc}")

    def refresh_packages(self):
        self.package_list.delete(0, "end")
        self.package_rows = []
        if not MANIFEST_DIR.exists():
            return
        for file in sorted(MANIFEST_DIR.glob("*.json")):
            try:
                data = json.loads(file.read_text(encoding="utf-8"))
                self.package_rows.append((file, data))
                state = "ON" if data.get("enabled") else "OFF"
                kind = "MOD" if data.get("kind") == "mod" else "CHEAT"
                self.package_list.insert("end", f"[{state}] [{kind}] {data.get('name', file.stem)}")
            except (OSError, ValueError):
                continue

    def selected_package(self):
        selection = self.package_list.curselection()
        if not selection:
            messagebox.showinfo(APP_NAME, "Seleziona prima un pacchetto installato.")
            return None
        return self.package_rows[selection[0]]

    def set_enabled(self, enabled):
        selected = self.selected_package()
        if not selected:
            return
        manifest_file, data = selected
        if data.get("enabled") == enabled:
            self.status.set("Il pacchetto è già nello stato richiesto.")
            return
        target = Path(data["target"])
        package_id = data["id"]
        disabled_root = DISABLED_DIR / package_id
        moved = []
        try:
            for item in data["entries"]:
                rel = Path(item["relative"])
                if rel.is_absolute() or ".." in rel.parts:
                    raise ValueError(f"Percorso pacchetto non valido: {rel}")
                live = target / rel
                parked = disabled_root / rel
                if enabled:
                    if live.exists():
                        raise FileExistsError(f"Non posso riattivare {rel}: il file esiste già.")
                    if not parked.is_file():
                        raise FileNotFoundError(f"File disattivato non trovato: {rel}")
                    live.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(parked), str(live))
                    moved.append((live, parked))
                else:
                    if not live.is_file():
                        raise FileNotFoundError(f"File installato non trovato: {rel}")
                    parked.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(live), str(parked))
                    moved.append((parked, live))
            data["enabled"] = enabled
            temp_manifest = manifest_file.with_suffix(".json.tmp")
            temp_manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            temp_manifest.replace(manifest_file)
            self.status.set(("Attivato: " if enabled else "Disattivato: ") + data["name"])
            self.refresh_packages()
        except Exception as exc:
            for moved_path, original_path in reversed(moved):
                try:
                    original_path.parent.mkdir(parents=True, exist_ok=True)
                    if moved_path.exists() and not original_path.exists():
                        shutil.move(str(moved_path), str(original_path))
                except OSError:
                    pass
            messagebox.showerror(APP_NAME, f"Operazione non completata; ripristino automatico tentato: {exc}")


    def verify_selected(self):
        selected = self.selected_package()
        if not selected:
            return
        manifest_file, data = selected
        target = Path(data.get("target", ""))
        missing = []
        present = 0
        for item in data.get("entries", []):
            rel = Path(item.get("relative", ""))
            live = target / rel
            parked = DISABLED_DIR / data.get("id", "") / rel
            if live.is_file() or parked.is_file():
                present += 1
            else:
                missing.append(str(rel))
        if missing:
            messagebox.showwarning(APP_NAME, "Controllo file: " + str(present) + " presenti, " + str(len(missing)) + " mancanti.\\n" + "\\n".join(missing[:15]))
            self.status.set("Verifica completata: file mancanti rilevati.")
        else:
            messagebox.showinfo(APP_NAME, "Tutti i " + str(present) + " file registrati sono presenti. Questo controllo non garantisce la compatibilità con il gioco.")
            self.status.set("Verifica dei file completata.")

    def uninstall_selected(self):
        selected = self.selected_package()
        if not selected:
            return
        manifest_file, data = selected
        if not messagebox.askyesno(APP_NAME, f"Disinstallare {data['name']} e ripristinare i file originali?"):
            return
        target = Path(data["target"])
        disabled_root = DISABLED_DIR / data["id"]
        errors = []
        for item in reversed(data["entries"]):
            rel = Path(item["relative"])
            live = target / rel
            parked = disabled_root / rel
            current = parked if parked.exists() else live
            try:
                if current.exists():
                    current.unlink()
                backup = Path(item["backup"]) if item.get("backup") else None
                if backup and backup.exists():
                    live.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(backup, live)
            except OSError as exc:
                errors.append(f"{rel}: {exc}")
        if errors:
            messagebox.showerror(APP_NAME, "Alcuni file non sono stati ripristinati:\n" + "\n".join(errors))
            return
        manifest_file.unlink(missing_ok=True)
        shutil.rmtree(BACKUP_DIR / data["id"], ignore_errors=True)
        shutil.rmtree(disabled_root, ignore_errors=True)
        self.status.set("Disinstallato e ripristinati i file originali: " + data["name"])
        self.refresh_packages()

if __name__ == "__main__":
    Manager().mainloop()
