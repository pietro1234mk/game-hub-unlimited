# Game Hub Unlimited

App desktop Electron per Windows, macOS e Linux.

## Funzioni presenti
- Ricerca live nel catalogo Steam tramite endpoint pubblico del negozio.
- Preferiti salvati localmente sul dispositivo.
- Collegamenti a Steam, Nexus Mods, CurseForge e Steam Workshop.
- Apertura dei link nel browser predefinito.
- Interfaccia in italiano.

## Avvio in sviluppo
Installa Node.js LTS, poi nella cartella del progetto:
```bash
npm install
npm start
```

## Creare i pacchetti
Esegui il build sul sistema operativo di destinazione:
```bash
npm run dist:win
npm run dist:mac
npm run dist:linux
```
I file creati sono nella cartella `release/`. Per macOS è consigliato creare il pacchetto su un Mac. Per pubblicare build affidabili, usa la GitHub Action inclusa.

## Pubblicazione su un sito download
1. Crea un repository GitHub e carica tutti i file del progetto.
2. Crea un tag versione, per esempio `v1.0.0`, e pubblicalo come Release.
3. La GitHub Action crea i pacchetti Windows, macOS e Linux e li allega alla Release.
4. Sul tuo sito download, aggiungi i link ai file della Release. Mantieni i nomi e gli hash dei file e pubblica anche le note di versione.

## Nota importante
Questa versione cerca giochi Steam e apre cataloghi di mod esterni. Non scarica o installa automaticamente mod di terze parti: le piattaforme hanno regole, API e procedure diverse e bisogna verificare compatibilità e sicurezza. Non include cheat per multiplayer, bypass anti-cheat o modifiche non autorizzate.
\n\n## Pubblicare gli installer con GitHub\nLeggi `README-GITHUB-RELEASE-IT.md` per caricare il progetto e ottenere gli installer tramite GitHub Actions.\n