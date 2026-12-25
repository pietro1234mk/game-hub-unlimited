# GAME HUB UNLIMITED 1.0.0.0.5

Hub gratuito e open source per **Windows e Linux**. Riunisce in un'unica interfaccia una libreria di giochi Steam, un gestore mod ZIP, un catalogo di cheat app e mod manager di terze parti e una libreria Lua.

## Funzioni
- Rilevamento dei giochi installati nelle librerie Steam, filtro per nome e apertura cartella.
- Ricerca rapida del gioco selezionato tramite la sua pagina Steam e copia dell'AppID.
- Importazione di mod ZIP con controlli anti-percorso-traversal, rifiuto dei collegamenti simbolici, limite archivio di 500 MB e protezione dalla sovrascrittura.
- Gestione mod con **ACCENDI / SPEGNI**: i file installati vengono spostati in un backup locale quando la mod viene spenta e ripristinati quando viene riaccesa; DISINSTALLA rimuove solo i file registrati.
- Cheat Center e Toolbox con collegamenti ai siti ufficiali di WeMod, PLITCH, Cheat Engine, FLiNG, Cheat Happens/Aurora, GameBuff, Vortex, Mod Organizer 2, r2modman, Thunderstore, CurseForge, Steam Workshop, Nexus Mods, GameBanana, Mod DB e RetroArch.
- Ricerca nel catalogo dei tools.
- Libreria Lua locale: conserva gli script, senza eseguirli.

## Prezzi e licenze
L'app hub è gratuita. I software esterni mantengono le proprie licenze e i propri prezzi: WeMod, PLITCH e altri servizi possono essere freemium o a pagamento. GAME HUB UNLIMITED non ridistribuisce i loro programmi, non rimuove abbonamenti e non può renderli tutti gratuiti.

## Limiti e sicurezza
- Non esistono cheat universali affidabili: trainer e mod dipendono dal gioco e dalla sua versione.
- I collegamenti aprono i siti ufficiali; non scarichiamo né installiamo automaticamente programmi di terze parti.
- I cheat/trainer vanno usati solo in single-player/offline. L'app non aggira DRM, licenze, anti-cheat o protezioni multiplayer.
- Installare una mod non garantisce che il gioco la carichi: serve il supporto del gioco o il relativo mod loader.
- Prima di usare mod, chiudi il gioco e conserva un backup dei salvataggi.

## Avvio da sorgente
Richiede Python 3.10+ e Tkinter:
```bash
python src/p13tro_tools.py
```

## Build
Crea una release GitHub con il tag `v1.0.0.0.5` per generare i pacchetti Windows e Linux tramite GitHub Actions.
