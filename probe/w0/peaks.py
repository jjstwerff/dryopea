# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0m (plans/35): how high the mountains get from place to place, and how far apart the high ones are.
usage: SIDE=80 peaks.py <fixture folder>"""
import sys, math
import numpy as np
import streams
from ridges import N, R, V, noise
from streams import cut, dealt
# the highest summit of eleven groups of the Alps: metres, north, east (public figures, rounded)
ALPS = [('Mont Blanc', 4806, 45.833, 6.865), ('Monte Rosa', 4634, 45.937, 7.867), ('Finsteraarhorn', 4274, 46.537, 8.126), ('Ecrins', 4102, 44.922, 6.360), ('Gran Paradiso', 4061, 45.518, 7.266), ('Bernina', 4049, 46.382, 9.908),
        ('Ortler', 3905, 46.509, 10.545), ('Grossglockner', 3798, 47.074, 12.694), ('Marmolada', 3343, 46.434, 11.851), ('Zugspitze', 2962, 47.421, 10.985), ('Triglav', 2864, 46.378, 13.837)]
def km(a, b): return math.hypot((a[2] - b[2]) * 111.2, (a[3] - b[3]) * 111.2 * math.cos(math.radians(46.3)))
def tops(h, size=20):
    """the highest cell of every block of `size` cells (30 km) that holds mountains"""
    b = [h[r:r+size, c:c+size] for r in range(0, h.shape[0] - size + 1, size) for c in range(0, h.shape[1] - size + 1, size)]
    return np.array([x.max() for x in b if np.mean(x > 700) > .4])
def apart(h, high):
    """summits over `high` (highest within 3 cells) and the way from each to the nearest higher or equal one, km"""
    P = [(h[r, c], (c + .5*(r & 1)) * R / 1000, r * V / 1000) for r in range(h.shape[0]) for c in range(h.shape[1]) if h[r, c] >= high and h[r, c] == h[max(0, r-3):r+4, max(0, c-3):c+4].max()]
    d = [min(math.hypot(p[1]-q[1], p[2]-q[2]) for q in P if q is not p and q[0] >= p[0]) for p in P if any(q is not p and q[0] >= p[0] for q in P)]
    return len(P), (np.median(d) if d else float('nan'))
def world(seed, spread):
    """spread 0: as proposed so far.  Else the lift swells over some 60 km, and each world draws its own top"""
    r, c = np.mgrid[0:N, 0:N]; x = (c + .5*(r & 1)) * R; y = r * V; h, base = cut(seed, 2.5, .3, .5, wide=44000); h = dealt(h, base)
    if not spread: return h
    s = noise(x, y, 60000, seed + 500, 1); s = 2 * (s - s.min()) / np.ptp(s) - 1; top = np.random.default_rng(seed).uniform(3300, 4800) / 3897
    k = np.clip((h - 700) / 1500, 0, 1); f = 1 + spread * (s - 1) / 2                              # 1 where the swell is highest, 1 - spread where lowest
    return np.where(h > 0, h * (1 + k * (top * f - 1)), h)
if __name__ == '__main__':
    print('the Alps: the highest of each group, and the way to the nearest group at least as high')
    for a in ALPS:
        d = [km(a, b) for b in ALPS if b[1] > a[1]]; print(f"   {a[0]:15s} {a[1]} m" + (f"  {min(d):4.0f} km" if d else ''))
    real = np.load(sys.argv[1] + '/ortler_hexes.npz', allow_pickle=False)['h'].astype(float)
    def row(name, hs):
        t = [tops(h) for h in hs]; a = [apart(h, 3000) for h in hs]; H = [h.max() for h in hs]
        print(f"{name:24s} tops of 30 km blocks: {np.mean([x.min() for x in t]):5.0f} to {np.mean([x.max() for x in t]):5.0f}, spread {np.mean([x.std() for x in t]):4.0f} m | summits over 3000 m: {np.mean([k[0] for k in a]):3.0f} in a world, to a higher one {np.nanmean([k[1] for k in a]):3.0f} km | highest {min(H):.0f} to {max(H):.0f}")
    row('the real Ortler map', [real])
    for s in (0, .3, .45, .6): row(f'ours, spread {s}', [world(k, s) for k in range(11, 19)])
