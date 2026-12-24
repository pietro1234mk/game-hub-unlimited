#!/usr/bin/env python3
"""P13TRO1234 TOOLS — cross-platform game and mod library (safe, user-controlled)."""
from __future__ import annotations
import json, os, shutil, subprocess, sys, zipfile
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP = "P13TRO1234 TOOLS"
DATA = Path.home() / ".p13tro1234-tools"
BACKUPS = DATA / "backups"
MANIFEST = DATA / "mods.json"

def steam_roots():
    candidates = []
    if sys.platform == "win32":
        for base in (os.environ.get("PROGRAMFILES(X86)"), os.environ.get("PROGRAMFILES")):
            if base: candidates.append(Path(base) / "Steam")
    elif sys.platform == "darwin":
        candidates.append(Path.home() / "Library/Application Support/Steam")
    else:
        candidates += [Path.home()/".steam/steam", Path.home()/".local/share/Steam",
                       Path.home()/".var/app/com.valvesoftware.Steam/.local/share/Steam"]
    return [p for p in candidates if p.exists()]

def libraries(root):
    found = [root]
    vdf = root / "steamapps/libraryfolders.vdf"
    if vdf.exists():
        import re
        try:
            for raw in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(errors="ignore")):
                p = Path(raw.replace("\\\\", "\\"))
                if p.exists() and p not in found: found.append(p)
        except OSError: pass
    return found

def load_manifest():
    try: return json.loads(MANIFEST.read_text())
    except (OSError, ValueError): return {}

def save_manifest(data):
    DATA.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(data, indent=2))

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP); self.geometry("900x600"); self.minsize(720, 480)
        self.games = {}; self.mods = load_manifest()
        self._ui(); self.scan_games(); self.refresh_mods()

    def _ui(self):
        style = ttk.Style(self)
        try: style.theme_use("clam")
        except tk.TclError: pass
        header = ttk.Frame(self, padding=14); header.pack(fill="x")
        ttk.Label(header, text=APP, font=("TkDefaultFont", 20, "bold")).pack(side="left")
        ttk.Label(header, text="Windows • Linux • gratuito", foreground="#16834a").pack(side="right")
        tabs = ttk.Notebook(self); tabs.pack(fill="both", expand=True, padx=12, pady=8)
        self.games_tab = ttk.Frame(tabs, padding=12); self.mods_tab = ttk.Frame(tabs, padding=12)
        self.lua_tab = ttk.Frame(tabs, padding=12)
        tabs.add(self.games_tab, text="Giochi Steam"); tabs.add(self.mods_tab, text="Mod manager")
        tabs.add(self.lua_tab, text="Lua tools")
        self.game_list = tk.Listbox(self.games_tab, height=18)
        self.game_list.pack(fill="both", expand=True)
        bar = ttk.Frame(self.games_tab); bar.pack(fill="x", pady=8)
        ttk.Button(bar, text="Rileva giochi", command=self.scan_games).pack(side="left")
        ttk.Button(bar, text="Apri cartella gioco", command=self.open_game).pack(side="left", padx=8)
        ttk.Label(self.mods_tab, text="Seleziona un gioco, poi importa un archivio ZIP. I file esistenti non vengono sovrascritti.").pack(anchor="w", pady=5)
        self.mod_list = tk.Listbox(self.mods_tab, height=15); self.mod_list.pack(fill="both", expand=True)
        bar = ttk.Frame(self.mods_tab); bar.pack(fill="x", pady=8)
        ttk.Button(bar, text="Importa ZIP", command=self.install_zip).pack(side="left")
        ttk.Button(bar, text="Apri cartella", command=self.open_selected_mod).pack(side="left", padx=6)
        ttk.Button(bar, text="Disinstalla mod", command=self.uninstall_mod).pack(side="left")
        ttk.Label(self.lua_tab, text="Libreria Lua: importa e conserva script per giochi che supportano ufficialmente Lua/modding.").pack(anchor="w", pady=6)
        ttk.Button(self.lua_tab, text="Importa script Lua", command=self.import_lua).pack(anchor="w")
        self.lua_list = tk.Listbox(self.lua_tab); self.lua_list.pack(fill="both", expand=True, pady=8)
        ttk.Label(self, text="Nota: compatibilità e caricamento delle mod dipendono dal singolo gioco. Nessuno sblocco di giochi o aggiramento DRM.", padding=8).pack(fill="x")

    def scan_games(self):
        self.games.clear(); self.game_list.delete(0, "end")
        for root in steam_roots():
            for lib in libraries(root):
                apps = lib / "steamapps"
                if apps.exists():
                    for folder in apps.glob("appmanifest_*.acf"):
                        try:
                            import re
                            data = folder.read_text(errors="ignore")
                            name = re.search(r'"name"\s+"([^"]+)"', data)
                            appid = re.search(r'"appid"\s+"(\d+)"', data)
                            if name and appid:
                                path = apps / "common" / name.group(1)
                                self.games[name.group(1)] = path
                        except OSError: pass
        for name in sorted(self.games): self.game_list.insert("end", name)
        if not self.games: self.game_list.insert("end", "Nessun gioco trovato: controlla l'installazione di Steam.")

    def selected_game(self):
        sel = self.game_list.curselection()
        if not sel: return None
        name = self.game_list.get(sel[0])
        return self.games.get(name)

    def open_path(self, path):
        if not path or not path.exists(): return messagebox.showwarning(APP, "Cartella non trovata.")
        try:
            if sys.platform == "win32": os.startfile(path)
            elif sys.platform == "darwin": subprocess.Popen(["open", str(path)])
            else: subprocess.Popen(["xdg-open", str(path)])
        except Exception as e: messagebox.showerror(APP, str(e))

    def open_game(self): self.open_path(self.selected_game())

    def refresh_mods(self):
        self.mod_list.delete(0, "end")
        for key, item in self.mods.items():
            self.mod_list.insert("end", f"{item.get('game','?')} — {item.get('name',key)}")

    def install_zip(self):
        game = self.selected_game()
        if not game: return messagebox.showinfo(APP, "Seleziona prima un gioco Steam.")
        archive = filedialog.askopenfilename(filetypes=[("Archivio ZIP", "*.zip")])
        if not archive: return
        try:
            with zipfile.ZipFile(archive) as z:
                entries = [i for i in z.infolist() if not i.is_dir()]
                if not entries: raise ValueError("Archivio vuoto.")
                for i in entries:
                    target = (game / i.filename).resolve()
                    if game.resolve() not in target.parents: raise ValueError("ZIP non valido: percorso non consentito.")
                conflicts = [i.filename for i in entries if (game / i.filename).exists()]
                if conflicts: raise FileExistsError("File già presenti: " + ", ".join(conflicts[:5]) + ". Nessun file è stato modificato.")
                mod_id = str(len(self.mods) + 1) + "-" + Path(archive).stem
                dest = DATA / "installed" / mod_id
                dest.mkdir(parents=True, exist_ok=True)
                installed = []
                for i in entries:
                    target = game / i.filename
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(i) as src, target.open("xb") as out: shutil.copyfileobj(src, out)
                    installed.append(str(target))
                self.mods[mod_id] = {"name": Path(archive).stem, "game": game.name, "files": installed, "active": True}
                save_manifest(self.mods); self.refresh_mods()
                messagebox.showinfo(APP, f"Installati {len(installed)} file. Verifica sempre la compatibilità con il gioco.")
        except Exception as e: messagebox.showerror(APP, f"Installazione non completata: {e}")

    def selected_mod_id(self):
        sel = self.mod_list.curselection()
        if not sel: return None
        return list(self.mods)[sel[0]]

    def open_selected_mod(self):
        mid = self.selected_mod_id()
        if mid: self.open_path(Path(self.mods[mid]["files"][0]).parent)

    def uninstall_mod(self):
        mid = self.selected_mod_id()
        if not mid: return
        item = self.mods[mid]
        if not messagebox.askyesno(APP, f"Rimuovere i {len(item['files'])} file gestiti da questa mod?"): return
        for raw in item["files"]:
            p = Path(raw)
            try:
                if p.is_file(): p.unlink()
            except OSError: pass
        del self.mods[mid]; save_manifest(self.mods); self.refresh_mods()
        messagebox.showinfo(APP, "File della mod rimossi. Le cartelle vuote non vengono eliminate.")

    def import_lua(self):
        path = filedialog.askopenfilename(filetypes=[("Script Lua", "*.lua")])
        if not path: return
        dest = DATA / "lua"; dest.mkdir(parents=True, exist_ok=True)
        target = dest / Path(path).name
        if target.exists(): return messagebox.showwarning(APP, "Esiste già uno script con questo nome.")
        shutil.copy2(path, target); self.lua_list.insert("end", target.name)

if __name__ == "__main__":
    App().mainloop()
