# Sicurezza e dati personali

Questo repository contiene documenti, modelli e uno strumento piccolo. La guida, il kit e lo strumento dei link non sono un servizio: non c'è niente in ascolto e niente raccoglie dati. L'esperimento del bot, in `esperimenti/`, è un'altra cosa ed è spento: se lo riusi, salva i messaggi del gruppo sul tuo PC, e i comandi da proprietario e gli avvisi vanno all'account Telegram scritto in `config.json` (`owner_username`), che oggi è quello di chi mantiene il repository. Cambialo prima di avviarlo. Ma chi lo usa si fida di quello che c'è dentro, e chi contribuisce può portare, senza volerlo, cose che non dovevano uscire.

## Che cosa conta come problema, qui

- **Un dato personale finito nel repository.** Un nome, una mail, un telefono, un profilo, una RAL, una candidatura riconoscibile: tuoi o di altri. Anche in un file vecchio, in un foglio di calcolo o in un messaggio di commit.
- **Un segreto.** Un token, una password, una chiave.
- **Un link pericoloso** nella guida, nel kit o negli annunci: una truffa, un sito che imita un altro, un file da scaricare.
- **Un difetto di `strumenti/verifica_link.py`**: un link pericoloso che dà per buono, o un modo di fargli contattare qualcosa che non dovrebbe.
- **Un prompt del kit che fa fare all'assistente una cosa che non dichiara**: mandare, cancellare o pubblicare senza chiedere.

## Come segnalarlo

**In privato**, con il modulo di GitHub: [Segnala una vulnerabilità](https://github.com/neo1777/cercalavoro1777/security/advisories/new). Lo vede solo chi mantiene il repository.

Non aprire una issue pubblica per un dato personale o per un segreto: finché non è tolto, la issue lo indicherebbe a tutti.

Scrivi dove sta (file e riga, o il link al commit) e che cosa hai visto. Non serve altro.

## Che cosa succede dopo

Chi mantiene il repository è una persona sola, nel tempo libero: risponde appena può, senza un tempo garantito.

Un dato personale o un segreto vengono tolti dalla versione corrente. Ma un repository pubblico conserva la storia, e chi lo ha già copiato tiene la sua copia: **togliere non equivale a cancellare**. Se è uscito un segreto, va cambiato subito alla fonte da chi lo possiede; se è uscito un dato tuo, dillo, e si valuta insieme se riscrivere la storia.

## Che cosa lo strumento contatta

`verifica_link.py` gira sul tuo PC. Per ogni link che controlla, dal tuo PC escono tre cose:

- **al tuo server DNS** (di solito quello del tuo fornitore di rete), il nome di ogni dominio che contatta;
- **al sito del link**, e a quelli a cui reindirizza (al massimo cinque reindirizzamenti), una richiesta che si presenta come un controllo di link: il sito vede il tuo indirizzo IP;
- **a [rdap.org](https://rdap.org)**, se il dominio non è fra quelli noti, il nome del dominio, per sapere da quanto esiste; rdap.org lo gira al registro di quel dominio.

Se il link punta a un indirizzo IP o a un file da scaricare, contiene una @, o il dominio è nella lista dei bloccati di `link_config.json`, il sito non viene contattato; rdap.org sì, se il dominio non è fra quelli noti.

Lo strumento non manda niente a chi mantiene questo repository.
