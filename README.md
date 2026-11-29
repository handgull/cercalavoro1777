# cercalavoro1777

Un metodo, dei file modello e qualche strumento per cercare lavoro con un assistente AI (Claude, ma si adatta ad altri). Lo usi tu, sul tuo PC, con il tuo abbonamento, quando vuoi.

Nasce dalla ricerca di lavoro di [neo1777](https://github.com/neo1777) (agosto-novembre 2026) e dal gruppo Telegram flutterWork, dove è stato proposto di farne un progetto aperto da migliorare insieme.

## Cosa c'è

| Cartella | Contenuto |
| --- | --- |
| [`guida/`](guida/) | La guida: setup, routine, flusso di una candidatura, numeri veri, errori fatti, cosa fare nelle prime settimane dopo aver perso il lavoro. In Markdown e PDF. |
| [`kit/`](kit/) | I file modello da copiare e adattare: memoria (`STATO`), tracker Excel, prompt delle routine, paragrafo fisso, prompt per farsi intervistare. Circa un'ora per metterli in piedi. |
| [`strumenti/`](strumenti/) | `verifica_link.py`: controlla un link (annuncio, modulo, sito) prima di aprirlo o condividerlo. Solo Python standard. |
| [`dati/`](dati/) | `annunci_letti_2026.xlsx`: 587 annunci letti tra luglio e novembre 2026 (azienda, ruolo, modalità e RAL come scritte, fonte, link). Molti saranno chiusi: è un punto di partenza, non una lista aggiornata. |
| [`esperimenti/`](esperimenti/) | Il bot Telegram provato nel gruppo e poi spento. Lasciato come riferimento, con le lezioni imparate. |

## Come si parte

1. Leggi la [guida](guida/guida.md) (15 minuti).
2. Copia la cartella `kit/` sul tuo PC e segui `kit/00_LEGGIMI.md`.
3. Apri il tuo assistente AI su quella cartella e chiedigli: «Leggi STATO e il tracker, poi fammi le domande che ti servono per completare i vincoli e il paragrafo fisso».

Se non sai in che ambito cercare, parti da [`kit/08_Prompt_intervista.md`](kit/08_Prompt_intervista.md).

## Principi

- **Decidi tu.** L'assistente cerca, filtra, scrive e registra; nessun invio parte senza il tuo sì.
- **Solo fatti veri.** Nelle candidature niente esperienze dedotte o numeri non verificati.
- **Numeri prima delle opinioni.** Un registro con i canali (portali, mail a freddo, contatti) dice cosa funziona davvero.
- **Privacy.** I tuoi file restano sul tuo PC: la guida, il kit e lo strumento dei link non raccolgono niente e non mandano niente a chi mantiene il progetto. Due cose però escono, ed è giusto saperlo: ciò che dai al tuo assistente AI va al servizio che lo fornisce, con le sue regole; e `verifica_link.py` contatta i siti che controlla e, per i domini non noti, chiede da quanto esistono a un servizio pubblico ([dettagli](SECURITY.md#che-cosa-lo-strumento-contatta)). Non copiare nei tuoi testi i link e i risultati di altri (compresi quelli negli esempi).

## Contribuire

Sono benvenuti: correzioni, prompt migliori, numeri da altri percorsi, strumenti piccoli e verificabili. Vedi [CONTRIBUTING.md](CONTRIBUTING.md).

## Licenza

[MIT](LICENSE): usa, copia, modifica, anche per altri. Nessuna garanzia: è un aiuto, non una consulenza.
