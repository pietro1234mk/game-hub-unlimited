# Pubblicare gli installer con GitHub Actions (italiano)

Questa configurazione fa compilare a GitHub Actions i pacchetti per Windows, macOS e Linux.

## 1. Carica il progetto
1. Crea un repository GitHub nuovo.
2. Estrai questa cartella sul PC.
3. Carica tutti i file e le cartelle del progetto nel repository (inclusa `.github/workflows/build.yml`).
4. Fai commit sul ramo principale.

## 2. Avvia una compilazione di prova
Apri la scheda **Actions**, seleziona **Build and publish desktop installers** e premi **Run workflow**.
Al termine, apri l'esecuzione e scarica gli artifact `game-hub-windows`, `game-hub-macos` e `game-hub-linux`.
La compilazione manuale salva gli artifact, ma non crea una GitHub Release.

## 3. Crea la Release pubblica
Dopo una compilazione riuscita, crea e pubblica un tag Git chiamato `v1.0.0` sul commit che vuoi distribuire. Puoi farlo da GitHub nella pagina **Releases** scegliendo **Draft a new release**, creando il tag `v1.0.0` e pubblicando la release.
Il workflow si avvierà sul tag e alle Release allegherà automaticamente i file compilati.

## 4. Quale file scaricare su Windows
Nella Release cerca il file con estensione `.exe` e nome simile a `Game Hub Unlimited Setup ... .exe` (NSIS). L'altro eseguibile è la versione portable.

## Note
- GitHub Actions compila ogni sistema operativo sul runner corrispondente.
- La prima compilazione può richiedere alcuni minuti.
- La Release non è pubblicata finché il repository non riceve i file e non viene creato il tag.
- Non condividere password, token o codici di accesso in chat. Usa solo il login ufficiale GitHub.
