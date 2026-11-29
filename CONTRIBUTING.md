# Contribuire

Grazie se vuoi migliorarlo. Poche regole, le stesse del gruppo da cui nasce:

- **Numeri ed esperienze, non opinioni.** Una modifica alla guida o a un prompt è più utile se dice cosa è cambiato nei risultati (es. «con questo filtro gli annunci fuori criterio sono scesi da 8 a 2 su 30»).
- **Niente dati personali.** Prima di aprire una pull request togli nomi, mail, telefoni, RAL personali, link alle tue candidature. Né i tuoi, né quelli di altri: un annuncio va bene, il nome della persona che l'ha pubblicato no.
- **Piccolo e verificabile.** Strumenti con sola libreria standard quando possibile, che girano sul PC di chi li usa, senza servizi esterni obbligatori.
- **Niente primedonne.** Ognuno usa il metodo che vuole; qui si condivide quello che funziona.

## Prima di aprire una pull request: una domanda

**In questa modifica c'è qualcuno riconoscibile che non ha detto sì?**

Vale per te e per gli altri. Mail, telefoni e link a profili saltano all'occhio; il resto è la parte più facile da lasciare dentro:

- un nome e un cognome, anche solo in un esempio («il recruiter Mario Rossi mi ha risposto…»);
- una storia che fa riconoscere una persona o un'azienda piccola anche senza il nome («l'unica azienda di Verona che fa…», «il mio ex responsabile»);
- il testo di una conversazione col tuo assistente, incollato così com'è: dentro c'è quasi sempre più di quello che volevi condividere;
- il tuo `STATO.md` o il tuo tracker, anche «ripuliti»: meglio riscrivere l'esempio da zero che cancellare da un file vero.

Se la risposta è «forse», riscrivi il pezzo con dati inventati e dichiarali tali. I numeri (quante candidature, quante risposte, in quanto tempo) si possono condividere senza dire chi.

Chi unisce la pull request si fa la stessa domanda, ogni volta. Se trovi un dato personale già dentro il repository, non aprire una issue pubblica: vedi [SECURITY.md](SECURITY.md).

## Come

1. Apri una issue per discutere idee grosse prima di scriverle.
2. Per le correzioni piccole va benissimo una pull request diretta.
3. Se condividi i tuoi numeri, aggiungili in `guida/` come sezione nuova con data e periodo, senza dati personali.

## Idee aperte

- Un comando unico per lanciare le routine con il proprio assistente, senza bot sempre accesi.
- Versione del kit per chi non è sviluppatore.
- Più fonti di annunci per settori diversi dall'IT.
- Test per `strumenti/verifica_link.py`.
