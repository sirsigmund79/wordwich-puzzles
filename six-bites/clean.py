"""Every board a player can see in a Six Bites puzzle, checked for words we never want spelled.
The board depends only on which words are found, so the 64 subsets cover every state."""
from datetime import date
from itertools import combinations
BAD = set("FUCK SHIT CUNT COCK DICK TWAT SLUT FAG FAGS NIGGA NIGGER KIKE SPIC CHINK DYKE WHORE RAPE RAPED RAPES PENIS CUM JIZZ PORN TITS WANK".split())

def simulate(p, level, found):
    cols = []
    for c, col in enumerate(p['cols']):
        q = [t for t in p['queue'][c] if not (len(t) > 2 and t[2] < p['cut'][level])]
        live = list(col)
        # repeatedly remove finished tiles and refill until stable
        while True:
            gone = [t for t in live if t[1] and all(w in found for w, _ in t[1])]
            if not gone: break
            live = [t for t in live if t not in gone]
            while len(live) < len(col) and q: live.append(q.pop(0))
        cols.append(live)
    return cols

def bad_words(p, level):
    words = p['words']; hits = set()
    for k in range(6):
        for found in combinations(range(6), k):
            cols = simulate(p, level, set(found))
            L = {(c, r): t[0] for c, col in enumerate(cols) for r, t in enumerate(col)}
            def dfs(cell, s, seen):
                if s in BAD and not any(s in w for w in words): hits.add(s)
                if len(s) >= 6 or not any(b.startswith(s) for b in BAD): return
                c, r = cell
                for dc in (-1, 0, 1):
                    for dr in (-1, 0, 1):
                        n = (c + dc, r + dr)
                        if n in L and n not in seen: dfs(n, s + L[n], seen | {n})
            for cell in L: dfs(cell, L[cell], {cell})
    return hits

def level_for(d):  # Mon..Sun -> 0..6
    return date.fromisoformat(d).weekday()
