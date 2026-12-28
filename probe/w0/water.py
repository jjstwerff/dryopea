# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0k (plans/35): water first.  Every hex gets a direction before there is a mountain, circles
are broken by sending their water to a random point further away, and the land then stands on the
divides, as high as the continents that clash push it.
usage: water.py <Ortler fixture folder> out.png coarse-world...   (each a file of `height continent` lines, 100 x 70)"""
import sys, heapq, json, os
import numpy as np
BEND, STEEP = (int(v) for v in os.environ.get('WATER', '14000 500').split())
R = 1500; V = R * 3 ** .5 / 2; NX, NY = 100, 70
def nbs(c, r):
    o = r & 1                                                       # E SE SW W NW NE, turning one way round
    return [(c+1, r), (c+o, r+1), (c+o-1, r+1), (c-1, r), (c+o-1, r-1), (c+o, r-1)]
def table(nx, ny): return [[y * nx + x if 0 <= x < nx and 0 <= y < ny else -1 for x, y in nbs(c, r)] for r in range(ny) for c in range(nx)]
def xy(nx, ny): r, c = np.mgrid[0:ny, 0:nx]; return ((c + .5 * (r & 1)) * R).ravel(), (r * V).ravel()
def noise(x, y, wide, seed, oct=3):
    out = np.zeros(len(x)); tot = 0; a = 1
    for o in range(oct):
        g = np.random.default_rng([seed, o]).random((64, 64)) * 2 - 1; u, v = x / wide + 7, y / wide + 7
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, k = u - i, v - j; f = f*f*(3-2*f); k = k*k*(3-2*k)
        at = lambda p, q: g[q % 64, p % 64]
        out += a * ((at(i, j)*(1-f) + at(i+1, j)*f)*(1-k) + (at(i, j+1)*(1-f) + at(i+1, j+1)*f)*k); tot += a; a /= 2; wide /= 2
    return out / tot

def directions(N, land, x, y, seed, bend):
    """1: a direction for every land hex.  Neighbours lean the same way (`bend`: over how many metres it
    turns), or a river would double back at every hex; nothing here knows of a mountain."""
    rng = np.random.default_rng(seed)
    a = 2 * np.pi * (noise(x, y, bend, seed + 1) * 1.6 + rng.random()) + rng.normal(0, .5, len(x))
    to = np.full(len(x), -1)
    for i in np.flatnonzero(land):
        for d in sorted(range(6), key=lambda d: abs((a[i] - d * np.pi / 3 + np.pi) % (2 * np.pi) - np.pi)):
            if N[i][d] >= 0: to[i] = N[i][d]; break
    return to
def solve(N, land, to, x, y, seed):
    """2: follow the water.  Where it meets itself again, turn it, from the hex of the circle nearest to a
    random point further away, towards that point, until it runs into water that is not its own."""
    rng = np.random.default_rng(seed + 5); done = ~land; turned = 0; circles = 0
    for s in np.flatnonzero(land):
        for _ in range(400):
            path = []; at = {}; i = s
            while not done[i] and i not in at: at[i] = len(path); path.append(i); i = to[i]
            if done[i]: done[path] = True; break
            circles += 1; ring = path[at[i]:]
            own = set(ring); todo = list(ring)                      # all that drains into the circle
            while todo:
                k = todo.pop()
                for j in N[k]:
                    if j >= 0 and land[j] and to[j] == k and j not in own: own.add(j); todo.append(j)
            far = R * (3 + 2 * len(own) ** .5)
            t = 2 * np.pi * rng.random(); gx, gy = x[i] + far * np.cos(t), y[i] + far * np.sin(t)
            k = min(ring, key=lambda k: (x[k]-gx)**2 + (y[k]-gy)**2)
            seen = {k}
            for _ in range(400):
                if not land[k]: break
                best = [j for j in N[k] if j >= 0 and j not in seen]
                if not best: break
                j = min(best, key=lambda j: ((x[j]-gx)**2 + (y[j]-gy)**2) ** .5 + R * .8 * rng.random())
                to[k] = j; turned += 1; seen.add(j)
                if j not in own: break
                k = j
        else: raise SystemExit('a circle that will not open')
    return to, circles, turned
def order_of(to, land):
    kids = [[] for _ in to]; out = [i for i in range(len(to)) if not land[i]]
    for i in np.flatnonzero(land): kids[to[i]].append(i)
    for i in out: out += kids[i]
    return out
def gathered(to, land, o):
    acc = np.ones(len(to))
    for i in reversed(o):
        if land[i]: acc[to[i]] += acc[i]
    return acc
def raise_land(N, land, to, lift, sea, gather, steep, rounds):
    """3: land stands above what its water runs to, by its lift, less where much water passes; a hex far
    over a lower neighbour is captured by it, which moves the divide.  The rest of the pattern stays."""
    took = 0
    for k in range(rounds + 1):
        o = order_of(to, land); acc = gathered(to, land, o); h = sea.copy()
        for i in o:
            if land[i]: h[i] = max(h[to[i]], 0) + lift[i] / acc[i] ** gather
        if k == rounds: break
        n = 0
        for i in np.flatnonzero(land):
            j = min((j for j in N[i] if j >= 0), key=lambda j: h[j])
            if j != to[i] and h[i] - h[j] > steep and h[j] < h[to[i]] - steep / 3:
                p = j                                               # never into its own water
                while land[p] and p != i: p = to[p]
                if p != i: to[i] = j; n += 1
        took += n
        if not n: break
    return h, acc, to, took
def downhill(h, N, land):
    """today's: the steepest way down after filling"""
    n = len(h); to = np.full(n, -1); Q = []; seen = np.zeros(n, bool)
    for i in range(n):
        if not land[i] or min(N[i]) < 0: heapq.heappush(Q, (h[i], i)); seen[i] = True
    f = h.copy(); rank = {}
    while Q:
        z, i = heapq.heappop(Q); rank[i] = len(rank); f[i] = z
        low = min((j for j in N[i] if j in rank), key=lambda j: f[j], default=-1)
        if low >= 0 and land[i] and min(N[i]) >= 0: to[i] = low
        for j in N[i]:
            if j >= 0 and not seen[j]: seen[j] = True; heapq.heappush(Q, (max(h[j], z + .01), j))
    acc = np.ones(n)
    for i in sorted(rank, key=rank.get, reverse=True):
        if to[i] >= 0: acc[to[i]] += acc[i]
    return to, acc

def outward(h, to, acc, land, x, y, nx, ny, high=700):
    """how rivers over 700 m lie to the way the whole country slopes, 12 km round: straight out, askew, along"""
    H = np.maximum(h, 0).reshape(ny, nx); out = []
    for i in np.flatnonzero(land & (h > high) & (acc >= 4) & (to >= 0)):
        r, c = divmod(i, nx)
        if not (5 <= r < ny-5 and 5 <= c < nx-5): continue
        s = np.s_[max(0, r-8):r+9, max(0, c-8):c+9]; k = (np.arange(nx*ny).reshape(ny, nx)[s]).ravel(); dx, dy = x[k]-x[i], y[k]-y[i]
        w = np.exp(-(dx*dx + dy*dy) / (2 * 6000**2)); A = np.stack([np.ones(len(k)), dx, dy], 1); g = np.linalg.solve(A.T @ (A * w[:, None]), A.T @ (w * H.ravel()[k]))[1:]
        # the river's own way: four hexes down it
        e = i
        for _ in range(4):
            if to[e] >= 0: e = to[e]
        v = np.array([x[e]-x[i], y[e]-y[i]])
        if v @ v > 0 and g @ g > 0: out.append(np.degrees(np.arccos(np.clip(-(g @ v) / np.sqrt((g @ g) * (v @ v)), -1, 1))))
    a = np.array(out); return [100 * np.mean(a < 30), 100 * np.mean((a >= 30) & (a < 60)), 100 * np.mean(a >= 60), len(a)]
def folds(h, N, land, high=1500, by=150):
    v = rr = n = 0; drop = []
    for i in np.flatnonzero(land & (h > high)):
        if min(N[i]) < 0: continue
        s = [h[j] - h[i] for j in N[i]]; n += 1; val = any(min(s[d], s[d+3]) > by for d in range(3)); v += val; rr += (not val) and any(max(s[d], s[d+3]) < -by for d in range(3)); drop.append(max(-min(s), 0))
    return [100*v/max(n, 1), 100*rr/max(n, 1), *(np.percentile(drop, (50, 99)) if drop else (0, 0))]
def line(name, rows):
    m = np.mean(rows, 0); print(f"{name:34s} straight out {m[0]:3.0f}%  askew {m[1]:3.0f}%  along {m[2]:3.0f}%  | valleys {m[4]:3.0f}% ridges {m[5]:3.0f}% | drop {m[6]:5.0f} {m[7]:5.0f} m | over 700 m {m[8]:3.0f}% of land, top {m[9]:5.0f}")
def marks(h, to, acc, land, N, x, y, nx, ny): return outward(h, to, acc, land, x, y, nx, ny) + folds(h, N, land) + [100 * np.mean(h[land] > 700), h.max()]

def clash(part, N, x, y, plan, land, seed):
    """how hard the ground was pushed: along the borders of continents that clash, young; along old seams
    inside each, worn low and broad; and a little everywhere"""
    lift = np.full(len(x), .05); old = np.zeros(len(x))
    for j in plan['joins']:
        seam = [i for i in range(len(x)) if part[i] in (j['a'], j['b']) and any(k >= 0 and part[k] in (j['a'], j['b']) and part[k] != part[i] for k in N[i])]
        if not seam or not j['rise']: continue
        d = np.min(np.hypot(x[:, None] - x[seam][None], y[:, None] - y[seam][None]), 1)
        along = .75 + .5 * noise(x, y, 40000, seed + 21, 2); wide = j['wide'] * (1 + .5 * noise(x, y, 30000, seed + 22, 2))
        lift = np.maximum(lift, j['rise'] * along * np.exp(-(d / wide) ** 2))
    rng = np.random.default_rng(seed + 31)
    for k in range(len(plan['lands'])):                              # an old seam: where two that are one now met long ago
        me = np.flatnonzero((part == k) & land)
        if len(me) < 40: continue
        p = rng.choice(me); t = np.pi * rng.random(); d = np.abs((x - x[p]) * np.sin(t) - (y - y[p]) * np.cos(t) + 9000 * noise(x, y, 35000, seed + 40 + k, 2))
        old = np.maximum(old, (part == k) * .34 * (.8 + .6 * noise(x, y, 30000, seed + 50 + k, 2)) * np.exp(-(d / 11000) ** 2))
    return np.maximum(lift, old)

def paint(hs, out):
    from PIL import Image, ImageDraw
    K = 8; W = Image.new('RGB', (2 * ((NX + 1) * K + 10), len(hs) * (int(NY * K * .866) + 14)), 'white'); d = ImageDraw.Draw(W)
    ramp = [(0, (112, 158, 92)), (200, (140, 172, 96)), (700, (176, 170, 104)), (1500, (140, 118, 88)), (2400, (150, 144, 140)), (3000, (232, 236, 242)), (9000, (255, 255, 255))]
    for n, pair in enumerate(hs):
        for m, (h, to, acc, land, N) in enumerate(pair):
            at = lambda i: (m * ((NX + 1) * K + 10) + (i % NX + .5 + .5 * (i // NX & 1)) * K, n * (int(NY * K * .866) + 14) + (i // NX * .866 + .6) * K)
            for i in range(NX * NY):
                X, Y = at(i); col = (38, 78, 128)
                if land[i]:
                    g = [h[j] if j >= 0 else h[i] for j in N[i]]; lit = min(1.4, max(.5, 1 + ((g[0] - g[3]) + (g[1] + g[2] - g[4] - g[5]) / 2) / 2600))
                    col = tuple(int(min(255, lit * np.interp(h[i], [k[0] for k in ramp], [k[1][c] for k in ramp]))) for c in range(3))
                d.polygon([(X, Y - .58*K), (X + .5*K, Y - .29*K), (X + .5*K, Y + .29*K), (X, Y + .58*K), (X - .5*K, Y + .29*K), (X - .5*K, Y - .29*K)], fill=col)
            for i in np.flatnonzero(land & (acc >= 5) & (to >= 0)): d.line([at(i), at(to[i])], fill=(40, 100, 190), width=1 + int(acc[i] >= 15) + int(acc[i] >= 50))
    W.save(out, optimize=True)

if __name__ == '__main__':
    real = np.load(sys.argv[1] + '/ortler_hexes.npz', allow_pickle=False)['h'].astype(float); ny, nx = real.shape
    N = table(nx, ny); x, y = xy(nx, ny); h = real.ravel(); land = np.ones(len(h), bool); to, acc = downhill(h, N, land); line('the real map', [marks(h, to, acc, land, N, x, y, nx, ny)])
    plan = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../../examples/world.json')); N = table(NX, NY); x, y = xy(NX, NY); rows = [[], []]; pics = []
    for s, f in enumerate(sys.argv[3:], 1):
        a = np.loadtxt(f); h, part = a[:, 0], a[:, 1].astype(int); land = h > 0; to, acc = downhill(h, N, land); rows[0].append(marks(h, to, acc, land, N, x, y, NX, NY))
        sea = np.where(land, 0, np.minimum(h, -1)); t = directions(N, land, x, y, s, BEND); t, c, n = solve(N, land, t, x, y, s)
        lift = clash(part, N, x, y, plan, land, s) * 1100 * (1 + .35 * noise(x, y, 4000, s + 60, 2)); g, ac, t, took = raise_land(N, land, t, lift, sea, .45, STEEP, 12)
        print(f'seed {s}: {c} circles opened, {n} hexes turned of {land.sum()}, {took} captured'); rows[1].append(marks(g, t, ac, land, N, x, y, NX, NY)); pics.append([(h, to, acc, land, N), (g, t, ac, land, N)])
    line("today's worlds", rows[0]); line('water first', rows[1]); paint(pics, sys.argv[2])
