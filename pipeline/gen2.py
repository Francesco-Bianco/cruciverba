import json, re, sys, time
import os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
sys.path.insert(0, HERE)
from build import *
lv, count, outf = sys.argv[1], int(sys.argv[2]), sys.argv[3]
freq = json.load(open(os.path.join(DATA, 'freq.json')))
base = set(l.strip() for l in open(os.path.join(DATA, 'parole.txt')) if l.strip())
STOP = set("consonante plurale aggettivo sostantivo suffisso sostantivato latino greco lettera inglese vocale prefisso avverbio verbo singolare femminile maschile participio".split())
clues = lexicon()
cand = {w: c for w, c in clues.items() if 4 <= len(w) <= 10 and not re.search(r"[jkwxy]", w)
        and len(c) >= 6 and not re.search(r"\d", c) and w not in STOP and (freq.get(w, 0) >= 1 or w in base and lv == "facile")}
rank = sorted(cand, key=lambda w: -freq.get(w, 0))
P = {"facile": dict(top=9000, ml=8, n=7, lo=8, hi=16, mr=7, un=10),
     "medio": dict(top=40000, ml=9, n=9, lo=12, hi=24, mr=9, un=14),
     "difficile": dict(top=40000, ml=10, n=11, lo=18, hi=25, mr=10, un=18)}[lv]
import os
if os.environ.get('PX'): P.update(json.loads(os.environ['PX']))
pool = [w for w in rank[:P["top"]] if len(w) <= P["ml"]]
used = set(); res = []
for k in range(1, count + 1):
    t = time.time(); got = None; att = 0
    while not got and time.time() - t < 420:
        lex = {w: cand[w] for w in pool if w not in used}
        S = Solver(list(lex))
        got = make_puzzle(lex, S, P["n"], P["lo"], P["hi"], P["mr"], seed=7919 * k + att * 31 + len(lv) + 100003 * int(sys.argv[4] if len(sys.argv)>4 else 0), tries=20, tl=6, minrun=4, max_unch=P["un"])
        att += 1
    if got:
        used |= set(got["words"])
        res.append({"id": lv[0] + str(k), "level": lv, "n": k, "title": lv.capitalize() + " " + str(k), "g": got["g"], "clues": got["clues"], "blacks": got["blacks"], "words": got["words"]})
        print(lv, k, "OK nere", got["blacks"], "parole", len(got["words"]), round(time.time() - t), "s", flush=True)
    else:
        print(lv, k, "NESSUNO", flush=True)
    json.dump(res, open(outf, "w"), ensure_ascii=False, indent=1)
print("FINITO", flush=True)
