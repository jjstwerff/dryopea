# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0k (plans/35): the ice age.  Glaciers dug the Alps' great valleys; streams only trim them.  Looks
for ice's marks in the real map, then lets ice dig in a seeded one.
usage: SIDE=80 ice.py <fixture folder> [out.png]"""
import sys
import numpy as np
import ridges, streams
from ridges import N, nbs, line
from streams import drain, cut, dealt, table, picture
def marks(name, hs):
    out = {k: {'floor': [], 'fall': [], 'wall': [], 'wide': []} for k in (8, 30, 100)}; hang = []; inside = []; flat = []
    for h in hs:
        to, order, acc = drain(h); n = h.shape[0]
        for k in order:
            if not to[k] or h[k] <= 0 or not 3 <= k[0] < n-3 or not 3 <= k[1] < n-3: continue
            near = h[k[0]-3:k[0]+4, k[1]-3:k[1]+4]
            if near.max() < 2000: continue                                                       # mountain valleys only
            b = 100 if acc[k] >= 100 else 30 if acc[k] >= 30 else 8 if acc[k] >= 8 else 0
            if b:
                o = out[b]; o['floor'].append(h[k]); o['fall'].append(max(0, h[k] - h[to[k]])); o['wall'].append(near.max() - h[k])
                o['wide'].append(1 + sum(h[y, x] < h[k] + 150 for x, y in nbs(k[1], k[0]) if (y, x) != to[k] and acc[y, x] < acc[k] / 3))
            if 4 <= acc[k] < 25 and acc[to[k]] >= 60:                                             # a side valley at its mouth
                up = [(y, x) for x, y in nbs(k[1], k[0]) if to.get((y, x)) == k]
                if up: hang.append(h[k] - h[to[k]]); inside.append(max(0, h[max(up, key=lambda q: acc[q])] - h[k]))
    if not name: return [f(o[k]) for o in out.values() for k, f in (('fall', np.mean), ('wall', np.median), ('wide', np.mean))] + [np.median(hang)]
    m = lambda a: np.median(a) if len(a) else float('nan')
    print(f"{name:26s}" + '  '.join(f"{m(o['floor']):5.0f} {np.mean(o['fall']) if o['fall'] else float('nan'):4.0f} {m(o['wall']):5.0f} {np.mean(o['wide']) if o['wide'] else float('nan'):4.1f}" for o in out.values()) + f"   {m(hang):5.0f} {m(inside):5.0f}  ({len(hang)})")
def glacier(h, snow=2200, dig=5, wide=.2, rounds=14, sink=60):
    """ice gathers on land over `snow` metres, melts under it, and digs by how much of it passes, on flat land
    as on steep.  A great glacier takes the cells beside it along; it may dig `sink` below its way out: a lake"""
    h = h.copy(); most = 0
    for _ in range(rounds):
        to, order, _ = drain(h); ice = np.where(h > 0, np.clip((h - snow) / 600, -.35, 1), 0)
        for k in reversed(order):
            ice[k] = max(0, ice[k])
            if to[k]: ice[to[k]] += ice[k]
        most = np.maximum(most, ice)
        for k in order:
            if not to[k] or h[k] <= 0 or ice[k] < 2: continue
            low = max(5, h[to[k]] - sink); h[k] = max(min(low, h[k]), h[k] - dig * ice[k] ** .5)
            if ice[k] >= 12:
                pull = wide * min(1, ice[k] / 60) / 3
                for x, y in nbs(k[1], k[0]):
                    if 0 <= x < h.shape[1] and 0 <= y < h.shape[0] and h[y, x] > h[k] and ice[y, x] < ice[k]: h[y, x] -= pull * (h[y, x] - h[k])
    return h, most
def score(hs, want):
    """how far off the real map, over every mark and shape: 0 is the same, 0.3 is off by a third or so"""
    return float(np.mean(np.abs(np.log(np.maximum(1e-3, measures(hs)) / want))))
def measures(hs):
    d = np.concatenate([ridges.drops(h, h > 700)[0] for h in hs])
    return np.array(marks('', hs) + list(np.mean([ridges.shape(h) for h in hs], 0)[:2]) + [100 * np.mean([ridges.clump(h) for h in hs])] + list(np.percentile(d, (10, 50, 90, 99))))
if __name__ == '__main__':
    z = np.load(sys.argv[1] + '/ortler_hexes.npz', allow_pickle=False); real = z['h'].astype(float)
    print("                          valleys gathering 8 to 30 cells   30 to 100                 over 100                   a side valley's mouth\n                          floor fall wall wide        (m; fall a cell; wall above it within 3 cells; cells wide)      drops  falls above it")
    marks('the real map', [real])
    want = measures([real]); S = [cut(s, 2.5, .3, .5, wide=44000) for s in range(11, 17)]; W = [dealt(*w) for w in S]; I = [glacier(w) for w in W]; G = [dealt(g, w) for (g, _), w in zip(I, W)]
    wide = [glacier(w, wide=.7, snow=1500) for w in W]; L = [dealt(g, w) for (g, _), w in zip(wide, W)]
    for n, hs in (('streams only', W), ('streams, then ice', G), ('ice lower and wider', L)): marks(n, hs)
    print(); line('the real map', [real])
    for n, hs in (('streams only', W), ('streams, then ice', G), ('ice lower and wider', L)): line(n, hs); print(f"      off the real map by {score(hs, want):.2f}")
    # between the cells: across a great valley of the real map, from its floor to both sides, on the finer mesh
    m = np.load(sys.argv[1] + '/ortler_trimesh.npz', allow_pickle=False); v = m['verts']; mh = m['height'].astype(float); to, order, acc = drain(real)
    for lo, hi, name in ((100, 1e9, 'great valleys'), (20, 100, 'middling valleys'), (4, 20, 'small valleys')):
        P = {k: [] for k in range(6)}
        for k in order:
            if not to[k] or not lo <= acc[k] < hi or not (21 <= k[0] < 59 and 21 <= k[1] < 59): continue
            at = lambda q: np.array([(q[1] - 20) * ridges.R + (q[0] & 1) * ridges.R / 2, (q[0] - 20) * ridges.V]); a, b = at(k), at(to[k]); d = (b - a) / np.linalg.norm(b - a); e = v - (a + b) / 2
            along = np.abs(e @ d) < 750; off = np.abs(e @ np.array([-d[1], d[0]])); near = along & (off < 4200); 
            if near.sum() < 12: continue
            floor = np.percentile(mh[near & (off < 1200)], 10) if (near & (off < 1200)).any() else None
            if floor is None: continue
            for i in range(6):
                w = near & (off >= i * 700) & (off < (i + 1) * 700)
                if w.any(): P[i].append(mh[w].min() - floor if i < 0 else np.median(mh[w]) - floor)
        print(f"   {name:18s} height over the floor at 0-700 m, 700-1400, ... 3500-4200 from its line:", ' '.join(f"{np.median(P[i]):5.0f}" for i in range(6)))
    if len(sys.argv) > 2: picture([real, W[0], G[0]], table(real, z['osm'].astype(int)), sys.argv[2])
