# Cheat Universa Mod 1.0.4

Aggiornamento 1.0.4: catalogo cheat integrato nell'interfaccia e tema grafico neutro uniforme.

**Sistemi supportati:** Windows 10/11 a 64 bit e Linux a 64 bit. macOS non è supportato e non viene compilato.

Gestore desktop per installare pacchetti ZIP di mod e pacchetti specifici per il gioco.

## Funzioni
- Rilevamento delle cartelle giochi Steam nelle posizioni standard e nelle librerie aggiuntive configurate in `libraryfolders.vdf` su Windows e Linux.
- Installazione di mod da ZIP nella cartella di gioco selezionata.
- Rilevamento di una singola cartella contenitore nello ZIP, mantenendo la struttura interna dei file.
- Installazione di pacchetti mod/cheat da ZIP nella cartella scelta dall'utente.
- Backup dei file esistenti prima della sostituzione.
- Gestione ACCENDI / SPEGNI / DISINSTALLA per i pacchetti installati tramite ZIP.
- Importazione di cartelle MOD con registrazione nel gestore: i pacchetti importati possono essere accesi, spenti, verificati e disinstallati.
- Ricerca web di MOD e pacchetti per il gioco, tramite browser.
- Operazioni ACCENDI/SPEGNI con tentativo di ripristino automatico se un trasferimento si interrompe.
- Verifica dei file registrati: segnala file mancanti o conferma che i file installati/disattivati sono presenti.
- Ripristino dei file originali durante la disinstallazione.
- Catalogo descrittivo: God Mode, Noclip, Vita infinita, One-Shot Kill, Soldi infiniti, Gemme infinite, Tempo infinito, Risorse illimitate, Auto-Detect Valuta, Sblocca armi e Sblocca tutto.
- Tema ttk neutro (`clam`) per uniformare i controlli.

## Compatibilità e limiti
La verifica file controlla soltanto la presenza dei file registrati: non è un test di compatibilità funzionale. Mod e pacchetti devono essere progettati per il gioco, la sua versione e il loader usato. Il rilevamento Steam individua le cartelle comuni, ma non conosce automaticamente la destinazione corretta di ogni mod: controlla sempre il percorso scelto.

Il catalogo è descrittivo: le voci non sono trainer già attivi. Ogni effetto richiede una mod/pacchetto specifico compatibile con il gioco e la sua versione. L'app non crea cheat universali, non altera la memoria dei giochi e non aggira sistemi anti-cheat. La ricerca online apre risultati nel browser e non scarica o installa automaticamente contenuti. Non è possibile garantire che ogni mod funzioni su ogni gioco.

## Uso
1. Premi **Rileva giochi Steam** e seleziona il gioco, oppure scegli manualmente la cartella.
2. Per le mod, imposta la cartella principale del gioco o la destinazione richiesta dal mod loader.
3. Per i pacchetti, imposta la cartella richiesta dal loader specifico.
4. Premi **Installa MOD da ZIP** o **Installa pacchetto da ZIP**.
5. Usa **ACCENDI**, **SPEGNI**, **VERIFICA FILE** o **DISINSTALLA** nell'elenco.
6. Usa **Cerca MOD online** per aprire una ricerca riferita al gioco selezionato.

Fai un backup dei salvataggi prima di installare mod. Non usare mod in multiplayer o con anti-cheat se non sono esplicitamente consentite.

## Build
GitHub Actions crea due artefatti separati:
- `CheatUniversaMod-Windows-x64` per Windows 10/11 64 bit.
- `CheatUniversaMod-Linux-x64` per Linux 64 bit.

Le build sono specifiche per sistema operativo e architettura. Non è previsto un pacchetto macOS.

## Avvio da sorgente
Richiede Python 3.10+ e Tkinter:

```bash
python app.py
```
