import json, sys, re
import os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
sys.path.insert(0, HERE)
import build
from build import lexicon, numbering
clues = lexicon()
out = []
for f in sys.argv[1:]:
    for p in json.load(open(f)):
        g = p["g"]; n = len(g); m = len(g[0]); num = numbering(g); cl = {}
        words = []
        for r in range(n):
            for c in range(m):
                if g[r][c] == "#": continue
                if (c == 0 or g[r][c-1] == "#") and c+1 < m and g[r][c+1] != "#":
                    L = 0
                    while c+L < m and g[r][c+L] != "#": L += 1
                    w = g[r][c:c+L].lower(); cl[str(num[(r, c)]) + "h"] = clues[w]; words.append(w)
                if (r == 0 or g[r-1][c] == "#") and r+1 < n and g[r+1][c] != "#":
                    L = 0
                    while r+L < n and g[r+L][c] != "#": L += 1
                    w = "".join(g[r+k][c] for k in range(L)).lower(); cl[str(num[(r, c)]) + "v"] = clues[w]; words.append(w)
        blacks = sum(row.count("#") for row in g)
        out.append({"id": p["id"], "level": p["level"], "n": p["n"], "title": p["title"], "g": g, "clues": cl, "blacks": blacks, "words": words})
json.dump(out, open("final.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "schemi; nere max", max(x["blacks"] for x in out))
