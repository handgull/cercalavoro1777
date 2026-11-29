# -*- coding: utf-8 -*-
"""
verifica_link.py — controlla uno o più link prima di aprirli o condividerli.
Solo libreria standard di Python 3.8+. Non esegue niente, non salva file, legge al massimo 64 KB di testo.

Uso:
  python verifica_link.py https://esempio.it/annuncio [altri link...]
  python verifica_link.py --json https://esempio.it/annuncio

Cosa guarda: dominio noto o no, accorciatori, indirizzi IP, punycode, estensioni di dominio
sospette, file da scaricare, redirect verso altri domini, certificato HTTPS, età del dominio (RDAP),
titolo della pagina. Esito: ok / da_verificare / sospetto. È un aiuto, non una garanzia.
Si può usare da soli o farlo lanciare al proprio assistente AI.
"""
import json, os, re, sys, socket, ssl, ipaddress, datetime
import urllib.request, urllib.parse, urllib.error

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = {"link": json.load(open(os.path.join(BASE, "link_config.json"), encoding="utf-8"))}

def dominio_registrabile(host):
    parti = host.lower().strip(".").split(".")
    if len(parti) >= 3 and parti[-2] in ("co", "com", "org", "net", "gov", "ac", "edu"):
        return ".".join(parti[-3:])
    return ".".join(parti[-2:])

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None

def host_privato(host):
    try:
        for info in socket.getaddrinfo(host, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return True
    except Exception:
        return None
    return False

def scarica_info(url):
    """Segue i redirect a mano (max 5), legge al massimo 64 KB, non esegue nulla, non salva file."""
    opener = urllib.request.build_opener(NoRedirect)
    catena, info = [], {}
    ctx = ssl.create_default_context()
    for _ in range(6):
        host = urllib.parse.urlsplit(url).hostname or ""
        pr = host_privato(host)
        if pr is None: info["errore"] = "dominio inesistente o non risolvibile"; break
        if pr: info["errore"] = "punta a un indirizzo di rete locale"; break
        catena.append(url)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (flutterWork link check)"})
        try:
            r = opener.open(req, timeout=8)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urllib.parse.urljoin(url, e.headers["Location"]); continue
            info["stato_http"] = e.code; break
        except ssl.SSLError as e:
            info["errore"] = "certificato HTTPS non valido"; break
        except Exception as e:
            info["errore"] = "non raggiungibile (%s)" % type(e).__name__; break
        info["stato_http"] = r.status
        ct = r.headers.get("Content-Type", "")
        info["tipo"] = ct.split(";")[0]
        if "html" in ct:
            corpo = r.read(65536).decode("utf-8", "replace")
            t = re.search(r"(?is)<title[^>]*>(.*?)</title>", corpo)
            if t: info["titolo"] = re.sub(r"\s+", " ", t.group(1)).strip()[:200]
        r.close()
        break
    info["catena"] = catena
    info["finale"] = catena[-1] if catena else url
    return info

def eta_dominio(dom):
    try:
        req = urllib.request.Request("https://rdap.org/domain/" + dom, headers={"Accept": "application/rdap+json"})
        with urllib.request.urlopen(req, timeout=8) as r:
            d = json.loads(r.read().decode("utf-8"))
        for ev in d.get("events", []):
            if ev.get("eventAction") == "registration":
                nata = datetime.datetime.fromisoformat(ev["eventDate"][:10])
                return (datetime.datetime.now() - nata).days
    except Exception:
        return None
    return None

def fidato(host):
    host = (host or "").lower().strip(".")
    return any(host == f or host.endswith("." + f) for f in CFG["link"]["fidati"])

def analizza_link(url):
    a = {"url": url, "segnali": [], "esito": "da_verificare"}
    u = url if re.match(r"(?i)https?://", url) else "https://" + url
    sp = urllib.parse.urlsplit(u)
    host = (sp.hostname or "").lower()
    a["dominio"] = dominio_registrabile(host) if host else ""
    L = CFG["link"]
    if not host: a["segnali"].append("link non valido"); a["esito"] = "sospetto"; return a
    if "@" in sp.netloc: a["segnali"].append("contiene @ nell'indirizzo (trucco per mascherare il dominio)")
    try: ipaddress.ip_address(host); a["segnali"].append("indirizzo IP al posto del dominio")
    except ValueError: pass
    if "xn--" in host: a["segnali"].append("dominio con caratteri speciali (possibile imitazione)")
    if a["dominio"] in L["accorciatori"]: a["segnali"].append("link accorciato")
    tld = host.rsplit(".", 1)[-1]
    if tld in L["tld_sospetti"]: a["segnali"].append("estensione di dominio spesso usata per truffe (.%s)" % tld)
    if re.search(r"(?i)\.(%s)$" % "|".join(L["estensioni_file"]), sp.path): a["segnali"].append("porta a un file da scaricare")
    if sp.scheme == "http": a["segnali"].append("senza https")
    if a["dominio"] in L["bloccati"]: a["segnali"].append("dominio nella lista bloccati")
    if a["dominio"] in ("t.me", "telegram.me") and (sp.path.startswith("/+") or sp.path.startswith("/joinchat")):
        a["segnali"].append("invito a un altro gruppo Telegram")
    # controlli in rete (dal PC, solo testo, niente esecuzione); saltati se è già chiaramente sospetto
    if any(k in " ".join(a["segnali"]) for k in ("indirizzo IP", "file da scaricare", "@ nell", "bloccati")):
        info = {"catena": [u], "finale": u, "saltato": "link già sospetto, non contattato"}
    else:
        info = scarica_info(u)
    a["rete"] = info
    if info.get("errore"): a["segnali"].append(info["errore"])
    fin = (urllib.parse.urlsplit(info.get("finale", u)).hostname or "").lower()
    if fin and dominio_registrabile(fin) != a["dominio"]:
        a["segnali"].append("reindirizza a un altro dominio: %s" % dominio_registrabile(fin))
        a["dominio_finale"] = dominio_registrabile(fin)
    if re.search(r"(?i)\.(%s)$" % "|".join(L["estensioni_file"]), urllib.parse.urlsplit(info.get("finale", u)).path):
        a["segnali"].append("alla fine scarica un file")
    if info.get("tipo") and info["tipo"].startswith("application/") and "json" not in info["tipo"] and "xml" not in info["tipo"]:
        a["segnali"].append("la risposta è un file (%s), non una pagina" % info["tipo"])
    if not fidato(host):
        eta = eta_dominio(a.get("dominio_finale", a["dominio"]))
        a["eta_dominio_giorni"] = eta
        if eta is not None and eta < L["giorni_dominio_nuovo"]:
            a["segnali"].append("dominio registrato da soli %d giorni" % eta)
    gravi = [s for s in a["segnali"] if s != "senza https"]
    dom_ok = fidato(host) and fidato(fin or host)
    if gravi: a["esito"] = "sospetto"
    elif dom_ok and info.get("stato_http", 200) < 400: a["esito"] = "ok"
    else: a["esito"] = "da_verificare"
    return a


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); sys.exit(1)
    out = [analizza_link(u) for u in args]
    if "--json" in sys.argv:
        print(json.dumps(out, ensure_ascii=False, indent=1)); return
    for a in out:
        print("\n%s\n  esito: %s" % (a["url"], a["esito"].upper()))
        for s in a["segnali"]: print("  - " + s)
        r = a.get("rete", {})
        if r.get("titolo"): print("  titolo pagina: " + r["titolo"])
        if r.get("finale") and r["finale"] != a["url"]: print("  arriva a: " + r["finale"])
        if a.get("eta_dominio_giorni") is not None: print("  età del dominio: %d giorni" % a["eta_dominio_giorni"])

if __name__ == "__main__":
    main()
