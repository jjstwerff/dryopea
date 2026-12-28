# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0j (plans/35): streams that cut their own valleys, and what grows in a valley, on a slope and on a
ridge of the real map.  usage: streams.py <fixture folder> four file.h [sweep]"""
import sys, heapq
import numpy as np
from ridges import N, R, V, QS, noise, height, nbs, shape, line, world
def drain(h):
    """where each cell's water goes, every one down to the sea or off the map; order: receivers first"""
    n = h.shape[0]; to = {}; order = []; Q = []; seen = np.zeros_like(h, bool)
    for r in range(n):
        for c in range(n):
            if h[r, c] <= 0 or r in (0, n-1) or c in (0, n-1): heapq.heappush(Q, (h[r, c], r, c, None)); seen[r, c] = True
    while Q:
        z, r, c, p = heapq.heappop(Q); to[(r, c)] = p; order.append((r, c))
        for x, y in nbs(c, r):
            if 0 <= x < n and 0 <= y < n and not seen[y, x]: seen[y, x] = True; heapq.heappush(Q, (max(z, h[y, x]), y, x, (r, c)))
    # where a lower neighbour is already drained, take the steepest of them
    place = {k: i for i, k in enumerate(order)}
    for k in order:
        if to[k]:
            low = min(((h[y, x], y, x) for x, y in nbs(k[1], k[0]) if 0 <= x < n and 0 <= y < n and place[(y, x)] < place[k]), default=None)
            if low and low[0] < h[k]: to[k] = low[1:]
    acc = np.ones_like(h)
    for k in reversed(order):
        if to[k]: acc[to[k]] += acc[k]
    return to, order, acc
def cut(seed, power=1, rough=.3, gather=.5, wear=0, rounds=20, rise=.06, wide=22000, inland=False):
    """land lifted a little at a time, most where the mountains are, and streams that wear it down: the more
    water, the more they cut (`gather`), and slopes that slump towards their neighbours (`wear`).  Heights are then dealt out by rank, as before"""
    r, c = np.mgrid[0:N, 0:N]; x = (c + .5*(r & 1)) * R; y = r * V
    f = noise(x, y, wide, seed); base = height(np.argsort(np.argsort(f.ravel())).reshape(N, N) / (N*N))
    if inland: base = np.interp(np.argsort(np.argsort(f.ravel())).reshape(N, N) / (N*N) * 20, range(21), QS)      # all mountain, as the real map is
    lift = np.clip(base, 0, None) * (1 + rough * noise(x, y, 4000, seed + 7, 2)); h = np.where(base > 0, np.minimum(base, 40) + rough * 200 * (noise(x, y, 3500, seed + 9, 2) + 1) / 2, base)
    for _ in range(rounds):
        to, order, acc = drain(h)
        for k in order:
            if h[k] <= 0 or not to[k]: continue
            e = power * rise * acc[k] ** gather; h[k] = (h[k] + rise * lift[k] + e * max(0, h[to[k]])) / (1 + e)
        if wear:
            m = np.pad(h, 1, 'edge'); even = (np.arange(N) & 1 == 0)[:, None]; near = m[1:-1, :-2] + m[1:-1, 2:]
            for a in (0, 2): row = m[a:N+a, :]; near = near + row[:, 1:-1] + np.where(even, row[:, :-2], row[:, 2:])
            h = np.where(h > 0, h + wear * (near / 6 - h), h)
    return h, base
def dealt(h, base):
    land = h > 0; out = base.copy(); v = np.sort(base[land]); o = np.argsort(np.argsort(h[land])); out[land] = v[o]; return out
GROUPS = ((2,), (3, 4), (6,), (5,), (7, 8, 9), (1, 10)); NAMES = ('ice', 'stone', 'meadow', 'wood', 'fields', 'water')
LOW = (0, 1000, 1500, 2150, 2500, 2970)
def place(h, r, c, by=150):
    e = [k for k in nbs(c, r)]; z = h[r, c]; L = ((e[0], e[1]), (e[2], e[5]), (e[3], e[4])); at = lambda p: h[min(max(p[1], 0), h.shape[0]-1), min(max(p[0], 0), h.shape[1]-1)]
    return ([k for k in LOW if z >= k] or [0])[-1], 'valley' if any(min(at(p), at(q)) > z + by for p, q in L) else 'ridge' if any(max(at(p), at(q)) < z - by for p, q in L) else 'slope'
def table(h, o):
    v = {}
    for r in range(1, h.shape[0]-1):
        for c in range(1, h.shape[1]-1):
            if o[r, c]: v.setdefault(place(h, r, c), []).append(o[r, c])
    return {k: (len(x), [np.mean(np.isin(x, g)) for g in GROUPS]) for k, x in v.items()}
def kinds(t):
    print('the real map, named cells:' + ' ' * 16 + ' '.join(f"{n:>6s}" for n in NAMES))
    for k in sorted(t): print(f"   from {k[0]:4d} m, {k[1]:6s} {t[k][0]:4d} cells    ", ' '.join(f"{100*p:5.0f}%" for p in t[k][1]))
def picture(hs, t, out):
    from PIL import Image, ImageDraw
    COL = ((232, 240, 248), (150, 144, 138), (164, 196, 98), (70, 110, 62), (206, 196, 110), (70, 140, 190)); K = 520 // N; W = Image.new('RGB', (len(hs) * ((N+1) * K + 10), int(N * K * .866) + K), 'white'); d = ImageDraw.Draw(W)
    rng = np.random.default_rng(3)
    for i, h in enumerate(hs):
        to, order, acc = drain(h); at = lambda r, c: (i * ((N+1) * K + 10) + (c + .5 + .5*(r & 1)) * K, (r * .866 + .6) * K)
        for r in range(N):
            for c in range(N):
                x, y = at(r, c); col = (38, 78, 128)
                if h[r, c] > 0:
                    p = t[place(h, r, c)][1]; col = COL[rng.choice(6, p=np.array(p) / sum(p))]
                    e = nbs(c, r); g = lambda q: h[min(max(q[1], 0), N-1), min(max(q[0], 0), N-1)]
                    lit = min(1.35, max(.45, 1 + ((g(e[1]) - g(e[0])) + (g(e[5]) + g(e[4]) - g(e[2]) - g(e[3])) / 2) / 3200)); col = tuple(int(min(255, k * lit)) for k in col)
                d.polygon([(x, y - .58*K), (x + .5*K, y - .29*K), (x + .5*K, y + .29*K), (x, y + .58*K), (x - .5*K, y + .29*K), (x - .5*K, y - .29*K)], fill=col)
        for k in order:
            if to[k] and h[k] > 0 and acc[k] >= 6: d.line([at(*k), at(*to[k])], fill=(60, 120, 200), width=1 + int(acc[k] >= 15) + int(acc[k] >= 40))
    W.save(out, optimize=True)
if __name__ == '__main__':
    z = np.load(sys.argv[1] + '/ortler_hexes.npz', allow_pickle=False); real = z['h'].astype(float)
    t = table(real, z['osm'].astype(int)); kinds(t); print()
    line('the real map', [real]); line("the game's worlds", [np.array([float(l) for l in open(f)]).reshape(N, N) for f in sys.argv[2:6]])
    if len(sys.argv) > 6 and sys.argv[6] == 'sweep':
        jobs = [(p, .3, g, w) for g in (.2, .35, .5, .8) for p in (1, 3) for w in (0, .1)]
        for j in jobs: line('power %g rough %g gather %g wear %g' % j, [dealt(*cut(s, *j)) for s in range(1, 5)])
    else:
        W = [dealt(*cut(s)) for s in range(1, 9)]; line('streams', W); line('streams, land all mountain', [dealt(*cut(s, inland=True)) for s in range(1, 9)])
        for n, hs in (('the real map', [real]), ("the game's worlds, by its table", [np.array([float(l) for l in open(f)]).reshape(N, N) for f in sys.argv[2:6]]), ('streams', W)):
            p = [np.array(t[place(h, r, c)][1]) for h in hs for r in range(1, h.shape[0]-1) for c in range(1, h.shape[1]-1) if h[r, c] > 700]; m = np.mean([x / x.sum() for x in p], 0)
            print(f"   over 700 m, {n:32s}", ' '.join(f"{a} {100*b:.0f}%" for a, b in zip(NAMES, m)))
        if len(sys.argv) > 6: picture([real[20:60, 20:60], np.array([float(l) for l in open(sys.argv[2])]).reshape(N, N), W[0]], t, sys.argv[6])
