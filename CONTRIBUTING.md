# Contribuire

Grazie se vuoi migliorarlo. Poche regole, le stesse del gruppo da cui nasce:

- **Numeri ed esperienze, non opinioni.** Una modifica alla guida o a un prompt è più utile se dice cosa è cambiato nei risultati (es. «con questo filtro gli annunci fuori criterio sono scesi da 8 a 2 su 30»).
- **Niente dati personali.** Prima di aprire una pull request togli nomi, mail, telefoni, RAL personali, link alle tue candidature. Né i tuoi, né quelli di altri: un annuncio va bene, il nome della persona che l'ha pubblicato no.
- **Piccolo e verificabile.** Strumenti con sola libreria standard quando possibile, che girano sul PC di chi li usa, senza servizi esterni obbligatori.
- **Niente primedonne.** Ognuno usa il metodo che vuole; qui si condivide quello che funziona.

## Prima di aprire una pull request: una domanda

**In questa modifica c'è qualcuno riconoscibile che non ha detto sì?**

Vale per te e per gli altri. Un controllo automatico guarda le cose che hanno una forma (vedi sotto). Non vede il resto, e il resto è la parte più facile da lasciare dentro:

- un nome e un cognome, anche solo in un esempio («il recruiter Mario Rossi mi ha risposto…»);
- una storia che fa riconoscere una persona o un'azienda piccola anche senza il nome («l'unica azienda di Verona che fa…», «il mio ex responsabile»);
- il testo di una conversazione col tuo assistente, incollato così com'è: dentro c'è quasi sempre più di quello che volevi condividere;
- il tuo `STATO.md` o il tuo tracker, anche «ripuliti»: meglio riscrivere l'esempio da zero che cancellare da un file vero.

Se la risposta è «forse», riscrivi il pezzo con dati inventati e dichiarali tali. I numeri (quante candidature, quante risposte, in quanto tempo) si possono condividere senza dire chi.

Chi unisce la pull request si fa la stessa domanda, ogni volta. Se trovi un dato personale già dentro il repository, non aprire una issue pubblica: vedi [SECURITY.md](SECURITY.md).

## I controlli automatici

Su ogni pull request, e su `main` dopo ogni unione, girano due controlli. Quando trovano qualcosa dicono in che file, e il dato non lo stampano mai per intero.

- **Dati personali.** Sui file di testo guarda solo le righe che la pull request aggiunge; un foglio di calcolo o un documento (`.xlsx`, `.docx`, `.odt`) lo rilegge intero, anche nelle parti che c'erano già. Vede mail, numeri di telefono (col prefisso internazionale, o cellulari italiani), link a profili nella forma `linkedin.com/in/…`, `wa.me/…` e `facebook.com/profile.php?id=…`, codici fiscali e IBAN veri (con il carattere di controllo giusto), anche nei nomi dei file. Gli indirizzi sui domini riservati agli esempi, come `example.org`, non scattano.
- **Credenziali e tracce di lavoro**, su tutti i file di testo del repository come sono nella pull request. Vede chiavi e gettoni d'accesso di forma nota, export di conversazioni riconoscibili dal nome del file (`.jsonl`, `AAAA-MM-GG-HHMMSS-….txt`), database, indirizzi IPv4 pubblici. Considera sospette anche alcune cartelle che sui server tengono segreti (`onboarding/`, `backups/`, `releases/`, `var/`, `secrets/`): se ti serve una cartella con uno di questi nomi, chiedi prima in una issue. Chi cura il repository può dichiarare `onboarding/` e `releases/` in `.anti-leak.json` (chiave `cartelle_ammesse`); le altre no.

Diventano rossi anche se il contenuto è innocuo:

- **con un PDF nuovo.** Il controllo non sa leggerlo, e qui un PDF è spesso un curriculum: lo guarda a mano chi unisce. La guida già presente, `guida/guida.pdf`, non viene letta: una pull request che la cambia va guardata a mano.
- **con i file che non entrano mai**: `STATO.md`, il tracker delle candidature, `token.txt`, scritti con le maiuscole o le minuscole (l'elenco è in `.dati-personali.json`).

Cosa non vedono: nomi di persone, storie che fanno riconoscere qualcuno, una conversazione col tuo assistente incollata in un file qualunque, telefoni fissi senza prefisso, profili scritti in altre forme, il contenuto di PDF e immagini, i vecchi `.doc`. Un verde vuol dire «niente che abbia quella forma», non «nessun dato personale»: è un aiuto, non una garanzia, e la domanda qui sopra resta.

Una pull request che cambia `.github/` va letta con più attenzione: i controlli girano come sono scritti nella pull request stessa.

Per provare il controllo dei dati personali sul tuo PC prima di aprire la pull request (Linux o macOS, serve solo Python 3), dalla radice del tuo clone:

```
curl -sSfL https://raw.githubusercontent.com/neo1777/vps1777/ea62c6dbd3a2be3955ad49de462db8dabd4a1f96/security/check_dati_personali.py -o /tmp/check_dati_personali.py
git fetch origin main
python3 /tmp/check_dati_personali.py --base origin/main
```

Esce 0 se non trova niente, 1 se trova qualcosa da guardare, 2 se non ha potuto guardare. È lo stesso giro della pull request: legge `.dati-personali.json` da `main`, non dal tuo ramo.

## Come

1. Apri una issue per discutere idee grosse prima di scriverle.
2. Per le correzioni piccole va benissimo una pull request diretta.
3. Se condividi i tuoi numeri, aggiungili in `guida/` come sezione nuova con data e periodo, senza dati personali.

## Idee aperte

- Un comando unico per lanciare le routine con il proprio assistente, senza bot sempre accesi.
- Versione del kit per chi non è sviluppatore.
- Più fonti di annunci per settori diversi dall'IT.
- Test per `strumenti/verifica_link.py`.
