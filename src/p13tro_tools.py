#!/usr/bin/env python3
"""GAME HUB UNLIMITED 1.0.0.1.0 — expanded gaming hub for Windows/Linux."""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys, webbrowser, zipfile, stat
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP = "GAME HUB UNLIMITED"
VERSION = "1.0.0.1.0"
DATA = Path.home() / ".game-hub-unlimited"
MANIFEST = DATA / "mods.json"
CUSTOM_GAMES = DATA / "custom_games.json"
MAX_ZIP_BYTES = 500 * 1024 * 1024

# Official home pages. External applications remain independently licensed.
TOOLS = [
    ("WeMod", "Cheat app", "Freemium", "https://www.wemod.com/", "Trainer catalog; some functions require a paid plan."),
    ("PLITCH", "Cheat app", "Freemium", "https://www.plitch.com/", "Game trainers; catalog and features depend on subscription."),
    ("Cheat Engine", "Cheat app", "Free / open source", "https://www.cheatengine.org/", "Advanced memory editor; use only with offline games you own."),
    ("FLiNG Trainers", "Cheat app", "Free (where offered)", "https://flingtrainer.com/", "Independent game-specific trainers; check each download."),
    ("Cheat Happens / Aurora", "Cheat app", "Freemium", "https://www.cheathappens.com/", "Trainer platform with free and paid content."),
    ("GameBuff", "Cheat app", "Freemium", "https://www.gamebuff.cn/", "Game-specific trainer platform; check current terms."),
    ("Nexus Mods", "Mod manager / catalog", "Free / optional paid", "https://www.nexusmods.com/", "Mod catalog; premium membership is optional."),
    ("Vortex", "Mod manager", "Free", "https://www.nexusmods.com/about/vortex/", "Nexus Mods manager for supported games."),
    ("Mod Organizer 2", "Mod manager", "Free / open source", "https://www.modorganizer.org/", "Profile-based mod manager for supported games."),
    ("Thunderstore", "Mod catalog", "Free", "https://thunderstore.io/", "Community mod catalog for supported games."),
    ("r2modman", "Mod manager", "Free / open source", "https://github.com/ebkr/r2modmanPlus", "Mod manager for supported Thunderstore games."),
    ("CurseForge", "Mod manager / catalog", "Free", "https://www.curseforge.com/", "Mods and modpacks for supported games."),
    ("Steam Workshop", "Mod platform", "Free", "https://steamcommunity.com/workshop/", "Official Steam community workshop."),
    ("GameBanana", "Mod catalog", "Free", "https://gamebanana.com/", "Community mods, skins and resources."),
    ("Mod DB", "Mod catalog", "Free", "https://www.moddb.com/", "Community game modifications."),
    ("RetroArch", "Emulator / cheats", "Free / open source", "https://www.retroarch.com/", "Emulation frontend with supported cheat-file workflows."),
    ("Lua", "Scripting", "Free / open source", "https://www.lua.org/", "Lua language reference; scripts are stored locally by this app."),
]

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
        try:
            for raw in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(errors="ignore")):
                p = Path(raw.replace("\\\\", "\\"))
                if p.exists() and p not in found: found.append(p)
        except OSError: pass
    return found

def load_manifest():
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}

def save_manifest(data):
    DATA.mkdir(parents=True, exist_ok=True)
    temp = MANIFEST.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(MANIFEST)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP}  •  {VERSION}")
        self.geometry("1240x820")
        self.minsize(900, 640)
        self.configure(bg="#090b16")
        self.games = {}
        self.custom_games = self._load_custom_games()
        self.mods = load_manifest()
        self.filtered_tools = list(TOOLS)
        self._style()
        self._ui()
        self.scan_games()
        self.refresh_mods()
        self.refresh_lua()

    def _style(self):
        s = ttk.Style(self)
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure(".", font=("Segoe UI", 10), background="#111629", foreground="#eeeeff")
        s.configure("TFrame", background="#111629")
        s.configure("Header.TFrame", background="#090b16")
        s.configure("TLabel", background="#111629", foreground="#eeeeff")
        s.configure("Title.TLabel", background="#090b16", foreground="#ffffff", font=("Segoe UI", 24, "bold"))
        s.configure("Sub.TLabel", background="#090b16", foreground="#9aa8c9")
        s.configure("TButton", background="#7655ff", foreground="#ffffff", padding=(12, 8), borderwidth=0)
        s.map("TButton", background=[("active", "#987cff"), ("disabled", "#343b52")])
        s.configure("TNotebook", background="#090b16", borderwidth=0)
        s.configure("TNotebook.Tab", background="#202943", foreground="#dce6ff", padding=(16, 10))
        s.map("TNotebook.Tab", background=[("selected", "#7655ff")], foreground=[("selected", "#ffffff")])
        s.configure("Treeview", background="#151d33", fieldbackground="#151d33", foreground="#eeeeff", rowheight=28)
        s.configure("Treeview.Heading", background="#293654", foreground="#ffffff", font=("Segoe UI", 9, "bold"))
        s.configure("TEntry", fieldbackground="#202943", foreground="#ffffff")
        s.configure("TCombobox", fieldbackground="#202943", foreground="#ffffff")
        s.configure("TLabelframe", background="#111629", foreground="#8deaff")
        s.configure("TLabelframe.Label", background="#111629", foreground="#8deaff")

    def _ui(self):
        header = ttk.Frame(self, style="Header.TFrame", padding=(20, 18))
        header.pack(fill="x")
        ttk.Label(header, text="⚡ GAME HUB UNLIMITED", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="NEON GAMING EDITION", foreground="#8deaff",
                  background="#090b16", font=("Segoe UI", 9, "bold")).pack(side="left", padx=18, pady=(10, 0))
        ttk.Label(header, text=f"VERSIONE {VERSION}  •  WINDOWS / LINUX  •  HUB GRATUITO",
                  style="Sub.TLabel").pack(side="right", pady=8)
        ttk.Label(self, text="◆  GAME LIBRARY     ◆  MODS PER GAME     ◆  TRAINER & CHEAT HUB     ◆  TOOLBOX",
                  style="Sub.TLabel").pack(anchor="w", padx=22, pady=(0, 10))

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self.games_tab = ttk.Frame(tabs, padding=14)
        self.mods_tab = ttk.Frame(tabs, padding=14)
        self.cheats_tab = ttk.Frame(tabs, padding=14)
        self.tools_tab = ttk.Frame(tabs, padding=14)
        self.lua_tab = ttk.Frame(tabs, padding=14)
        self.diagnostics_tab = ttk.Frame(tabs, padding=14)
        tabs.add(self.games_tab, text="  GIOCHI  ")
        tabs.add(self.cheats_tab, text="  CHEAT HUB  ")
        tabs.add(self.tools_tab, text="  TUTTI I TOOLS  ")
        tabs.add(self.lua_tab, text="  LUA TOOLS  ")
        tabs.add(self.diagnostics_tab, text="  DIAGNOSTICA  ")
        self._games_ui()
        self._cheats_ui()
        self._tools_ui()
        self._lua_ui()
        self._diagnostics_ui()
        footer = ttk.Label(self, text="Mod e trainer sono specifici per ogni gioco. Usa cheat e trainer solo in single-player/offline. Nessun DRM o anti-cheat viene aggirato.",
                           style="Sub.TLabel", padding=(16, 8))
        footer.pack(fill="x")

    def _games_ui(self):
        ttk.Label(self.games_tab, text="LIBRERIA GIOCHI", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(self.games_tab, text="Seleziona un titolo e apri la sua scheda personale: avvio, mod e cheat specifici. Doppio clic per aprire la scheda.").pack(anchor="w", pady=(3, 10))
        row = ttk.Frame(self.games_tab); row.pack(fill="x", pady=4)
        self.game_search = tk.StringVar()
        ent = ttk.Entry(row, textvariable=self.game_search); ent.pack(side="left", fill="x", expand=True)
        ent.bind("<KeyRelease>", lambda _e: self.filter_games())
        ttk.Button(row, text="Rileva giochi", command=self.scan_games).pack(side="left", padx=8)
        self.game_list = tk.Listbox(self.games_tab, bg="#151d33", fg="#f0edff", selectbackground="#7655ff",
                                    relief="flat", highlightthickness=0, font=("Segoe UI", 11))
        self.game_list.pack(fill="both", expand=True, pady=8)
        self.game_list.bind("<Double-Button-1>", lambda _e: self.open_game_detail())
        bar = ttk.Frame(self.games_tab); bar.pack(fill="x")
        ttk.Button(bar, text="Apri cartella gioco", command=self.open_game).pack(side="left")
        ttk.Button(bar, text="Copia AppID / cerca su Steam", command=self.search_selected_game).pack(side="left", padx=8)
        ttk.Button(bar, text="AGGIUNGI GIOCO EXE", command=self.add_custom_game).pack(side="left", padx=8)
        ttk.Button(bar, text="APRI SCHEDA GIOCO", command=self.open_game_detail).pack(side="left", padx=8)
        ttk.Button(bar, text="AVVIA GIOCO", command=self.launch_selected_game).pack(side="left")
        self.game_status = ttk.Label(self.games_tab, text=""); self.game_status.pack(anchor="w", pady=6)

    def _mods_ui(self):
        ttk.Label(self.mods_tab, text="Gestore mod", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(self.mods_tab, text="Installa mod ZIP nel gioco selezionato. I file originali vengono salvati in backup prima della sostituzione.",
                  wraplength=950).pack(anchor="w", pady=(3, 10))
        self.mod_tree = ttk.Treeview(self.mods_tab, columns=("game", "name", "state", "count"), show="headings")
        for col, label, width in [("game","Gioco",250),("name","Mod",360),("state","Stato",120),("count","File",80)]:
            self.mod_tree.heading(col, text=label); self.mod_tree.column(col, width=width, anchor="w")
        self.mod_tree.pack(fill="both", expand=True, pady=8)
        bar = ttk.Frame(self.mods_tab); bar.pack(fill="x")
        ttk.Button(bar, text="IMPORTA ZIP", command=self.install_zip).pack(side="left")
        ttk.Button(bar, text="ACCENDI / SPEGNI", command=self.toggle_mod).pack(side="left", padx=8)
        ttk.Button(bar, text="APRI CARTELLA", command=self.open_selected_mod).pack(side="left")
        ttk.Button(bar, text="DISINSTALLA", command=self.uninstall_mod).pack(side="left", padx=8)

    def _cheats_ui(self):
        ttk.Label(self.cheats_tab, text="CHEAT INTEGRATI • SINGLE-PLAYER", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(self.cheats_tab, text="Comandi consultabili e copiabili direttamente nell'app. Nessuna modifica alla memoria del gioco.",
                  wraplength=950).pack(anchor="w", pady=(3, 8))
        row = ttk.Frame(self.cheats_tab); row.pack(fill="x")
        self.cheat_game = tk.StringVar(value="Tutti i giochi")
        game_picker = ttk.Combobox(row, textvariable=self.cheat_game, state="readonly", width=28,
                                   values=("Tutti i giochi", "Minecraft Java", "Minecraft Bedrock", "Skyrim Special Edition", "Fallout 4"))
        game_picker.pack(side="left")
        game_picker.bind("<<ComboboxSelected>>", lambda _e: self.refresh_builtin_cheats())
        self.cheat_search = tk.StringVar()
        entry = ttk.Entry(row, textvariable=self.cheat_search); entry.pack(side="left", fill="x", expand=True, padx=8)
        entry.bind("<KeyRelease>", lambda _e: self.refresh_builtin_cheats())
        self.builtin_cheat_tree = ttk.Treeview(self.cheats_tab, columns=("command","description","support"), show="headings")
        for col, label, width in [("command","Comando",360),("description","Effetto",420),("support","Supporto",150)]:
            self.builtin_cheat_tree.heading(col, text=label); self.builtin_cheat_tree.column(col, width=width, anchor="w")
        self.builtin_cheat_tree.pack(fill="both", expand=True, pady=8)
        self.builtin_cheat_tree.bind("<<TreeviewSelect>>", self.show_builtin_cheat)
        self.cheat_detail = tk.StringVar(value="Seleziona un comando.")
        ttk.Label(self.cheats_tab, textvariable=self.cheat_detail, wraplength=950).pack(anchor="w")
        ttk.Button(self.cheats_tab, text="COPIA COMANDO", command=self.copy_builtin_cheat).pack(anchor="w", pady=5)
        ttk.Separator(self.cheats_tab).pack(fill="x", pady=6)
        ttk.Label(self.cheats_tab, text="Cataloghi esterni (non integrati):").pack(anchor="w")
        self.cheat_tree = ttk.Treeview(self.cheats_tab, columns=("kind","cost","description"), show="tree headings", height=4)
        self.cheat_tree.heading("#0", text="Applicazione"); self.cheat_tree.column("#0", width=220)
        self.cheat_tree.heading("kind", text="Categoria"); self.cheat_tree.column("kind", width=170)
        self.cheat_tree.heading("cost", text="Costo"); self.cheat_tree.column("cost", width=150)
        self.cheat_tree.heading("description", text="Informazioni"); self.cheat_tree.column("description", width=520)
        self.cheat_tree.pack(fill="x", pady=5)
        for name, kind, cost, url, desc in TOOLS:
            if kind == "Cheat app": self.cheat_tree.insert("", "end", iid="cheat_"+str(len(self.cheat_tree.get_children())), text=name, values=(kind,cost,desc), tags=(url,))
        self.cheat_tree.bind("<Double-1>", self.open_selected_cheat)
        ttk.Button(self.cheats_tab, text="APRI SERVIZIO ESTERNO", command=self.open_selected_cheat).pack(anchor="w")
        self.refresh_builtin_cheats()

    def builtin_cheats(self):
        return [
            ("/gamemode creative", "Attiva la modalità Creativa. Tutorial: apri la chat, inserisci il comando e premi Invio; i comandi devono essere abilitati.", "Minecraft Java"),
            ("/gamemode survival", "Attiva la modalità Sopravvivenza.", "Minecraft Java"),
            ("/gamerule keepInventory true", "Mantiene l'inventario dopo la sconfitta.", "Minecraft Java"),
            ("/time set day", "Imposta il giorno.", "Minecraft Java"),
            ("/weather clear", "Mette il cielo sereno.", "Minecraft Java"),
            ("/difficulty peaceful", "Imposta la difficoltà Pacifica.", "Minecraft Java"),
            ("/effect give @p minecraft:night_vision 99999 0 true", "Applica visione notturna.", "Minecraft Java"),
            ("/give @p minecraft:diamond 64", "Aggiunge 64 diamanti.", "Minecraft Java"),
            ("/gamemode creative", "Attiva la modalità Creativa.", "Minecraft Bedrock"),
            ("/gamemode survival", "Attiva la modalità Sopravvivenza.", "Minecraft Bedrock"),
            ("/gamerule keepInventory true", "Mantiene l'inventario dopo la sconfitta.", "Minecraft Bedrock"),
            ("/time set day", "Imposta il giorno.", "Minecraft Bedrock"),
            ("/weather clear", "Mette il cielo sereno.", "Minecraft Bedrock"),
            ("/difficulty peaceful", "Imposta la difficoltà Pacifica.", "Minecraft Bedrock"),
            ("/effect @p night_vision 99999 0 true", "Applica visione notturna.", "Minecraft Bedrock"),
            ("/give @p diamond 64", "Aggiunge 64 diamanti.", "Minecraft Bedrock"),
            ("tgm", "Attiva o disattiva la modalità invulnerabilità del gioco.", "Skyrim Special Edition"),
            ("tcl", "Attiva o disattiva la collisione del personaggio.", "Skyrim Special Edition"),
            ("player.additem 0000000F 1000", "Aggiunge 1000 monete d'oro.", "Skyrim Special Edition"),
            ("player.setav carryweight 1000", "Imposta la capacità di trasporto.", "Skyrim Special Edition"),
            ("tgm", "Attiva o disattiva la modalità invulnerabilità del gioco.", "Fallout 4"),
            ("tcl", "Attiva o disattiva la collisione del personaggio.", "Fallout 4"),
            ("player.additem 0000000F 1000", "Aggiunge 1000 tappi.", "Fallout 4"),
        ]

    def refresh_builtin_cheats(self):
        if not hasattr(self, "builtin_cheat_tree"): return
        for item in self.builtin_cheat_tree.get_children(): self.builtin_cheat_tree.delete(item)
        query = self.cheat_search.get().casefold().strip()
        selected_game = self.cheat_game.get()
        if selected_game == "Nessun profilo integrato":
            self.cheat_detail.set("Non ci sono ancora cheat integrati verificati per questo gioco. Il catalogo non inventa comandi: il supporto va aggiunto titolo per titolo.")
            return
        for index, (command, description, support) in enumerate(self.builtin_cheats()):
            if selected_game not in ("Tutti i giochi", support): continue
            if query and query not in (command + " " + description + " " + support).casefold(): continue
            self.builtin_cheat_tree.insert("", "end", iid=f"builtin{index}", values=(command, description, support))

    def show_builtin_cheat(self, _event=None):
        sel = self.builtin_cheat_tree.selection()
        if not sel: return
        command, description, support = self.builtin_cheat_tree.item(sel[0], "values")
        if support.startswith("Minecraft"):
            guide = "Tutorial: apri la chat del mondo single-player, incolla il comando e premi Invio. I trucchi devono essere consentiti nel mondo."
        else:
            guide = "Tutorial: avvia una partita single-player, apri la console sviluppatore (il tasto varia in base alla tastiera), inserisci il comando e premi Invio. Ripeti tgm o tcl per disattivare l'effetto."
        self.cheat_detail.set(f"{description} Gioco: {support}. {guide} Compatibilità da verificare con la versione del gioco.")

    def copy_builtin_cheat(self):
        sel = self.builtin_cheat_tree.selection()
        if not sel: return messagebox.showinfo(APP, "Seleziona prima un comando.")
        command = self.builtin_cheat_tree.item(sel[0], "values")[0]
        self.clipboard_clear(); self.clipboard_append(command)
        messagebox.showinfo(APP, "Comando copiato. Incollalo nella chat del tuo mondo single-player.")


    def _tools_ui(self):
        ttk.Label(self.tools_tab, text="Toolbox universale", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(self.tools_tab, text="Catalogo di mod manager, cataloghi mod, emulatori e strumenti cheat di terze parti.",
                  ).pack(anchor="w", pady=(3, 10))
        row = ttk.Frame(self.tools_tab); row.pack(fill="x")
        self.tool_search = tk.StringVar()
        e = ttk.Entry(row, textvariable=self.tool_search); e.pack(side="left", fill="x", expand=True)
        e.bind("<KeyRelease>", lambda _e: self.filter_tools())
        ttk.Button(row, text="Apri selezionato", command=self.open_selected_tool).pack(side="left", padx=8)
        self.tool_tree = ttk.Treeview(self.tools_tab, columns=("kind","cost","description"), show="tree headings")
        self.tool_tree.heading("#0", text="Tool"); self.tool_tree.column("#0", width=210)
        self.tool_tree.heading("kind", text="Tipo"); self.tool_tree.column("kind", width=190)
        self.tool_tree.heading("cost", text="Costo"); self.tool_tree.column("cost", width=150)
        self.tool_tree.heading("description", text="Descrizione"); self.tool_tree.column("description", width=520)
        self.tool_tree.pack(fill="both", expand=True, pady=10)
        self.filter_tools()

    def _lua_ui(self):
        ttk.Label(self.lua_tab, text="Libreria Lua", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(self.lua_tab, text="Importa e conserva script .lua. Gli script non vengono eseguiti automaticamente.",
                  ).pack(anchor="w", pady=(3, 10))
        self.lua_list = tk.Listbox(self.lua_tab, bg="#151d33", fg="#f0edff", selectbackground="#7655ff",
                                   relief="flat", highlightthickness=0, font=("Segoe UI", 11))
        self.lua_list.pack(fill="both", expand=True, pady=8)
        ttk.Button(self.lua_tab, text="IMPORTA SCRIPT LUA", command=self.import_lua).pack(anchor="w")


    def _load_custom_games(self):
        try:
            data = json.loads(CUSTOM_GAMES.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def _save_custom_games(self):
        DATA.mkdir(parents=True, exist_ok=True)
        temp = CUSTOM_GAMES.with_suffix(".tmp")
        temp.write_text(json.dumps(self.custom_games, indent=2), encoding="utf-8")
        temp.replace(CUSTOM_GAMES)

    def add_custom_game(self):
        selected = filedialog.askopenfilename(
            title="Seleziona il file eseguibile del gioco",
            filetypes=[("Tutti i file", "*")]
        )
        if not selected:
            return
        exe = Path(selected).expanduser().resolve()
        if not exe.is_file():
            return messagebox.showerror(APP, "Il file selezionato non esiste.")
        name = exe.stem
        if any(str(x.get("executable", "")).casefold() == str(exe).casefold() for x in self.custom_games):
            return messagebox.showinfo(APP, "Questo gioco è già nella libreria.")
        self.custom_games.append({"name": name, "executable": str(exe), "path": str(exe.parent)})
        self._save_custom_games()
        self.scan_games()
        messagebox.showinfo(APP, f"{name} aggiunto alla libreria locale.")

    def launch_selected_game(self):
        name = self.selected_game_name()
        if not name:
            return messagebox.showinfo(APP, "Seleziona prima un gioco.")
        info = self.games.get(name, {})
        executable = info.get("executable")
        try:
            if executable and Path(executable).is_file():
                subprocess.Popen([str(executable)], cwd=str(Path(executable).parent))
            elif info.get("appid"):
                webbrowser.open("steam://run/" + str(info["appid"]))
            else:
                self.open_path(info.get("path"))
        except Exception as exc:
            messagebox.showerror(APP, f"Avvio non riuscito: {exc}")

    def _diagnostics_ui(self):
        ttk.Label(self.diagnostics_tab, text="Centro diagnostica", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(self.diagnostics_tab, text="Controlli locali: sistema, Python, Steam, libreria giochi e archivio backup.").pack(anchor="w", pady=(3, 10))
        self.diagnostics_text = tk.Text(self.diagnostics_tab, height=18, bg="#151d33", fg="#dce6ff",
                                        insertbackground="#ffffff", relief="flat", wrap="word")
        self.diagnostics_text.pack(fill="both", expand=True, pady=8)
        row = ttk.Frame(self.diagnostics_tab)
        row.pack(fill="x")
        ttk.Button(row, text="ESEGUI DIAGNOSTICA", command=self.run_diagnostics).pack(side="left")
        ttk.Button(row, text="APRI CARTELLA DATI", command=lambda: self.open_path(DATA)).pack(side="left", padx=8)
        self.run_diagnostics()

    def run_diagnostics(self):
        steam = steam_roots()
        backup = DATA / "backups"
        disabled = DATA / "disabled"
        backup_files = sum(1 for p in backup.rglob("*") if p.is_file()) if backup.exists() else 0
        disabled_files = sum(1 for p in disabled.rglob("*") if p.is_file()) if disabled.exists() else 0
        lines = [
            f"{APP} {VERSION}", f"Sistema: {sys.platform}", f"Python: {sys.version.split()[0]}",
            f"Tk: {tk.TkVersion}", f"Steam roots: {len(steam)}",
            *[f"  - {p}" for p in steam],
            f"Giochi rilevati: {len(self.games)}", f"Giochi aggiunti manualmente: {len(self.custom_games)}",
            f"Mod registrate: {len(self.mods)}", f"File nei backup originali: {backup_files}",
            f"File mod disattivati: {disabled_files}", f"Cartella dati: {DATA}",
            "", "Nota: il test controlla l'ambiente locale; non certifica la compatibilità dei trainer o delle mod con ogni gioco."
        ]
        self.diagnostics_text.configure(state="normal")
        self.diagnostics_text.delete("1.0", "end")
        self.diagnostics_text.insert("1.0", "\n".join(lines))
        self.diagnostics_text.configure(state="disabled")

    def scan_games(self):
        self.games.clear()
        for root in steam_roots():
            for lib in libraries(root):
                apps = lib / "steamapps"
                if not apps.exists(): continue
                for manifest in apps.glob("appmanifest_*.acf"):
                    try:
                        data = manifest.read_text(errors="ignore")
                        name = re.search(r'"name"\s+"([^"]+)"', data)
                        appid = re.search(r'"appid"\s+"(\d+)"', data)
                        if name and appid:
                            path = apps / "common" / name.group(1)
                            self.games[name.group(1)] = {"path": path, "appid": appid.group(1)}
                    except OSError: pass
        for item in self.custom_games:
            try:
                exe = Path(item.get("executable", "")).expanduser()
                folder = Path(item.get("path", str(exe.parent))).expanduser()
                if exe.is_file():
                    self.games[item.get("name", exe.stem)] = {"path": folder, "executable": str(exe), "appid": ""}
            except (OSError, ValueError):
                continue
        self.filter_games()
        self.game_status.config(text=f"Trovati {len(self.games)} giochi (Steam + libreria locale)." if self.games else
                                "Nessun gioco trovato. Installa Steam o aggiungi un eseguibile con AGGIUNGI GIOCO EXE.")
        if hasattr(self, "diagnostics_text"):
            self.run_diagnostics()

    def filter_games(self):
        if not hasattr(self, "game_list"): return
        self.game_list.delete(0, "end")
        q = self.game_search.get().casefold()
        for name in sorted(self.games):
            if q in name.casefold(): self.game_list.insert("end", name)

    def selected_game_name(self):
        if getattr(self, "active_game_name", None):
            return self.active_game_name
        sel = self.game_list.curselection()
        return self.game_list.get(sel[0]) if sel else None

    def selected_game(self):
        name = self.selected_game_name()
        return self.games.get(name, {}).get("path") if name else None

    def open_game_detail(self):
        name = self.selected_game_name()
        if not name:
            return messagebox.showinfo(APP, "Seleziona prima un gioco.")
        if getattr(self, "game_detail_window", None) is not None:
            try:
                if self.game_detail_window.winfo_exists():
                    self.game_detail_window.destroy()
            except tk.TclError:
                pass
        self.active_game_name = name
        win = tk.Toplevel(self)
        self.game_detail_window = win
        win.title(f"{APP}  •  {name}")
        win.geometry("1060x740")
        win.minsize(820, 580)
        win.configure(bg="#090b16")
        header = ttk.Frame(win, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text=name, font=("Segoe UI", 22, "bold")).pack(anchor="w")
        info = self.games.get(name, {})
        source = "Steam" if info.get("appid") else "Gioco locale aggiunto"
        ttk.Label(header, text=f"{source}  •  {info.get('path', '')}", wraplength=980).pack(anchor="w", pady=(4, 8))
        actions = ttk.Frame(header); actions.pack(anchor="w", pady=4)
        ttk.Button(actions, text="▶ AVVIA GIOCO", command=self.launch_selected_game).pack(side="left")
        ttk.Button(actions, text="APRI CARTELLA", command=self.open_game).pack(side="left", padx=8)
        ttk.Button(actions, text="PAGINA STEAM", command=self.search_selected_game).pack(side="left")
        pages = ttk.Notebook(win)
        pages.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        overview = ttk.Frame(pages, padding=16)
        mods_page = ttk.Frame(pages, padding=14)
        cheats_page = ttk.Frame(pages, padding=14)
        pages.add(overview, text="PANORAMICA")
        pages.add(mods_page, text="MOD")
        pages.add(cheats_page, text="CHEAT INTEGRATI")
        ttk.Label(overview, text="CENTRO DEL GIOCO", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(overview, text="Da questa scheda puoi avviare il titolo, trovare mod, importare archivi ZIP, gestire le mod installate e consultare i comandi integrati compatibili.", wraplength=940).pack(anchor="w", pady=8)
        ttk.Label(overview, text="Le mod disponibili e i cheat dipendono dal gioco e dalla sua versione. Il catalogo online apre le pagine di ricerca ufficiali/community; il download automatico diretto non è ancora disponibile.", wraplength=940).pack(anchor="w", pady=8)
        ttk.Label(mods_page, text=f"MOD PER {name.upper()}", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(mods_page, text="Cerca mod online oppure importa un archivio ZIP scaricato da una fonte affidabile. Le mod installate qui sono filtrate per questo gioco.", wraplength=940).pack(anchor="w", pady=(3, 8))
        links = ttk.Frame(mods_page); links.pack(fill="x", pady=4)
        from urllib.parse import quote_plus
        q = quote_plus(name)
        ttk.Button(links, text="CERCA MOD SU NEXUS", command=lambda: webbrowser.open("https://www.nexusmods.com/search/?gsearch="+q)).pack(side="left")
        workshop_url = "https://steamcommunity.com/workshop/browse/?appid="+str(info.get("appid")) if info.get("appid") else "https://steamcommunity.com/workshop/"
        ttk.Button(links, text="STEAM WORKSHOP", command=lambda: webbrowser.open(workshop_url)).pack(side="left", padx=8)
        ttk.Button(links, text="IMPORTA MOD ZIP", command=self.install_zip).pack(side="left")
        self.mod_tree = ttk.Treeview(mods_page, columns=("name", "state", "count"), show="headings", height=12)
        for col, label, width in [("name","Mod installata",440),("state","Stato",130),("count","File",90)]:
            self.mod_tree.heading(col, text=label); self.mod_tree.column(col, width=width, anchor="w")
        self.mod_tree.pack(fill="both", expand=True, pady=8)
        mod_actions = ttk.Frame(mods_page); mod_actions.pack(fill="x")
        ttk.Button(mod_actions, text="ACCENDI / SPEGNI", command=self.toggle_mod).pack(side="left")
        ttk.Button(mod_actions, text="APRI CARTELLA MOD", command=self.open_selected_mod).pack(side="left", padx=8)
        ttk.Button(mod_actions, text="DISINSTALLA", command=self.uninstall_mod).pack(side="left")
        self.refresh_mods()
        ttk.Label(cheats_page, text="COMANDI DISPONIBILI PER QUESTO GIOCO", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(cheats_page, text="I comandi sono consultabili e copiabili; l'app non modifica la memoria del gioco. Utilizzo previsto: single-player/offline.", wraplength=940).pack(anchor="w", pady=(3, 8))
        self._main_cheat_widgets = (getattr(self, "builtin_cheat_tree", None), getattr(self, "cheat_game", None), getattr(self, "cheat_search", None), getattr(self, "cheat_detail", None))
        self.cheat_game = tk.StringVar(value=self._cheat_profile_for_game(name))
        self.cheat_search = tk.StringVar()
        cheat_row = ttk.Frame(cheats_page); cheat_row.pack(fill="x")
        ttk.Entry(cheat_row, textvariable=self.cheat_search).pack(side="left", fill="x", expand=True)
        self.cheat_search.trace_add("write", lambda *_: self.refresh_builtin_cheats())
        self.builtin_cheat_tree = ttk.Treeview(cheats_page, columns=("command","description","support"), show="headings")
        for col, label, width in [("command","Comando",300),("description","Effetto",440),("support","Gioco",170)]:
            self.builtin_cheat_tree.heading(col, text=label); self.builtin_cheat_tree.column(col, width=width, anchor="w")
        self.builtin_cheat_tree.pack(fill="both", expand=True, pady=8)
        self.builtin_cheat_tree.bind("<<TreeviewSelect>>", self.show_builtin_cheat)
        self.cheat_detail = tk.StringVar(value="Seleziona un comando.")
        ttk.Label(cheats_page, textvariable=self.cheat_detail, wraplength=940).pack(anchor="w")
        ttk.Button(cheats_page, text="COPIA COMANDO", command=self.copy_builtin_cheat).pack(anchor="w", pady=6)
        self.refresh_builtin_cheats()
        def close_detail():
            self.active_game_name = None
            self.game_detail_window = None
            self.mod_tree = None
            if getattr(self, "_main_cheat_widgets", None):
                self.builtin_cheat_tree, self.cheat_game, self.cheat_search, self.cheat_detail = self._main_cheat_widgets
                self._main_cheat_widgets = None
            win.destroy()
        win.protocol("WM_DELETE_WINDOW", close_detail)

    def _cheat_profile_for_game(self, name):
        key = re.sub(r"[^a-z0-9]+", "", name.casefold())
        profiles = {
            "Minecraft Java": ("minecraftjava", "minecraft"),
            "Minecraft Bedrock": ("minecraftbedrock",),
            "Skyrim Special Edition": ("skyrimspecialedition", "skyrim"),
            "Fallout 4": ("fallout4",),
        }
        for profile, aliases in profiles.items():
            if any(alias in key for alias in aliases):
                return profile
        return "Nessun profilo integrato"

    def search_selected_game(self):
        name = self.selected_game_name()
        if not name: return messagebox.showinfo(APP, "Seleziona prima un gioco.")
        appid = self.games[name].get("appid")
        if not appid:
            webbrowser.open("https://store.steampowered.com/search/?term=" + name.replace(" ", "+"))
            return messagebox.showinfo(APP, f"{name} è un gioco aggiunto manualmente; ho aperto la ricerca Steam.")
        self.clipboard_clear(); self.clipboard_append(appid)
        webbrowser.open("https://store.steampowered.com/app/" + appid + "/")
        messagebox.showinfo(APP, f"AppID {appid} copiato. Ho aperto la pagina Steam di {name}.")

    def open_path(self, path):
        if not path or not Path(path).exists(): return messagebox.showwarning(APP, "Percorso non trovato.")
        try:
            p = str(path)
            if sys.platform == "win32": os.startfile(p)
            elif sys.platform == "darwin": subprocess.Popen(["open", p])
            else: subprocess.Popen(["xdg-open", p])
        except Exception as e: messagebox.showerror(APP, str(e))

    def open_game(self): self.open_path(self.selected_game())

    def refresh_mods(self):
        if not getattr(self, "mod_tree", None): return
        try:
            if not self.mod_tree.winfo_exists(): return
        except tk.TclError:
            return
        for item_id in self.mod_tree.get_children(): self.mod_tree.delete(item_id)
        active_path = self.selected_game()
        for mid, item in self.mods.items():
            if active_path and item.get("game_path"):
                try:
                    if Path(item.get("game_path")).resolve() != Path(active_path).resolve():
                        continue
                except OSError:
                    continue
            elif active_path and item.get("game") != Path(active_path).name:
                continue
            state = "ATTIVA" if item.get("active", True) else "SPENTA"
            values = (item.get("name",mid), state, len(item.get("files",[])))
            self.mod_tree.insert("", "end", iid=mid, values=values)

    def _remove_empty_parents(self, path, stop):
        current = Path(path).parent
        stop = Path(stop).resolve()
        while current != stop and stop in current.parents:
            try: current.rmdir()
            except OSError: break
            current = current.parent

    def install_zip(self):
        game = self.selected_game()
        if not game: return messagebox.showinfo(APP, "Seleziona prima un gioco nella scheda GIOCHI.")
        archive = filedialog.askopenfilename(filetypes=[("Archivio ZIP", "*.zip")])
        if not archive: return
        root = Path(game).resolve()
        installed, moved_originals = [], []
        mid = None
        try:
            with zipfile.ZipFile(archive) as z:
                entries = [i for i in z.infolist() if not i.is_dir()]
                if not entries: raise ValueError("Archivio vuoto.")
                if sum(i.file_size for i in entries) > MAX_ZIP_BYTES:
                    raise ValueError("Archivio troppo grande (limite 500 MB).")
                normalized = []
                seen = set()
                for info in entries:
                    raw = info.filename.replace("\\", "/")
                    parts = raw.split("/")
                    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw) or any(p in ("", ".", "..") for p in parts):
                        raise ValueError(f"Percorso ZIP non valido: {info.filename}")
                    rel = Path(*parts)
                    key = str(rel).casefold()
                    if key in seen: raise ValueError(f"File duplicato nell'archivio: {info.filename}")
                    seen.add(key)
                    mode = (info.external_attr >> 16) & 0xFFFF
                    if stat.S_ISLNK(mode): raise ValueError("L'archivio contiene un collegamento simbolico non consentito.")
                    target = (root / rel).resolve()
                    if target == root or root not in target.parents: raise ValueError("Percorso ZIP fuori dalla cartella del gioco.")
                    normalized.append((info, rel, target))
                mid = re.sub(r"[^a-zA-Z0-9_-]+", "-", Path(archive).stem).strip("-")[:48] or "mod"
                base, n = mid, 2
                while mid in self.mods: mid = f"{base}-{n}"; n += 1
                backup_root = DATA / "backups" / mid / "originals"
                # Preserve files that the mod replaces so DISINSTALLA can restore them.
                for _info, rel, target in normalized:
                    if target.exists():
                        if not target.is_file(): raise FileExistsError(f"La destinazione non è un file: {rel}")
                        backup = backup_root / rel
                        backup.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(target), str(backup))
                        moved_originals.append((target, backup))
                for info, rel, target in normalized:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(info) as src, target.open("xb") as dst:
                        shutil.copyfileobj(src, dst)
                    installed.append(target)
            self.mods[mid] = {
                "name": Path(archive).stem, "game": root.name, "game_path": str(root),
                "files": [str(p) for p in installed], "active": True, "disabled_files": [],
                "originals": [{"original": str(a), "backup": str(b)} for a,b in moved_originals]
            }
            save_manifest(self.mods); self.refresh_mods()
            messagebox.showinfo(APP, f"Mod installata: {len(installed)} file. I file originali sostituiti sono stati salvati.")
        except Exception as e:
            for path in reversed(installed):
                try: path.unlink(missing_ok=True)
                except OSError: pass
            for original, backup in reversed(moved_originals):
                try:
                    original.parent.mkdir(parents=True, exist_ok=True)
                    if backup.exists(): shutil.move(str(backup), str(original))
                except OSError: pass
            messagebox.showerror(APP, f"Installazione non completata: {e}")

    def selected_mod_id(self):
        sel = self.mod_tree.selection()
        return sel[0] if sel else None

    def open_selected_mod(self):
        mid = self.selected_mod_id()
        if mid:
            files = self.mods[mid].get("files", [])
            if files: self.open_path(Path(files[0]).parent)

    def toggle_mod(self):
        mid = self.selected_mod_id()
        if not mid: return messagebox.showinfo(APP, "Seleziona una mod.")
        item = self.mods[mid]
        if item.get("active", True):
            files = [Path(p) for p in item.get("files", [])]
            missing = [str(p) for p in files if not p.is_file()]
            if missing:
                return messagebox.showerror(APP, "Impossibile spegnere: alcuni file della mod non si trovano più nel gioco. Nessuna modifica eseguita.")
            backup_dir = DATA / "disabled" / mid
            moved = []
            try:
                for index, src in enumerate(files):
                    rel = Path(str(index) + ".modfile")
                    dest = backup_dir / rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(src), str(dest))
                    moved.append((src, dest))
                item["disabled_files"] = [{"original": str(a), "backup": str(b)} for a,b in moved]
                item["active"] = False
                save_manifest(self.mods); self.refresh_mods()
                messagebox.showinfo(APP, "Mod spenta. I file sono conservati nel backup.")
            except Exception as e:
                for src, dest in reversed(moved):
                    try: src.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(dest), str(src))
                    except OSError: pass
                messagebox.showerror(APP, f"Spegnimento non completato: {e}")
        else:
            pairs = item.get("disabled_files", [])
            if len(pairs) != len(item.get("files", [])):
                return messagebox.showerror(APP, "Backup incompleto: riattivazione annullata per evitare perdita di file.")
            conflicts = [p["original"] for p in pairs if Path(p["original"]).exists()]
            missing = [p["backup"] for p in pairs if not Path(p["backup"]).is_file()]
            if conflicts or missing:
                return messagebox.showerror(APP, "Riattivazione bloccata: destinazioni occupate o backup mancanti. Nessun file sovrascritto.")
            restored = []
            try:
                for pair in pairs:
                    src, dest = Path(pair["backup"]), Path(pair["original"])
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(src), str(dest)); restored.append((src, dest))
                item["active"] = True; item["disabled_files"] = []
                save_manifest(self.mods); self.refresh_mods()
                messagebox.showinfo(APP, "Mod riaccesa.")
            except Exception as e:
                for src, dest in reversed(restored):
                    try: src.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(dest), str(src))
                    except OSError: pass
                messagebox.showerror(APP, f"Riattivazione non completata: {e}")

    def uninstall_mod(self):
        mid = self.selected_mod_id()
        if not mid: return messagebox.showinfo(APP, "Seleziona una mod.")
        item = self.mods[mid]
        if not messagebox.askyesno(APP, f"Disinstallare '{item.get('name',mid)}'? I file originali salvati verranno ripristinati."):
            return
        files = [Path(p) for p in item.get("files", [])]
        disabled = [Path(p.get("backup", "")) for p in item.get("disabled_files", [])]
        originals = item.get("originals", [])
        # Validate all restoration targets before changing anything.
        for pair in originals:
            original, backup = Path(pair["original"]), Path(pair["backup"])
            if not backup.is_file():
                return messagebox.showerror(APP, f"Backup originale mancante: {backup}. La mod resta registrata.")
            if original.exists() and item.get("active", True):
                return messagebox.showerror(APP, f"Destinazione occupata: {original}. Sposta il file prima di ripristinare.")
        removed, restored = [], []
        try:
            to_remove = files if item.get("active", True) else disabled
            for path in to_remove:
                if path.exists():
                    path.unlink(); removed.append(path)
            for pair in originals:
                original, backup = Path(pair["original"]), Path(pair["backup"])
                original.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(backup), str(original)); restored.append((backup, original))
            del self.mods[mid]
            save_manifest(self.mods); self.refresh_mods()
            messagebox.showinfo(APP, "Mod disinstallata e file originali ripristinati.")
        except Exception as e:
            for backup, original in reversed(restored):
                try: backup.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(original), str(backup))
                except OSError: pass
            # Restore removed mod files only when their source is available in the disabled backup.
            messagebox.showerror(APP, f"Disinstallazione non completata: {e}. Controlla i backup in {DATA}.")

    def filter_tools(self):
        if not hasattr(self, "tool_tree"): return
        for item in self.tool_tree.get_children(): self.tool_tree.delete(item)
        q = self.tool_search.get().casefold()
        self.filtered_tools = [t for t in TOOLS if q in " ".join(t[:3]).casefold() or q in t[4].casefold()]
        for idx, (name, kind, cost, url, desc) in enumerate(self.filtered_tools):
            self.tool_tree.insert("", "end", iid=f"tool{idx}", text=name, values=(kind,cost,desc), tags=(url,))

    def open_selected_tool(self):
        sel = self.tool_tree.selection()
        if not sel: return messagebox.showinfo(APP, "Seleziona un tool.")
        url = self.tool_tree.item(sel[0], "tags")
        if url: webbrowser.open(url[0])

    def open_selected_cheat(self, _event=None):
        sel = self.cheat_tree.selection()
        if not sel: return messagebox.showinfo(APP, "Seleziona un'app cheat.")
        url = self.cheat_tree.item(sel[0], "tags")
        if url: webbrowser.open(url[0])

    def refresh_lua(self):
        if not hasattr(self, "lua_list"): return
        self.lua_list.delete(0, "end")
        folder = DATA / "lua"
        if folder.exists():
            for path in sorted(folder.glob("*.lua")): self.lua_list.insert("end", path.name)

    def import_lua(self):
        path = filedialog.askopenfilename(filetypes=[("Script Lua", "*.lua")])
        if not path: return
        dest = DATA / "lua"; dest.mkdir(parents=True, exist_ok=True)
        target = dest / Path(path).name
        if target.exists(): return messagebox.showwarning(APP, "Esiste già uno script con questo nome.")
        shutil.copy2(path, target); self.refresh_lua()
        messagebox.showinfo(APP, "Script conservato nella libreria Lua. Non viene eseguito automaticamente.")

if __name__ == "__main__":
    App().mainloop()
