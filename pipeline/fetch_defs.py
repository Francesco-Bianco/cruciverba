import json, re, sys, time, urllib.request, urllib.parse, urllib.error, os

UA = "cruciverba-personale/1.0 (uso personale, definizioni da Wikizionario CC BY-SA)"
API = "https://it.wiktionary.org/w/api.php?"
OUT = "defs.jsonl"
INFL = re.compile(r"\b(plurale di|femminile di|maschile di|participio|gerundio|imperativo|congiuntivo|condizionale|indicativo|persona (singolare|plurale)|prima persona|seconda persona|terza persona|forma flessa|forma di|variante|alterato|diminutivo|accrescitivo|superlativo|plurale|singolare|femminile|maschile|flessione|passato remoto|futuro|imperfetto|presente)\b", re.I)

def clean(s):
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\s+", " ", s).strip(" ;:,.-")
    return s

def parse(title, text):
    m = re.search(r"==\s*\{\{-it-\}\}\s*==", text)
    if not m:
        return None
    sec = text[m.end():]
    n = re.search(r"^==\s*\{\{-[a-z-]+-\}\}\s*==", sec, re.M)
    if n:
        sec = sec[:n.start()]
    defs = []
    for line in sec.splitlines():
        if not line.startswith("#") or line.startswith(("#*", "#:", "##")):
            continue
        raw = line[1:]
        if "Nodef" in raw:
            continue
        c = clean(raw)
        if len(c) < 4 or INFL.search(c):
            continue
        low = c.lower()
        stem = title[: max(4, len(title) - 2)]
        if stem in low:
            continue
        defs.append(c)
    syn = []
    sm = re.search(r"\{\{-sin-\}\}\s*(.*?)(?=\n\{\{-|\Z)", sec, re.S)
    if sm:
        syn = [clean(x) for x in re.findall(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", sm.group(1))][:6]
        syn = [x for x in syn if x and title[: max(4, len(title) - 2)] not in x.lower()]
    return {"w": title, "d": defs[:2], "s": syn}

def fetch(titles):
    q = urllib.parse.urlencode({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                                "titles": "|".join(titles), "format": "json", "formatversion": "2", "maxlag": "5"})
    req = urllib.request.Request(API + q, headers={"User-Agent": UA})
    for i in range(8):
        try:
            return json.load(urllib.request.urlopen(req, timeout=40))
        except urllib.error.HTTPError as e:
            wait = float(e.headers.get("Retry-After") or 8 * (i + 1))
            print("HTTP", e.code, "attendo", wait, flush=True)
            time.sleep(wait)
        except Exception as e:
            print("ERR", e, flush=True)
            time.sleep(5 * (i + 1))
    return None

def main():
    cand = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT):
            try:
                done.add(json.loads(l)["w"])
            except Exception:
                pass
    todo = [w for w in cand if w not in done]
    print("da fare", len(todo), flush=True)
    with open(OUT, "a") as f:
        for i in range(0, len(todo), 50):
            batch = todo[i:i + 50]
            r = fetch(batch)
            if not r:
                print("batch fallito", i, flush=True)
                continue
            got = set()
            for p in r.get("query", {}).get("pages", []):
                t = p.get("title")
                got.add(t)
                if p.get("missing"):
                    f.write(json.dumps({"w": t, "d": [], "s": [], "missing": 1}) + "\n")
                    continue
                txt = p.get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("content", "")
                res = parse(t, txt) or {"w": t, "d": [], "s": []}
                f.write(json.dumps(res, ensure_ascii=False) + "\n")
            for w in batch:
                if w not in got:
                    f.write(json.dumps({"w": w, "d": [], "s": [], "missing": 1}) + "\n")
            f.flush()
            if (i // 50) % 10 == 0:
                print("fatto", i + len(batch), "/", len(todo), flush=True)
            time.sleep(1.2)
    print("FINITO", flush=True)

if __name__ == "__main__":
    main()
