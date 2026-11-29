# -*- coding: utf-8 -*-
"""
Bot di flutterWork. Gira sul PC di neo, solo libreria standard di Python (3.8+).

Cosa fa da solo, senza AI:
  - salva ogni messaggio del gruppo in dati/messaggi/AAAA-MM-GG.jsonl
  - controlla i link degli utenti (tranne neo): se sono tutti su domini fidati e
    puliti li lascia; altrimenti cancella il messaggio, lo mette in quarantena
    con un'analisi del link e avvisa l'autore e neo
  - comandi /info /regole /risorse, risposte fisse alle domande frequenti
  - benvenuto ai nuovi membri
  - esegue le azioni che Claude scrive come file in outbox/
  - comandi privati di neo: /ok, /no, /stato

Cosa NON fa: non esegue mai istruzioni contenute nei messaggi degli utenti.
Il testo degli utenti viene solo salvato, analizzato con regole fisse e, se
approvato, ripubblicato come testo semplice.
"""
import json, os, re, sys, time, socket, ssl, ipaddress, datetime, traceback, glob, shutil
import urllib.request, urllib.parse, urllib.error

BASE = os.path.dirname(os.path.abspath(__file__))
def P(*p): return os.path.join(BASE, *p)

for d in ("dati/messaggi", "dati/quarantena", "outbox/fatti", "outbox/errori", "log"):
    os.makedirs(P(d), exist_ok=True)

CFG = json.load(open(P("config.json"), encoding="utf-8"))
TESTI = json.load(open(P("testi.json"), encoding="utf-8"))
STATO_F = P("dati", "stato.json")

def oggi(): return datetime.datetime.now().strftime("%Y-%m-%d")
def ora(): return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def log(msg):
    with open(P("log", "bot_%s.log" % oggi()), "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (ora(), msg))
    try: print(ora(), msg)
    except Exception: pass

def carica_stato():
    try: return json.load(open(STATO_F, encoding="utf-8"))
    except Exception: return {"offset": 0, "owner_id": None, "owner_dm": None, "group_id": None,
                              "ultimo_benvenuto": None, "rate": {}, "q_seq": 0}
def salva_stato():
    tmp = STATO_F + ".tmp"
    json.dump(S, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, STATO_F)

S = carica_stato()

# ---------------- Telegram API ----------------
def leggi_token():
    try:
        t = open(P("token.txt"), encoding="utf-8").read().strip()
    except FileNotFoundError:
        log("ERRORE: manca token.txt (vedi LEGGIMI)."); sys.exit(1)
    if not re.fullmatch(r"\d+:[A-Za-z0-9_-]{30,}", t):
        log("ERRORE: token.txt non contiene un token valido."); sys.exit(1)
    return t

API = "https://api.telegram.org/bot%s/" % leggi_token()
ME = {}

def api(metodo, **par):
    data = json.dumps(par).encode("utf-8")
    req = urllib.request.Request(API + metodo, data=data, headers={"Content-Type": "application/json"})
    timeout = par.get("timeout", 0) + 15
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            res = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try: res = json.loads(e.read().decode("utf-8"))
        except Exception: raise RuntimeError("%s HTTP %s" % (metodo, e.code))
    if not res.get("ok"):
        raise RuntimeError("%s: %s" % (metodo, res.get("description")))
    return res["result"]

def invia(chat_id, testo, reply_to=None, silenzioso=False):
    par = {"chat_id": chat_id, "text": testo[:4000], "disable_web_page_preview": True,
           "disable_notification": silenzioso}
    if reply_to: par["reply_parameters"] = {"message_id": reply_to, "allow_sending_without_reply": True}
    return api("sendMessage", **par)

def invia_file(chat_id, nome_file, didascalia=""):
    """Invia un file dalla sola cartella condivisi/ (multipart fatto a mano, solo stdlib)."""
    base = os.path.realpath(P("condivisi"))
    f = os.path.realpath(os.path.join(base, nome_file))
    if not f.startswith(base + os.sep) or not os.path.isfile(f):
        raise ValueError("file non trovato in condivisi/: %s" % nome_file)
    confine = "----flutterWork%d" % int(time.time() * 1000)
    parti = []
    def campo(k, v):
        parti.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (confine, k, v)).encode("utf-8"))
    campo("chat_id", str(chat_id))
    if didascalia: campo("caption", didascalia[:1000])
    parti.append(("--%s\r\nContent-Disposition: form-data; name=\"document\"; filename=\"%s\"\r\nContent-Type: application/octet-stream\r\n\r\n" % (confine, os.path.basename(f))).encode("utf-8"))
    parti.append(open(f, "rb").read() + b"\r\n")
    parti.append(("--%s--\r\n" % confine).encode("utf-8"))
    req = urllib.request.Request(API + "sendDocument", data=b"".join(parti),
                                 headers={"Content-Type": "multipart/form-data; boundary=" + confine})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        res = json.loads(e.read().decode("utf-8"))
    if not res.get("ok"): raise RuntimeError("sendDocument: %s" % res.get("description"))
    return res["result"]

def avvisa_neo(testo):
    if S.get("owner_dm"):
        try: invia(S["owner_dm"], testo)
        except Exception as e: log("avviso a neo fallito: %s" % e)

# ---------------- archivio ----------------
def nome_di(u):
    if not u: return "?"
    n = (u.get("first_name") or "") + (" " + u["last_name"] if u.get("last_name") else "")
    return ("@" + u["username"]) if u.get("username") else (n.strip() or str(u.get("id")))

def archivia(m, modificato=False):
    u = m.get("from") or {}
    rec = {"id": m.get("message_id"), "data": datetime.datetime.fromtimestamp(m.get("date", 0)).strftime("%Y-%m-%d %H:%M"),
           "da": nome_di(u), "uid": u.get("id"), "neo": u.get("id") == S.get("owner_id"),
           "testo": m.get("text") or m.get("caption") or "", "link": estrai_link(m)}
    if modificato: rec["modificato"] = True
    if m.get("reply_to_message"): rec["risponde_a"] = m["reply_to_message"].get("message_id")
    if m.get("forward_origin") or m.get("forward_from") or m.get("forward_from_chat"): rec["inoltrato"] = True
    for k in ("photo", "document", "video", "voice", "audio", "sticker", "animation", "poll"):
        if k in m: rec["tipo"] = k
    if m.get("new_chat_members"): rec["entrati"] = [nome_di(x) for x in m["new_chat_members"]]
    if m.get("left_chat_member"): rec["uscito"] = nome_di(m["left_chat_member"])
    with open(P("dati", "messaggi", oggi() + ".jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

# ---------------- link ----------------
URL_RE = re.compile(r"(?i)\b((?:https?://|www\.)[^\s<>\"']+|(?:t\.me|telegram\.me)/[^\s<>\"']+)")

def estrai_link(m):
    testo = m.get("text") or m.get("caption") or ""
    ents = m.get("entities") or m.get("caption_entities") or []
    out = []
    b = testo.encode("utf-16-le")
    for e in ents:
        if e["type"] == "url":
            out.append(b[e["offset"]*2:(e["offset"]+e["length"])*2].decode("utf-16-le"))
        elif e["type"] == "text_link":
            out.append(e["url"])
    for x in URL_RE.findall(testo):
        if x not in out: out.append(x)
    # bottoni inline dei messaggi inoltrati
    for riga in (m.get("reply_markup") or {}).get("inline_keyboard", []):
        for bt in riga:
            if bt.get("url"): out.append(bt["url"])
    return [o.rstrip(").,;!?»") for o in out]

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

# ---------------- quarantena ----------------
def nuova_quarantena(m, analisi):
    S["q_seq"] = S.get("q_seq", 0) + 1
    qid = "q%d" % S["q_seq"]
    u = m.get("from") or {}
    rec = {"qid": qid, "stato": "in_attesa", "quando": ora(), "autore": nome_di(u), "uid": u.get("id"),
           "msg_id": m.get("message_id"), "testo": m.get("text") or m.get("caption") or "",
           "inoltrato": bool(m.get("forward_origin") or m.get("forward_from") or m.get("forward_from_chat")),
           "analisi": analisi}
    json.dump(rec, open(P("dati", "quarantena", qid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    salva_stato()
    return rec

def leggi_q(qid):
    f = P("dati", "quarantena", re.sub(r"[^a-z0-9]", "", qid) + ".json")
    return (json.load(open(f, encoding="utf-8")), f) if os.path.exists(f) else (None, f)

def rilascia(qid, nota=""):
    q, f = leggi_q(qid)
    if not q or q["stato"] != "in_attesa": return "quarantena %s non trovata o già chiusa" % qid
    testo = TESTI["rilascio"].format(nome=q["autore"], testo=q["testo"])
    if nota: testo += "\n\n" + TESTI["nota_bot"].format(nota=nota)
    invia(S["group_id"], testo)
    q["stato"], q["chiuso"], q["nota"] = "rilasciato", ora(), nota
    json.dump(q, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    aggiorna_da_vedere(); return "ok"

def rifiuta(qid, motivo=""):
    q, f = leggi_q(qid)
    if not q or q["stato"] != "in_attesa": return "quarantena %s non trovata o già chiusa" % qid
    invia(S["group_id"], TESTI["rifiuto"].format(nome=q["autore"], motivo=motivo or "non verificabile"))
    q["stato"], q["chiuso"], q["motivo"] = "rifiutato", ora(), motivo
    json.dump(q, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    aggiorna_da_vedere(); return "ok"

def aggiorna_da_vedere():
    """File corto che Claude legge per primo: se è vuoto, il giro finisce subito."""
    righe = []
    for f in sorted(glob.glob(P("dati", "quarantena", "q*.json")), key=lambda x: int(re.sub(r"\D", "", os.path.basename(x)) or 0)):
        q = json.load(open(f, encoding="utf-8"))
        if q["stato"] == "in_attesa":
            segn = "; ".join(sorted({s for a in q["analisi"] for s in a["segnali"]})) or "nessun segnale"
            righe.append("- %s | %s | %s | link: %s | segnali: %s" % (
                q["qid"], q["quando"], q["autore"], ", ".join(a["url"] for a in q["analisi"]), segn))
    try:
        dom = [l for l in open(P("dati", "domande.jsonl"), encoding="utf-8") if '"gestita": false' in l]
    except FileNotFoundError:
        dom = []
    testo = "# Da vedere (aggiornato %s)\n\n" % ora()
    testo += ("## Link in quarantena\n" + "\n".join(righe) + "\n\n") if righe else ""
    testo += ("## Domande al bot non gestite: %d (vedi dati/domande.jsonl)\n" % len(dom)) if dom else ""
    try:
        sp = [l for l in open(P("dati", "spunti.jsonl"), encoding="utf-8") if '"visto": false' in l]
    except FileNotFoundError:
        sp = []
    testo += ("## Spunti da valutare per un commento: %d (vedi dati/spunti.jsonl)\n" % len(sp)) if sp else ""
    if not righe and not dom and not sp: testo += "Niente da vedere.\n"
    open(P("dati", "da_vedere.md"), "w", encoding="utf-8").write(testo)

def registra_domanda(m, tipo):
    u = m.get("from") or {}
    rec = {"quando": ora(), "tipo": tipo, "da": nome_di(u), "uid": u.get("id"), "chat": m["chat"]["id"],
           "msg_id": m.get("message_id"), "testo": (m.get("text") or m.get("caption") or "")[:2000], "gestita": False}
    with open(P("dati", "domande.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    aggiorna_da_vedere()

# ---------------- gestione messaggi ----------------
def limite_ok(uid, chiave, secondi):
    k = "%s:%s" % (uid, chiave); t = time.time()
    if t - S["rate"].get(k, 0) < secondi: return False
    S["rate"][k] = t; return True

def faq(testo):
    t = testo.lower()
    for r in TESTI["faq"]:
        if any(p in t for p in r["parole"]): return r["testo"]
    return None

def gestisci_gruppo(m, modificato=False):
    u = m.get("from") or {}
    uid = u.get("id")
    testo = m.get("text") or m.get("caption") or ""
    archivia(m, modificato)
    if m.get("migrate_to_chat_id"):
        S["group_id"] = m["migrate_to_chat_id"]; salva_stato(); log("gruppo migrato a %s" % S["group_id"]); return
    if u.get("is_bot") and uid == ME.get("id"): return
    # nuovi membri
    if m.get("new_chat_members"):
        nomi = [nome_di(x) for x in m["new_chat_members"] if not x.get("is_bot")]
        for x in m["new_chat_members"]:
            if x.get("is_bot") and x.get("id") != ME.get("id"):
                avvisa_neo("Attenzione: è stato aggiunto al gruppo il bot %s." % nome_di(x))
        if nomi:
            if S.get("ultimo_benvenuto"):
                try: api("deleteMessage", chat_id=S["group_id"], message_id=S["ultimo_benvenuto"])
                except Exception: pass
            r = invia(S["group_id"], TESTI["benvenuto"].format(nome=", ".join(nomi)), silenzioso=True)
            S["ultimo_benvenuto"] = r["message_id"]; salva_stato()
            avvisa_neo("Nuovo membro: %s" % ", ".join(nomi))
        return
    is_neo = uid is not None and uid == S.get("owner_id")
    # comandi pubblici
    cmd = testo.strip().split()[0].lower().split("@")[0] if testo.startswith("/") else ""
    if cmd in ("/info", "/regole", "/risorse"):
        if limite_ok(uid, cmd, 60): invia(S["group_id"], TESTI[cmd[1:]], reply_to=m["message_id"])
        return
    # link (neo esente)
    link = estrai_link(m)
    if link and not is_neo:
        analisi = [analizza_link(l) for l in link[:5]]
        if len(link) > 5: analisi.append({"url": "(altri %d link)" % (len(link) - 5), "segnali": ["troppi link"], "esito": "sospetto"})
        if all(a["esito"] == "ok" for a in analisi):
            log("link fidati lasciati (msg %s di %s)" % (m["message_id"], nome_di(u)))
        else:
            q = nuova_quarantena(m, analisi)
            try: api("deleteMessage", chat_id=S["group_id"], message_id=m["message_id"])
            except Exception as e: log("cancellazione fallita: %s" % e)
            invia(S["group_id"], TESTI["quarantena"].format(nome=nome_di(u)), silenzioso=True)
            segn = "; ".join(sorted({s for a in analisi for s in a["segnali"]})) or "dominio non in lista fidati"
            avvisa_neo("Link in quarantena %s da %s\n%s\nSegnali: %s\n\nRispondi /ok %s oppure /no %s motivo"
                       % (q["qid"], nome_di(u), "\n".join(a["url"] for a in analisi), segn, q["qid"], q["qid"]))
            aggiorna_da_vedere()
            return
    # spunti: messaggi che potrebbero meritare un commento del bot (deciso da Claude al giro)
    sp_cfg = CFG.get("spunti", {})
    if testo and not testo.startswith("/") and (len(testo) >= sp_cfg.get("min_caratteri", 160) or
                                                any(p in testo.lower() for p in sp_cfg.get("parole", []))):
        with open(P("dati", "spunti.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"quando": ora(), "msg_id": m.get("message_id"), "da": nome_di(u), "neo": is_neo,
                                "testo": testo[:1500], "visto": False}, ensure_ascii=False) + "\n")
        aggiorna_da_vedere()
    # menzioni del bot o risposte ai suoi messaggi
    menzionato = ME.get("username") and ("@" + ME["username"].lower()) in testo.lower()
    risposta_a_bot = ((m.get("reply_to_message") or {}).get("from") or {}).get("id") == ME.get("id")
    if (menzionato or risposta_a_bot) and not is_neo:
        r = faq(testo)
        if r and limite_ok(uid, "faq", 60):
            invia(S["group_id"], r, reply_to=m["message_id"])
        registra_domanda(m, "gruppo" + ("_faq" if r else ""))

def gestisci_privato(m):
    u = m.get("from") or {}
    uid = u.get("id")
    testo = (m.get("text") or "").strip()
    if (u.get("username") or "").lower() == CFG["owner_username"].lower() and S.get("owner_id") in (None, uid):
        if S.get("owner_id") is None or S.get("owner_dm") != m["chat"]["id"]:
            S["owner_id"], S["owner_dm"] = uid, m["chat"]["id"]; salva_stato()
    if uid == S.get("owner_id"):
        parti = testo.split(maxsplit=2)
        c = parti[0].lower() if parti else ""
        if c == "/start" or c == "/aiuto":
            invia(m["chat"]["id"], TESTI["aiuto_neo"])
        elif c == "/ok" and len(parti) >= 2:
            invia(m["chat"]["id"], rilascia(parti[1], parti[2] if len(parti) > 2 else ""))
        elif c == "/no" and len(parti) >= 2:
            invia(m["chat"]["id"], rifiuta(parti[1], parti[2] if len(parti) > 2 else ""))
        elif c == "/stato":
            invia(m["chat"]["id"], open(P("dati", "da_vedere.md"), encoding="utf-8").read() if os.path.exists(P("dati", "da_vedere.md")) else "Niente da vedere.")
        else:
            registra_domanda(m, "neo_privato")
            invia(m["chat"]["id"], "Ricevuto, lo leggo al prossimo giro.")
        return
    # privati di altri utenti: risposta fissa, nessuna esecuzione
    if limite_ok(uid, "privato", 300):
        invia(m["chat"]["id"], TESTI["privato"])
    registra_domanda(m, "privato")

def gestisci_update(up):
    m = up.get("message") or up.get("edited_message")
    if up.get("my_chat_member"):
        c = up["my_chat_member"]["chat"]
        if c["type"] in ("group", "supergroup") and c["id"] != S.get("group_id"):
            log("aggiunto alla chat %s (%s)" % (c.get("title"), c["id"]))
        return
    if not m: return
    chat = m["chat"]
    if chat["type"] == "private":
        gestisci_privato(m); return
    if chat["type"] in ("group", "supergroup"):
        u = m.get("from") or {}
        testo = (m.get("text") or "").strip().lower()
        # aggancio al gruppo: solo neo, con /attiva nel gruppo
        if S.get("group_id") is None:
            if testo.startswith("/attiva") and (u.get("username") or "").lower() == CFG["owner_username"].lower():
                S["group_id"] = chat["id"]; S["owner_id"] = u["id"]; salva_stato()
                invia(chat["id"], "Bot collegato a questo gruppo.", silenzioso=True)
                log("collegato al gruppo %s (%s)" % (chat.get("title"), chat["id"]))
            return
        if chat["id"] != S["group_id"] and m.get("migrate_from_chat_id") != S["group_id"]:
            log("lascio la chat estranea %s (%s)" % (chat.get("title"), chat["id"]))
            try: api("leaveChat", chat_id=chat["id"])
            except Exception: pass
            return
        if m.get("migrate_from_chat_id") == S["group_id"]:
            S["group_id"] = chat["id"]; salva_stato()
        gestisci_gruppo(m, modificato="edited_message" in up)

# ---------------- outbox (azioni scritte da Claude) ----------------
def esegui_outbox():
    for f in sorted(glob.glob(P("outbox", "*.json"))):
        nome = os.path.basename(f)
        try:
            a = json.load(open(f, encoding="utf-8"))
            az = a.get("azione")
            g = S.get("group_id")
            if az == "invia": r = invia(g, a["testo"], a.get("reply_to"), a.get("silenzioso", False)); a["risultato"] = {"message_id": r["message_id"]}
            elif az == "dm_neo": avvisa_neo(a["testo"]); a["risultato"] = "ok"
            elif az == "rispondi_privato": invia(a["chat_id"], a["testo"]); a["risultato"] = "ok"
            elif az == "rilascia": a["risultato"] = rilascia(a["qid"], a.get("nota", ""))
            elif az == "rifiuta": a["risultato"] = rifiuta(a["qid"], a.get("motivo", ""))
            elif az == "cancella": api("deleteMessage", chat_id=g, message_id=a["message_id"]); a["risultato"] = "ok"
            elif az == "modifica": api("editMessageText", chat_id=g, message_id=a["message_id"], text=a["testo"], disable_web_page_preview=True); a["risultato"] = "ok"
            elif az == "pinna": api("pinChatMessage", chat_id=g, message_id=a["message_id"], disable_notification=a.get("silenzioso", True)); a["risultato"] = "ok"
            elif az == "spinna": api("unpinChatMessage", chat_id=g, message_id=a["message_id"]); a["risultato"] = "ok"
            elif az == "spunto_visto":
                fs = P("dati", "spunti.jsonl")
                righe = open(fs, encoding="utf-8").read().splitlines()
                righe = [l.replace('"visto": false', '"visto": true') if (a.get("tutti") or ('"msg_id": %s,' % a.get("msg_id")) in l) else l for l in righe]
                open(fs, "w", encoding="utf-8").write("\n".join(righe) + "\n")
                aggiorna_da_vedere(); a["risultato"] = "ok"
            elif az == "domanda_gestita":
                righe = open(P("dati", "domande.jsonl"), encoding="utf-8").read().splitlines()
                righe = [l.replace('"gestita": false', '"gestita": true') if ('"msg_id": %s,' % a["msg_id"]) in l else l for l in righe]
                open(P("dati", "domande.jsonl"), "w", encoding="utf-8").write("\n".join(righe) + "\n")
                aggiorna_da_vedere(); a["risultato"] = "ok"
            elif az == "invia_file": r = invia_file(g, a["file"], a.get("didascalia", "")); a["risultato"] = {"message_id": r["message_id"]}
            elif az == "riavvia":
                a["risultato"] = "riavvio"; a["eseguito"] = ora()
                json.dump(a, open(P("outbox", "fatti", nome), "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.remove(f)
                log("riavvio richiesto da outbox"); salva_stato()
                RIAVVIO[0] = True; return
            elif az == "ricarica_testi":
                global TESTI, CFG
                TESTI = json.load(open(P("testi.json"), encoding="utf-8")); CFG = json.load(open(P("config.json"), encoding="utf-8")); a["risultato"] = "ok"
            else: raise ValueError("azione sconosciuta: %s" % az)
            a["eseguito"] = ora()
            json.dump(a, open(P("outbox", "fatti", nome), "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.remove(f)
            log("outbox %s: %s" % (nome, az))
        except Exception as e:
            log("outbox %s ERRORE: %s" % (nome, e))
            try: shutil.move(f, P("outbox", "errori", nome))
            except Exception: pass
            open(P("outbox", "errori", nome + ".errore.txt"), "w", encoding="utf-8").write(str(e))

# ---------------- avvio ----------------
RIAVVIO = [False]

def main():
    lock = None
    for tentativo in range(20 if "--riavvio" in sys.argv else 1):
        try:
            lock = socket.socket(); lock.bind(("127.0.0.1", CFG.get("porta_lock", 47777))); lock.listen(1); break
        except OSError:
            lock = None; time.sleep(1)
    if lock is None:
        log("Il bot è già in esecuzione: esco."); return
    global ME
    ME = api("getMe")
    log("avviato come @%s (gruppo %s)" % (ME.get("username"), S.get("group_id")))
    aggiorna_da_vedere()
    attesa = 1
    while True:
        try:
            ups = api("getUpdates", offset=S.get("offset", 0), timeout=10,
                      allowed_updates=["message", "edited_message", "my_chat_member"])
            for up in ups:
                try: gestisci_update(up)
                except Exception: log("errore update %s:\n%s" % (up.get("update_id"), traceback.format_exc()))
                S["offset"] = up["update_id"] + 1; salva_stato()
            esegui_outbox()
            if RIAVVIO[0]:
                lock.close()
                import subprocess
                subprocess.Popen([sys.executable, os.path.abspath(__file__), "--riavvio"], cwd=BASE,
                                 creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0))
                log("nuova istanza avviata, esco"); return
            open(P("dati", "battito.txt"), "w").write(ora())
            attesa = 1
        except Exception as e:
            log("errore rete: %s (riprovo tra %ds)" % (e, attesa))
            time.sleep(attesa); attesa = min(attesa * 2, 300)

if __name__ == "__main__":
    main()
