import json, re, random, sys, time
from solve import Solver, make_mask

def load_defs():
    d = {}
    for f in ("defs.jsonl", "defs_raw.jsonl", "defs_dump.jsonl"):
        try:
            for l in open(f):
                try: r = json.loads(l)
                except Exception: continue
                d[r["w"]] = r
        except FileNotFoundError:
            pass
    return d

DANGL = {"che","di","in","e","o","con","per","a","da","il","la","lo","le","i","un","una","del","della","dei","delle","al","alla","nel","nella","sul","sulla","ma","se","come","non","si","più","tra","fra"}

def clean_clue(x, w):
    x = re.split(r";|\b(?:ovvero|ossia|cioè)\b", x)[0].strip(" ,;:.-")
    if re.search(r"\b(the|of|type|alternating|feminile|forma antica)\b|ê", x, re.I): return None
    if "_" in x or "(" in x or "\"" in x: return None
    if len(x) > 62 and "," in x:
        x = x.split(",")[0].strip(" ,;:.-")
    # niente parole finali sospese
    toks = x.split()
    while toks and toks[-1].lower().strip(",.") in DANGL:
        toks.pop()
    x = " ".join(toks).strip(" ,;:.-")
    if not (4 <= len(x) <= 70): return None
    low = x.lower()
    if low.startswith(("v.", "vedi", "sigla", "abbrev", "simbolo")): return None
    if re.match(r"^(in|nel|nella|nello|nell'|nell’|negli|nei|nelle|per)\s", low) and len(x.split()) <= 6 and low != "in quale luogo": return None
    if re.search(r"suddett|sopraccitat|anzidett|\b(sing|plur|pl)\b|\bf\b", low): return None
    first = low.split()[0]
    inf = lambda s: s.endswith(("are", "ere", "ire", "arre", "urre"))
    # il verbo all'infinito come definizione solo se la parola e un infinito (e viceversa)
    if inf(first) and not inf(w): return None
    if inf(w) and not inf(first) and not first.endswith(("arsi", "ersi", "irsi")) and len(first) > 3 and first[0].islower() and first not in {"essere"} and False: return None
    # forme verbali al passato remoto nella definizione
    if re.search(r"\b\w+(ò|ì)\b", low): return None
    if re.search(r"\b(della|del|dei|delle|di)$", low): return None
    return x

def pick_clue(r):
    w = r["w"]
    outs = []
    for x in r.get("d", []):
        c = clean_clue(x, w)
        if c: outs.append(c)
    if outs:
        short = [x for x in outs if len(x) <= 55]
        c = (short or outs)[0]
        return c[0].upper() + c[1:]
    inf = lambda s: s.endswith(("are", "ere", "ire", "arre", "urre"))
    syn = [s for s in r.get("s", []) if s and " " not in s and s.lower() != w and s.lower()[:4] != w[:4]
           and inf(s.lower()) == inf(w) and not re.search(r"(ò|ì)$", s)]
    if len(syn) >= 2:
        return (syn[0] + ", " + syn[1]).capitalize()
    return None

BAN = set('''culo seno peto sita triac puah afar ligia ligi resi voto osso serpe nido piccola sugosa salita sena clade cedo ordo rigo gratis faceva becero estrez balta lift tell vosco emesso solvibile navicella sgorbi mapo latteo botte roba filo fate sene mora riarso nord elce belt cima mole mano usata negò nego ette paro flap fini guru gate stoa ella spleen puri dalton chiloton ostia pinto pino pero mazza oggi tiene resto velo scorta bomba matto organello adire dose dura dove vili seme semi ione etre electron tulla tomo lava pere gaio arrapare stupro pappa vaio telare nano arabo boia vero vento fata miei glie sgasata some stia ponte alla chic avente tarsi punti arsi sbarra bere dopa bela avio cose coso iato cupa face euro cross golpe flagrante tolo giaco gargia dica torma neosemia biodo corion renaiolo mure strip lode eone aedo seco edilizio pago giaco ozio tersi conserva ginger vilmente tester duvet avellinese tumidi luteo ambo esecra lame leva stile latta arra mala tropo alea fetal spot miss tacet falsariga omaso rende ansa pass patio martire diversivo trofeo ognii ogni idem saio ancora bure nota tana aria ormai ente versato buco pura vitello casa eroe anno seme pene arpia trap orlo altare como
tvtb amen idol colcos elisci pelo hora coil cogli naos amento acri ratio troia ienide modo stress eros lord esse raid cool boom
fumo cani esso note casi miele star sorella cicisbeo iato pure pica atride soro'''.split())

def lexicon():
    defs = load_defs()
    clues = {}
    for w, r in defs.items():
        if not re.fullmatch(r"[a-z]{3,11}", w): continue
        c = pick_clue(r)
        if c and w not in BAN: clues[w] = c
    return clues

def numbering(grid):
    n = len(grid); m = len(grid[0])
    num = {}; k = 0
    for r in range(n):
        for c in range(m):
            if grid[r][c] == "#": continue
            sh = (c == 0 or grid[r][c-1] == "#") and c + 1 < m and grid[r][c+1] != "#"
            sv = (r == 0 or grid[r-1][c] == "#") and r + 1 < n and grid[r+1][c] != "#"
            if sh or sv:
                k += 1; num[(r, c)] = k
    return num

def make_puzzle(clues, S, n, lo, hi, maxrun, seed, tries=60, tl=10, minrun=3, max_unch=99):
    rng = random.Random(seed)
    for a in range(tries):
        g, b = make_mask(n, lo, hi, maxrun, rng, minrun, max_unch)
        if not g: continue
        r = S.solve(g, n, rng, node_limit=60000, time_limit=tl)
        if r:
            grid, placed = r
            num = numbering(grid)
            cl = {}
            for (d, rr, cc, L), w in placed:
                cl[str(num[(rr, cc)]) + d] = clues[w]
            words = sorted(w for _, w in placed)
            return {"g": [x.upper() for x in grid], "clues": cl, "blacks": b, "words": words}
    return None

if __name__ == "__main__":
    clues = lexicon()
    print("parole con definizione usabile:", len(clues))
    from collections import Counter
    print(sorted(Counter(len(w) for w in clues).items()))
