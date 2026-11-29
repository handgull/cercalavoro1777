# Strumenti

## verifica_link.py

Controlla uno o più link prima di aprirli o condividerli: utile per annunci arrivati da canali poco noti, moduli di candidatura, link accorciati.

```
python verifica_link.py https://esempio.it/annuncio
python verifica_link.py --json https://link1 https://link2
```

Guarda: dominio noto o no (`link_config.json`, modificabile), accorciatori, indirizzi IP, punycode, estensioni di dominio spesso usate per truffe, file da scaricare, redirect verso altri domini, certificato HTTPS, età del dominio (RDAP), titolo della pagina.

Esito: `ok`, `da_verificare` o `sospetto`, con l'elenco dei segnali. Non apre la pagina in un browser, non esegue JavaScript, non salva file: legge al massimo 64 KB di testo. È un aiuto, non una garanzia.

Puoi lanciarlo tu o chiedere al tuo assistente AI di usarlo prima di aprire un link.
