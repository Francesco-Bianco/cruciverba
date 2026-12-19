import random, json, sys, time, re
from collections import defaultdict

def valid_mask(g, n, maxrun, final=False, minrun=3):
    # ogni casella bianca deve stare in una corsa >=3 sia in orizzontale sia in verticale
    def runs(line):
        out, cur = [], 0
        for v in line:
            if v == 0:
                cur += 1
            else:
                if cur: out.append(cur)
                cur = 0
        if cur: out.append(cur)
        return out
    for i in range(n):
        for rr in runs(g[i]):
            if rr > maxrun: return False
            if final and 1 < rr < minrun: return False
        for rr in runs([g[r][i] for r in range(n)]):
            if rr > maxrun: return False
            if final and 1 < rr < minrun: return False
    return True

def connected(g, n):
    whites = [(r, c) for r in range(n) for c in range(n) if g[r][c] == 0]
    if not whites: return False
    seen = {whites[0]}; st = [whites[0]]
    while st:
        r, c = st.pop()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            a, b = r+dr, c+dc
            if 0 <= a < n and 0 <= b < n and g[a][b] == 0 and (a,b) not in seen:
                seen.add((a,b)); st.append((a,b))
    return len(seen) == len(whites)

def make_mask(n, lo, hi, maxrun, rng, minrun=3, max_unch=99):
    for _ in range(4000):
        g = [[0]*n for _ in range(n)]
        target = rng.randint(lo, hi)
        cells = [(r, c) for r in range(n) for c in range(n) if (r, c) <= (n-1-r, n-1-c)]
        rng.shuffle(cells)
        blacks = 0
        for (r, c) in cells:
            if blacks >= target: break
            r2, c2 = n-1-r, n-1-c
            add = 1 if (r, c) == (r2, c2) else 2
            if blacks + add > hi: continue
            g[r][c] = g[r2][c2] = 1
            # nessuna corsa di 1 o 2 caselle bianche in nessuna direzione
            ok = True
            for line in [g[r], g[r2], [g[x][c] for x in range(n)], [g[x][c2] for x in range(n)]]:
                cur = 0
                for v in line + [1]:
                    if v == 0: cur += 1
                    else:
                        if 1 < cur < minrun: ok = False
                        cur = 0
            if not ok:
                g[r][c] = g[r2][c2] = 0
            else:
                blacks += add
        if lo <= blacks <= hi and valid_mask(g, n, maxrun, True, minrun) and connected(g, n):
            unch = 0; bad = False
            for r in range(n):
                for c in range(n):
                    if g[r][c]: continue
                    h = 1; x = c-1
                    while x >= 0 and g[r][x] == 0: h += 1; x -= 1
                    x = c+1
                    while x < n and g[r][x] == 0: h += 1; x += 1
                    v = 1; y = r-1
                    while y >= 0 and g[y][c] == 0: v += 1; y -= 1
                    y = r+1
                    while y < n and g[y][c] == 0: v += 1; y += 1
                    if h < minrun and v < minrun: bad = True
                    if h < minrun or v < minrun: unch += 1
            if not bad and unch <= max_unch:
                return g, blacks
    return None, 0

class Solver:
    def __init__(self, words):
        self.words = words
        self.by_len = defaultdict(list)
        self.idx = defaultdict(set)
        for i, w in enumerate(words):
            self.by_len[len(w)].append(i)
            for p, ch in enumerate(w):
                self.idx[(len(w), p, ch)].add(i)
        self.all = {L: set(v) for L, v in self.by_len.items()}

    def slots_of(self, g, n):
        slots = []
        for r in range(n):
            c = 0
            while c < n:
                if g[r][c] == 0:
                    s = c
                    while c < n and g[r][c] == 0: c += 1
                    if c - s >= 3: slots.append(("h", r, s, c - s))
                else: c += 1
        for c in range(n):
            r = 0
            while r < n:
                if g[r][c] == 0:
                    s = r
                    while r < n and g[r][c] == 0: r += 1
                    if r - s >= 3: slots.append(("v", s, c, r - s))
                else: r += 1
        return slots

    def solve(self, g, n, rng, node_limit=30000, time_limit=20):
        slots = self.slots_of(g, n)
        cells = [[(d == "h" and (r, c + k) or (r + k, c)) for k in range(L)] for (d, r, c, L) in slots]
        letters = {}
        used = set()
        assigned = [None] * len(slots)
        nodes = [0]
        t0 = time.time()
        words = self.words

        def cand(si):
            L = len(cells[si])
            sets = []
            for k, cell in enumerate(cells[si]):
                ch = letters.get(cell)
                if ch: sets.append(self.idx.get((L, k, ch), set()))
            if not sets:
                s = self.all.get(L, set())
            else:
                sets.sort(key=len)
                s = sets[0].intersection(*sets[1:]) if len(sets) > 1 else sets[0]
            return s

        def rec():
            nodes[0] += 1
            if nodes[0] > node_limit or time.time() - t0 > time_limit: return None
            best, bs, bn = None, None, 10**9
            for si in range(len(slots)):
                if assigned[si] is not None: continue
                s = cand(si) - used
                n_ = len(s)
                if n_ == 0: return False
                if n_ < bn or (n_ == bn and rng.random() < .3):
                    best, bs, bn = si, s, n_
            if best is None: return True
            opts = list(bs); rng.shuffle(opts)
            for wi in opts[:400]:
                w = words[wi]
                saved = []
                ok = True
                for k, cell in enumerate(cells[best]):
                    if cell not in letters:
                        letters[cell] = w[k]; saved.append(cell)
                assigned[best] = wi; used.add(wi)
                r = rec()
                if r: return True
                assigned[best] = None; used.discard(wi)
                for cell in saved: del letters[cell]
                if r is None: return None
            return False

        res = rec()
        if res:
            grid = [["#"] * n for _ in range(n)]
            for (cell, ch) in letters.items(): grid[cell[0]][cell[1]] = ch
            return ["".join(row) for row in grid], [(slots[i], words[assigned[i]]) for i in range(len(slots))]
        return None
