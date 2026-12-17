# Cheat Universa Mod

Gestore desktop esterno per organizzare mod e pacchetti cheat in cartelle di gioco supportate da un mod loader.

## Funzioni della prima versione
- Selezione separata delle cartelle di gioco per mod e pacchetti cheat.
- Importazione di pacchetti come cartelle.
- Interruttori ON/OFF: attivano o disattivano un pacchetto rinominando la sua cartella con il suffisso `.disabled`.
- Categorie cheat: God Mode, Noclip, Vita infinita, One-Shot Kill, Soldi infiniti, Gemme infinite, Tempo infinito, Risorse illimitate, Auto-Detect valuta, Sblocca armi e Sblocca tutto.
- Nessun trainer universale, scansione memoria, injection o aggiramento anti-cheat.

## Requisiti
- Python 3.10 o successivo.
- Tkinter (normalmente incluso nelle installazioni standard di Python).
- Windows, Linux o macOS.

## Avvio
```bash
python app.py
```

## Come funziona davvero
1. Avvia l'app e seleziona la cartella di destinazione che il mod loader del gioco usa per le mod.
2. Importa una cartella mod già compatibile con quel gioco e quel loader.
3. Usa ON/OFF per rinominare la cartella in `.disabled` o ripristinarne il nome.
4. Per i pacchetti cheat, seleziona la cartella specifica prevista dal plugin/mod loader e importa un pacchetto compatibile.

**Importante:** il programma non può trasformare un cheat incompatibile in uno funzionante. Le categorie sono un catalogo organizzativo: un effetto si attiva solo se il gioco e un pacchetto mod/cheat compatibile lo implementano. Non usare mod in multiplayer o con anti-cheat se non sono esplicitamente consentite. Fai un backup dei salvataggi prima di installare mod.

## Limiti
Questa è una prima versione funzionante del gestore di cartelle. Non rileva automaticamente tutti i giochi, non crea cheat dal nulla e non promette compatibilità universale. Il suffisso `.disabled` è rispettato solo dai mod loader che ignorano le cartelle con quel suffisso; in caso contrario, sposta manualmente i pacchetti disattivati fuori dalla cartella caricata dal gioco.
