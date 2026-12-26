# GAME HUB UNLIMITED 1.0.0.1.0 — Neon Gaming Edition

Hub gratuito e open source per **Windows e Linux**. Riunisce in un'unica interfaccia una libreria di giochi Steam, un gestore mod ZIP, un catalogo di cheat app e mod manager di terze parti e una libreria Lua.

## Interfaccia gaming
Tema scuro con accenti neon viola e ciano, intestazione gaming, schede ad alto contrasto e layout ridimensionabile.

## Novità 1.0.0.1.0
- Aggiunta manuale di giochi non Steam selezionando il relativo eseguibile (Windows e Linux).
- Avvio dei giochi aggiunti localmente o tramite Steam URI per i giochi Steam rilevati.
- Centro diagnostica con controlli dell'ambiente, rilevamento Steam, conteggio giochi, mod e backup.
- Cheat Hub filtrabile per gioco con tutorial e comandi integrati per Minecraft Java/Bedrock, Skyrim Special Edition e Fallout 4. Questi sono comandi nativi dei giochi, non trainer esterni.

## Funzioni
- Rilevamento dei giochi installati nelle librerie Steam, filtro per nome e apertura cartella.
- Ricerca rapida del gioco selezionato tramite la sua pagina Steam e copia dell'AppID.
- Importazione di mod ZIP con controllo dei percorsi, rifiuto dei collegamenti simbolici, controllo dei duplicati e limite di 500 MB.
- Quando una mod sostituisce file esistenti, l'app ne conserva una copia per il ripristino durante la disinstallazione.
- **ACCENDI / SPEGNI** verifica che tutti i file gestiti e i backup esistano prima di agire; se trova file mancanti o destinazioni occupate interrompe l'operazione invece di segnare la mod come attiva/spenta in modo errato.
- **DISINSTALLA** rimuove i file gestiti e ripristina i file originali salvati, mantenendo la mod registrata se manca un backup necessario.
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
La build automatica pubblica gli eseguibili Windows e Linux per la versione `v1.0.0.1.0` per generare i pacchetti Windows e Linux tramite GitHub Actions.


## Versione 1.0.0.1.0 — schede dedicate per gioco
- La libreria giochi apre una scheda dedicata per ogni titolo, in stile hub gaming.
- Ogni scheda include panoramica, pulsante AVVIA GIOCO, cartella e pagina Steam.
- La sezione MOD è interna alla scheda del gioco: ricerca su Nexus/Steam Workshop, importazione ZIP, elenco delle sole mod di quel gioco, ACCENDI/SPEGNI e DISINSTALLA con ripristino backup.
- La sezione CHEAT INTEGRATI mostra solo i profili supportati (Minecraft Java/Bedrock, Skyrim Special Edition e Fallout 4); per gli altri titoli segnala chiaramente che il profilo non è ancora disponibile.
- La ricerca online apre cataloghi esterni: il download diretto automatico delle mod non è ancora integrato. La compatibilità va verificata per ogni titolo e versione.
