# Cheat Universa Mod 1.0.4

Aggiornamento 1.0.4: catalogo cheat integrato nell'interfaccia e tema grafico neutro uniforme per Windows, Linux e macOS.

Gestore desktop per installare pacchetti ZIP di mod e pacchetti cheat specifici per il gioco, ispirato al flusso di installazione di GAME HUB UNLIMITED 1.0.0.0.2.

## Funzioni
- Rilevamento delle cartelle giochi Steam nelle posizioni standard e nelle librerie aggiuntive configurate in `libraryfolders.vdf` su Windows, Linux e macOS.
- Installazione di mod da ZIP nella cartella di gioco selezionata.
- Rilevamento di una singola cartella contenitore nello ZIP, mantenendo la struttura interna dei file.
- Installazione di pacchetti cheat da ZIP nella cartella plugin/cheat scelta dall'utente.
- Backup dei file esistenti prima della sostituzione.
- Gestione ACCENDI / SPEGNI / DISINSTALLA per i pacchetti installati tramite ZIP.
- Importazione di cartelle MOD con registrazione nel gestore: i pacchetti importati possono essere accesi, spenti, verificati e disinstallati.\n- Ricerca web di MOD e pacchetti cheat in base al nome del gioco, tramite browser.\n- Operazioni ACCENDI/SPEGNI con tentativo di ripristino automatico se un trasferimento si interrompe.\n- Verifica dei file registrati: segnala file mancanti o conferma che i file installati/disattivati sono presenti.
- Ripristino dei file originali durante la disinstallazione.
- Catalogo cheat integrato: God Mode, Noclip, Vita infinita, One-Shot Kill, Soldi infiniti, Gemme infinite, Tempo infinito, Risorse illimitate, Auto-Detect Valuta, Sblocca armi e Sblocca tutto.
- Tema ttk neutro (`clam`) per uniformare i controlli e ridurre differenze di colore tra Windows, Linux e macOS.

## Compatibilità
La verifica file controlla soltanto la presenza dei file registrati: non è un test di compatibilità funzionale. Le mod e i pacchetti cheat devono essere progettati per il gioco, la sua versione e il loader usato. Il rilevamento Steam individua le cartelle comuni, ma non conosce automaticamente la destinazione corretta di ogni mod: controlla sempre il percorso scelto. L'app non crea cheat universali, non altera la memoria dei giochi e non aggira sistemi anti-cheat. Il catalogo è integrato nell'interfaccia, ma le voci non sono trainer già attivi: ogni effetto richiede un pacchetto/mod specifico per il gioco e la sua versione. Non esiste un metodo affidabile per garantire che ogni mod funzioni su ogni gioco. La ricerca online apre risultati nel browser e non scarica o installa automaticamente contenuti. L'app non include trainer universali pronti e non promette effetti automatici: importa solo pacchetti compatibili e verifica che siano consentiti dal gioco.

## Uso
1. Premi **Rileva giochi Steam** e seleziona il gioco, oppure scegli manualmente la cartella.
2. Per le mod, imposta la cartella principale del gioco o la destinazione richiesta dal mod loader.
3. Per i cheat, imposta la cartella plugin/cheat richiesta dal loader specifico.
4. Premi **Installa MOD da ZIP** o **Installa pacchetto CHEAT da ZIP**.
5. Usa **ACCENDI**, **SPEGNI**, **VERIFICA FILE** o **DISINSTALLA** nell'elenco. I pacchetti ZIP e le cartelle MOD importate vengono registrati.\n6. Usa **Cerca MOD online** o **Cerca CHEAT online** per aprire una ricerca web riferita al gioco selezionato.

Fai un backup dei salvataggi prima di installare mod. Non usare mod in multiplayer o con anti-cheat se non sono esplicitamente consentite.

## Build
Il codice è progettato per Windows 10/11 x64, Linux x64, macOS Intel e Apple Silicon. GitHub Actions può creare eseguibili separati per Windows 10/11 x64, Linux x64, macOS Intel e Apple Silicon. Le build sono specifiche per sistema operativo e architettura; la compatibilità con sistemi molto vecchi non è garantita.

## Avvio da sorgente
Richiede Python 3.10+ e Tkinter:

```bash
python app.py
```
