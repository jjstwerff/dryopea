"""The robots' places and the great trees on a world the game makes.
usage: places.py seed folder   Reads two dumps of `land_new(seed)` there: n<seed>, a line a coarse cell
(height, continent, the cell it drains to, how many drain through it), and n<seed>.f, 300 x 182 points
500 m apart (height, 0 land 1 river 2 sea 3 lake 4 sand 5 mud 6 moor).  Writes p<seed>.json here;
places_show.py draws it over a map."""
import os, sys, math, json, time
os.environ['CELLS'] = '104'
import numpy as np
import trees, puzzle, crossings
from trees import centre, tri, h01, width
W0 = sys.argv[2]
N = trees.N; NX, NY = 100, 70; H = trees.H
seed = int(sys.argv[1]); t0 = time.time()
cells = [l.split() for l in open(f'{W0}/n{seed}')]
fine = np.loadtxt(f'{W0}/n{seed}.f')[:, 1].reshape(182, 300).astype(int)
h = lambda c, r: float(cells[r*NX+c][0]) if 0 <= c < NX and r < NY else -500.0
def kind(c, r):
    if not 0 <= c < NX or r >= NY: return 2
    if h(c, r) <= 0: return 2
    x, y = centre(c, r); return fine[min(181, round(y*3)), min(299, round(x*3))]
K = {(c, r): kind(c, r) for c in range(-1, N+2) for r in range(N+2)}
def noise(x, y, size, salt):
    x /= size; y /= size; i, j = math.floor(x), math.floor(y); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v)
    g = lambda a, b: h01(seed, i+a, j+b, salt)
    return (g(0,0)*(1-u)+g(1,0)*u)*(1-v) + (g(0,1)*(1-u)+g(1,1)*u)*v
def wood(x, y): return .65*noise(x, y, 11, 71) + .35*noise(x, y, 4, 72)
land = []; woods = []
for r in range(N):
    for c in range(N):
        for k in (0, 1):
            cs = tri(c, r, k); hs = [h(*z) for z in cs]; ks = [K[z] for z in cs]; m = sum(hs)/3; lean = max(hs)-min(hs)
            wet = sum(z == 2 for z in ks); lake = sum(z == 3 for z in ks); moor = sum(z == 6 for z in ks)
            b = 0 if wet >= 2 else 5 if lake >= 2 else 7 if wet else 9 if moor >= 2 else 2 if m > 2600 else 3 if m > 1500 else 6 if lean > 260 else 8 if m < 120 else 4
            x, y = (sum(centre(*z)[a] for z in cs)/3 for a in (0, 1))
            land.append(b); woods.append(b if b in (4, 6, 8) and m < 1500 and wood(x, y) + (.08 if b == 6 else 0) > .52 else 9 if b not in (0, 5) else b)
name = f't{seed}'
def save(f, v): open(f, 'w').write('\n'.join(' '.join(map(str, v[i*2*N:(i+1)*2*N])) for i in range(N)))
save(name, land); save(name+'w', woods)
open(name+'.h', 'w').write('\n'.join(str(h(c, r)) for r in range(N) for c in range(N)))
bio, T, nb = puzzle.world(name); g = {t: round(T[t][1]/crossings.LEVEL) for t in T}
rivers = set()
for i, (_, _, to, acc) in enumerate(cells):
    to = int(to)
    if float(acc) >= crossings.RIVER and to >= 0: rivers.add(tuple(sorted(((i % NX, i // NX), (to % NX, to // NX)))))
works = puzzle.sites(T, nb, seed, 9, {8, 4}, 61, 11); mines = puzzle.sites(T, nb, seed, 26, {3, 6}, 62, 4, works)
def side(a, b): return next(sk for m, sk in nb[a] if m == b)
def lay(lines):
    R = {}
    for line in lines:
        for (a, _), (b, _) in zip(line, line[1:]):
            for t in (a, b):
                if side(a, b) not in R.setdefault(t, []): R[t].append(side(a, b))
    return R
laid = {(w, g[w]) for w in works}; rail = []; lost = 0
for m in mines:
    l = crossings.join(T, nb, g, m, laid, rivers)
    if l is None: lost += 1; continue
    rail.append(l); laid.update(l)
tunnel = {t for l in rail for t, z in l if g[t]-z > 1}; bridge = {t for l in rail for t, z in l if z-g[t] > 1}
road = []; have = {(works[0], g[works[0]])}; off = 0
for m in works[1:] + mines:
    l = crossings.join(T, nb, g, m, have, rivers)
    if l is None: off += 1; continue
    road.append(l); have.update(l)
rl = trees.lay(name, seed+100, lay(rail))[4]; ro = trees.lay(name, seed+200, lay(road))[4]
wo = trees.lay(name+'w', seed)[4]
mid = lambda t: [sum(centre(*z)[a] for z in tri(*t))/3 for a in (0, 1)]
json.dump(dict(rail=[w['line'] for w in rl], tunnel=[w['line'] for w in rl if w['tri'] in tunnel], road=[w['line'] for w in ro],
               trees=[[w['line'], width(w, len(w['line']))] for w in wo], mines=[mid(t) for t in mines], works=[mid(t) for t in works]), open(f'p{seed}.json', 'w'))
km = lambda L: sum(math.dist(a, b) for l in L for a, b in zip(l['line'], l['line'][1:]))*1.5
print(f"world {seed}: {len(works)} factories, {len(mines)} mines ({lost} not joined, {off} without a road), rail {km(rl):.0f} km, {len(tunnel)} triangles of tunnel, {len(bridge)} of high bridge, roads {km(ro):.0f} km, {len(wo)} trees; {time.time()-t0:.0f} s")
