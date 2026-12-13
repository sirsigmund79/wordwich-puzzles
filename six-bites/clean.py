"""Every board a player can see in a Six Bites puzzle, checked for words we never want spelled.
The board depends only on which words are found, so the 64 subsets cover every state."""
from datetime import date
from itertools import combinations
# Never on a board, however long it takes to draw one without them.
SEVERE = set("NIGGA NIGGER KIKE SPIC CHINK FAG FAGS DYKE RAPE RAPED RAPES RAPIST CUNT TWAT SLUT WHORE FUCK SHIT".split())
# Crude but harmless. Avoided while a clean board is easy to find; allowed once it isn't.
MILD = set("TITS COCK DICK PENIS CUM JIZZ PORN WANK".split())
BAD = SEVERE | MILD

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

def bad_words(p, level, blocked=BAD):
    words = p['words']; hits = set()
    for k in range(6):
        for found in combinations(range(6), k):
            cols = simulate(p, level, set(found))
            L = {(c, r): t[0] for c, col in enumerate(cols) for r, t in enumerate(col)}
            def dfs(cell, s, seen):
                if s in blocked and not any(s in w for w in words): hits.add(s)
                if len(s) >= 6 or not any(b.startswith(s) for b in blocked): return
                c, r = cell
                for dc in (-1, 0, 1):
                    for dr in (-1, 0, 1):
                        n = (c + dc, r + dr)
                        if n in L and n not in seen: dfs(n, s + L[n], seen | {n})
            for cell in L: dfs(cell, L[cell], {cell})
    return hits

def level_for(d):  # Mon..Sun -> 0..6
    return date.fromisoformat(d).weekday()
