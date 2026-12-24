# P13TRO1234 TOOLS

Applicazione gratuita e open source per **Windows e Linux**. Prima versione pubblicata del progetto: libreria Steam, importazione prudente di mod ZIP e raccolta di script Lua.

## Funzioni disponibili
- Rilevamento dei giochi installati nelle librerie Steam standard.
- Apertura della cartella del gioco selezionato.
- Importazione di mod ZIP nella cartella del gioco.
- Controllo dei percorsi ZIP e rifiuto dell'installazione se esistono file in conflitto.
- Elenco delle mod gestite e rimozione dei soli file registrati dall'app.
- Libreria locale per script Lua.

## Limiti
La compatibilità delle mod dipende dal singolo gioco. Gli script Lua sono conservati localmente e non vengono eseguiti. Questa versione non offre cheat universali, non sblocca giochi/DLC/licenze e non aggira DRM o protezioni delle piattaforme. La rimozione riguarda solo i file registrati dall'app.

## Avvio
Richiede Python 3.10+ con Tkinter:

```bash
python src/p13tro_tools.py
```

## Build
GitHub Actions crea pacchetti Windows e Linux quando viene pubblicato un tag `v*`. Vedi `.github/workflows/build.yml`.

## Licenza
MIT. Vedi [LICENSE](LICENSE).
