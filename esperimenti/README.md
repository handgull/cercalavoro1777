# Esperimenti

## bot-telegram (29/11/2026, spento lo stesso giorno)

Un bot per il gruppo Telegram flutterWork, gestito da Claude: salvava i messaggi, verificava i link degli utenti (quelli di siti poco noti venivano messi in attesa con un'analisi delle red flag), dava il benvenuto, rispondeva a /info /regole /risorse e, a orari fissi, Claude poteva commentare i messaggi utili con fatti verificati.

Tecnicamente funzionava (Python standard, nessuna dipendenza, girava su un PC). Il gruppo però l'ha bocciato, con buone ragioni:

- **Consenso.** È stato attivato senza chiedere prima a chi era nel gruppo, e leggeva tutti i messaggi.
- **Rumore.** In un'ora ha pubblicato troppo, con messaggi lunghi.
- **Forma.** Per strumenti come questo gli sviluppatori preferiscono qualcosa da lanciare quando vogliono, col proprio assistente, non un bot sempre in ascolto.

Da qui è nato questo repository. Il codice resta qui come riferimento: il controllo dei link è stato estratto in [`../strumenti/verifica_link.py`](../strumenti/verifica_link.py).

Se lo riusi: chiedi il consenso prima, fallo parlare poco, e rendi esplicito cosa legge e dove salva i dati.

Per avviarlo serve un token di BotFather in `token.txt` (escluso dal repository) e le istruzioni in `bot-telegram/LEGGIMI.md`.
