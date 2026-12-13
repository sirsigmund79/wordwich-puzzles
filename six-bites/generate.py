import random, json, sys
from functools import lru_cache
FILL='EEEEEEEAAAAARRRRIIIIIOOOOTTTTNNNNSSSSLLLLCCCUUDDDPPMMHHGGBBFYWKV'
W=H=4

def plan(words,rng,max_share=2):
    tiles=[]
    def new():
        t={'id':len(tiles),'l':None,'w':[],'res':None}; tiles.append(t); return t
    cols=[[new() for _ in range(H)] for _ in range(W)]
    init=[[t['id'] for t in col] for col in cols]
    queue=[[] for _ in range(W)]
    shares=0
    for k,w in enumerate(words):
        anchor=[t for col in cols for t in col if t['res']==k]
        path=find_path(cols,w,anchor[0] if anchor else None,rng)
        if path is None: return None
        for i,(c,r) in enumerate(path):
            t=cols[c][r]; t['l']=w[i]; t['w'].append((k,i))
        if shares<max_share and k<len(words)-1 and rng.random()<0.8:
            reserved={t['res'] for col in cols for t in col if t['res'] is not None}
            cands=[(cols[c][r],m) for i,(c,r) in enumerate(path) if len(cols[c][r]['w'])==1
                   for m in range(k+1,len(words)) if m not in reserved and w[i] in words[m]]
            if cands:
                t,m=rng.choice(cands); t['res']=m; shares+=1
        for c in range(W):
            keep=[t for t in cols[c] if not (any(kk==k for kk,_ in t['w']) and t['res'] in (None,k))]
            while len(keep)<H:
                t=new(); queue[c].append(t['id']); keep.append(t)
            cols[c]=keep
    if shares<1: return None
    return tiles,init,queue

def find_path(cols,w,anchor,rng):
    pos={(c,r):cols[c][r] for c in range(W) for r in range(H)}
    free=lambda p:pos[p]['l'] is None
    def grow(start,letters,used):
        # DFS from start placing letters (list) on free adjacent cells
        if not letters: return []
        c,r=start
        nb=[(c+dc,r+dr) for dc in (-1,0,1) for dr in (-1,0,1) if (dc or dr) and (c+dc,r+dr) in pos]
        rng.shuffle(nb)
        for p in nb:
            if p in used or not free(p): continue
            used.add(p)
            rest=grow(p,letters[1:],used)
            if rest is not None: return [p]+rest
            used.discard(p)
        return None
    for _ in range(60):
        if anchor:
            a=next(p for p,t in pos.items() if t is anchor)
            idx=[i for i,ch in enumerate(w) if ch==anchor['l']]
            i=rng.choice(idx); used={a}
            suf=grow(a,list(w[i+1:]),used)
            if suf is None: continue
            pre=grow(a,list(w[:i][::-1]),used)
            if pre is None: continue
            path=pre[::-1]+[a]+suf
        else:
            starts=[p for p in pos if free(p)]; s=rng.choice(starts); used={s}
            rest=grow(s,list(w[1:]),used)
            if rest is None: continue
            path=[s]+rest
        if len({p[0] for p in path})>=2: return path
    return None

def board(tiles,init,queue,S):
    gone=lambda t: t['w'] and all(k in S for k,_ in t['w'])
    out=[]
    for c in range(W):
        seq=[tiles[i] for i in init[c]+queue[c] if not gone(tiles[i])]
        out.append(seq[:H])
    return out

def analyse(tiles,init,queue,words):
    n=len(words); FULL=(1<<n)-1
    def setof(m): return {k for k in range(n) if m>>k&1}
    def traceable(m):
        b=board(tiles,init,queue,setof(m)); where={}
        for c,col in enumerate(b):
            for r,t in enumerate(col): where[t['id']]=(c,r)
        res=[]
        for k,w in enumerate(words):
            if m>>k&1: continue
            ids=[next(t['id'] for t in tiles if (k,i) in t['w']) for i in range(len(w))]
            if all(i in where for i in ids) and all(max(abs(where[a][0]-where[b][0]),abs(where[a][1]-where[b][1]))==1 for a,b in zip(ids,ids[1:])):
                res.append(k)
        return res,b
    @lru_cache(None)
    def good(m):
        if m==FULL: return True
        return any(good(m|1<<k) for k in traceable(m)[0])
    seen=set(); stack=[0]
    while stack:
        m=stack.pop()
        if m in seen: continue
        seen.add(m)
        if not good(m): return None
        tr,b=traceable(m)
        # no alternate spellings of any unfound word anywhere on the board
        for k,w in enumerate(words):
            if not m>>k&1 and count_paths(b,w)>(1 if k in tr else 0): return None
        for k in tr: stack.append(m|1<<k)
    start=len(traceable(0)[0])
    return {'start':start,'states':len(seen)}

def count_paths(b,w):
    grid={(c,r):t['l'] for c,col in enumerate(b) for r,t in enumerate(col)}
    tot=0
    def dfs(p,i,used):
        nonlocal tot
        if i==len(w)-1: tot+=1; return
        c,r=p
        for dc in (-1,0,1):
            for dr in (-1,0,1):
                q=(c+dc,r+dr)
                if q in grid and q not in used and grid[q]==w[i+1]:
                    used.add(q); dfs(q,i+1,used); used.discard(q)
    for p,l in grid.items():
        if l==w[0]: dfs(p,0,{p})
    return tot

def make(theme,words,rng):
    for attempt in range(20000):
        ws=words[:]; rng.shuffle(ws)
        pl=plan(ws,rng)
        if not pl: continue
        tiles,init,queue=pl
        for _ in range(8):
            for t in tiles:
                if not t['w']: t['l']=rng.choice(FILL)
            a=analyse(tiles,init,queue,ws)
            if a and 2<=a['start']<=4:
                shared=sum(1 for t in tiles if len(t['w'])>1)
                tile=lambda i:[tiles[i]['l'],[list(x) for x in tiles[i]['w']]]
                return {'theme':theme,'words':ws,'cols':[[tile(i) for i in col] for col in init],
                        'queue':[[tile(i) for i in q] for q in queue],'info':dict(a,shared=shared,attempts=attempt)}
    return None


def trim_order(tiles,init,queue,ws,rng):
    """Filler drops that can be skipped, in an order where every prefix keeps the puzzle sound."""
    filler=[i for q in queue for i in q if not tiles[i]['w']]
    rng.shuffle(filler); q=[list(x) for x in queue]; order=[]
    for i in filler:
        trial=[[x for x in col if x!=i] for col in q]
        if analyse(tiles,init,trial,ws): q=trial; order.append(i)
    return order,len(filler)

def make2(theme,words,rng):
    for attempt in range(20000):
        ws=words[:]; rng.shuffle(ws)
        pl=plan(ws,rng)
        if not pl: continue
        tiles,init,queue=pl
        for _ in range(8):
            for t in tiles:
                if not t['w']: t['l']=rng.choice(FILL)
            a=analyse(tiles,init,queue,ws)
            if a and 2<=a['start']<=4:
                order,nf=trim_order(tiles,init,queue,ws,rng)
                rank={i:k for k,i in enumerate(order)}
                # skip share per weekday, Mon..Sun: Monday skips all it safely can, Sunday none
                FR=[1.0,.85,.7,.55,.4,.2,0]
                cut=[min(len(order),round(f*nf)) for f in FR]
                def tile(i,q=False):
                    t=[tiles[i]['l'],[list(x) for x in tiles[i]['w']]]
                    if q and i in rank: t.append(rank[i])
                    return t
                return {'theme':theme,'words':ws,'cols':[[tile(i) for i in col] for col in init],
                        'queue':[[tile(i,True) for i in q] for q in queue],'cut':cut,
                        'info':dict(a,filler=nf,skippable=len(order),shared=sum(1 for t in tiles if len(t['w'])>1))}
    return None

if __name__=='__main__':
    themes=[('At the bakery',['SCONE','COOKIE','BAGEL','MUFFIN','PRETZEL','DANISH']),
     ('Weather report',['STORM','CLOUD','THUNDER','BREEZE','DRIZZLE','SLEET']),
     ('Under the sea',['CORAL','WHALE','OYSTER','SHRIMP','LOBSTER','SQUID']),
     ('Strike up the band',['PIANO','VIOLIN','GUITAR','TRUMPET','CELLO','DRUMS']),
     ('In bloom',['TULIP','DAISY','ORCHID','VIOLET','PEONY','LILAC']),
     ('Picnic basket',['GRAPES','CHEESE','NAPKIN','BLANKET','PLUMS','CIDER']),
     ('Kitchen drawer',['WHISK','LADLE','SPATULA','GRATER','TONGS','PEELER'])]
    rng=random.Random(5); out=[]
    for name,words in themes:
        p=make2(name,words,rng); print(name,p and p['info'],p and p['cut'],file=sys.stderr)
        if p: out.append(p)
    json.dump(out,open('six.json','w'))
