import json
import os
import shutil
import tempfile
import zipfile
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from datetime import datetime
from uuid import uuid4

APP_NAME = "Cheat Universa Mod"
APP_VERSION = "1.0.2"
DATA_DIR = Path.home() / ".cheat_universa_mod"
MANIFEST_DIR = DATA_DIR / "packages"
BACKUP_DIR = DATA_DIR / "backups"
DISABLED_DIR = DATA_DIR / "disabled"

CHEAT_CATEGORIES = [
    "God Mode", "Noclip", "Vita infinita", "One-Shot Kill",
    "Soldi infiniti", "Gemme infinite", "Tempo infinito",
    "Risorse illimitate", "Sblocca armi", "Sblocca tutto",
]

def steam_game_folders():
    home = Path.home()
    candidates = [
        Path("C:/Program Files (x86)/Steam/steamapps/common"),
        Path("C:/Program Files/Steam/steamapps/common"),
        home / ".steam/steam/steamapps/common",
        home / ".local/share/Steam/steamapps/common",
        home / "Library/Application Support/Steam/steamapps/common",
    ]
    found = []
    for folder in candidates:
        if folder.is_dir():
            found.extend(p for p in folder.iterdir() if p.is_dir())
    return sorted(set(found), key=lambda p: p.name.lower())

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
        self._build()
        self.refresh_packages()

    def _build(self):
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

        info = ttk.LabelFrame(root, text="Categorie cheat", padding=8)
        info.pack(fill="x", pady=5)
        ttk.Label(info, text=" • ".join(CHEAT_CATEGORIES), wraplength=950).pack(anchor="w")
        ttk.Label(info, text=("I cheat devono essere pacchetti specifici per quel gioco e per il relativo loader. "
                              "Questa app installa e organizza i file: non crea cheat universali e non modifica la memoria del gioco."),
                  foreground="#8a5a00", wraplength=950).pack(anchor="w", pady=(5, 0))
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

    def import_folder(self):
        source = filedialog.askdirectory(title="Seleziona la cartella pacchetto")
        if not source:
            return
        kind = "mod"
        target = self.target_for(kind)
        if target is None:
            return
        source = Path(source)
        name = source.name
        dest = target / name
        if dest.exists():
            messagebox.showerror(APP_NAME, "Esiste già una cartella con questo nome.")
            return
        try:
            shutil.copytree(source, dest)
            self.status.set(f"Cartella importata: {name}. Verifica loader e compatibilità.")
        except Exception as exc:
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
        try:
            for item in data["entries"]:
                rel = Path(item["relative"])
                live = target / rel
                parked = disabled_root / rel
                if enabled:
                    if live.exists():
                        raise FileExistsError(f"Non posso riattivare {rel}: il file esiste già.")
                    if not parked.exists():
                        raise FileNotFoundError(f"File disattivato non trovato: {rel}")
                    live.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(parked), str(live))
                else:
                    if not live.is_file():
                        raise FileNotFoundError(f"File installato non trovato: {rel}")
                    parked.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(live), str(parked))
            data["enabled"] = enabled
            manifest_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            self.status.set(("Attivato: " if enabled else "Disattivato: ") + data["name"])
            self.refresh_packages()
        except Exception as exc:
            messagebox.showerror(APP_NAME, f"Operazione non completata: {exc}")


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
