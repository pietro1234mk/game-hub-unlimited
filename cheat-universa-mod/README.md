# Cheat Universa Mod

Gestore desktop esterno per organizzare mod e pacchetti cheat in cartelle di gioco supportate da un mod loader.

## Funzioni
- Selezione separata delle cartelle di gioco per mod e pacchetti cheat.
- Importazione di pacchetti come cartelle.
- Interruttori ON/OFF per i pacchetti importati.
- Catalogo: God Mode, Noclip, Vita infinita, One-Shot Kill, Soldi infiniti, Gemme infinite, Tempo infinito, Risorse illimitate, Auto-Detect valuta, Sblocca armi e Sblocca tutto.

## Sistemi supportati e build
La pipeline GitHub Actions prepara eseguibili separati per:
- Windows 10/11 a 64 bit (x64).
- Linux a 64 bit (x86_64, runner Ubuntu 22.04).
- macOS Intel (x86_64) e Apple Silicon (arm64).

Gli eseguibili PyInstaller sono autonomi e non richiedono Python installato. Le build Linux/macOS sono specifiche per il relativo sistema operativo: non esiste un unico file eseguibile valido per tutti i sistemi. La compatibilità con versioni molto vecchie, distribuzioni Linux con librerie di sistema datate e configurazioni particolari non è garantita.

## Avvio da sorgente
- Python 3.10 o successivo.
- Tkinter.
```bash
python app.py
```

## Come funziona
1. Seleziona la cartella di destinazione usata dal mod loader del gioco.
2. Importa una cartella mod già compatibile con quel gioco e quel loader.
3. Usa ON/OFF per gestire il pacchetto.
4. Per i pacchetti cheat, seleziona la cartella specifica prevista dal plugin/mod loader e importa un pacchetto compatibile.

**Importante:** il programma non può rendere universale un cheat incompatibile. Le categorie sono un catalogo organizzativo: un effetto funziona solo se il gioco e un pacchetto compatibile lo implementano. Non usare mod in multiplayer o con anti-cheat se non sono esplicitamente consentite. Fai un backup dei salvataggi prima di installare mod.

## Limiti
Questa versione gestisce cartelle e pacchetti: non rileva automaticamente tutti i giochi, non crea cheat dal nulla e non promette compatibilità universale con ogni gioco. Il suffisso `.disabled` funziona solo con mod loader che ignorano le cartelle con quel suffisso.
