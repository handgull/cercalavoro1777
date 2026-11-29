# Bot flutterWork (@flutterWorkAssistenteBot)

Gira su questo PC, solo Python standard (nessun pip). I dati restano in `dati/`.

## Primo avvio (una volta sola)
1. Doppio clic su `verifica_python.bat`: deve mostrare Python 3.8 o superiore.
2. Apri `token.txt` con il Blocco note, incolla il token di BotFather (solo il token, una riga) e salva.
3. Su Telegram aggiungi @flutterWorkAssistenteBot al gruppo e nominalo amministratore con: eliminare messaggi, fissare messaggi, bannare utenti, invitare. Niente "aggiungere amministratori".
4. Doppio clic su `avvia_bot_test.bat` (finestra visibile). Deve scrivere «avviato come @flutterWorkAssistenteBot».
5. Nel gruppo scrivi `/attiva` (solo il tuo account può farlo): il bot risponde «Bot collegato a questo gruppo».
6. Scrivi `/start` al bot in privato: da lì ti arrivano gli avvisi e puoi usare /ok, /no, /stato.
7. Chiudi la finestra di test e passa all'avvio automatico.

## Avvio automatico con Windows
Win+R → `shell:startup` → Invio. Nella cartella che si apre crea un collegamento a `avvia_bot.bat` (tasto destro → Nuovo → Collegamento). Da quel momento parte da solo, senza finestra. Per fermarlo: `ferma_bot.bat`.

## Cosa fa da solo
- Salva i messaggi del gruppo in `dati/messaggi/`.
- Link degli utenti (tu sei esente): domini fidati e puliti passano; gli altri vengono tolti, messi in `dati/quarantena/` con l'analisi (redirect, tipo di file, età del dominio, segnali) e ti arriva un avviso. Li rilasci tu con `/ok q1` o li rilascia Claude al suo giro.
- Benvenuto ai nuovi (cancella il benvenuto precedente per non sporcare), /info, /regole, /risorse, risposte fisse alle domande frequenti.
- Esce da qualsiasi altro gruppo in cui venga aggiunto.

## Come lavora Claude
- Legge `dati/da_vedere.md`: se dice «Niente da vedere» il giro finisce subito (pochi token).
- Agisce scrivendo file in `outbox/` (azioni: invia, invia_file [solo file dentro condivisi/], rilascia, rifiuta, cancella, modifica, pinna, spinna, dm_neo, rispondi_privato, domanda_gestita, ricarica_testi, riavvia [il bot si riavvia da solo con il codice aggiornato]). Esiti in `outbox/fatti` ed `outbox/errori`.
- I link sospetti non li apre nel browser: si basa sull'analisi del bot e, se serve, legge la pagina solo come testo.

## File
`bot.py` programma · `config.json` domini fidati e regole · `testi.json` messaggi fissi · `token.txt` segreto (non condividerlo) · `dati/battito.txt` ultimo segno di vita.
