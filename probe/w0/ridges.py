# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0i (plans/35): where the high cells lie.  The real map has ridges with valleys between them; one
smooth noise gives a clump.  Tries a noise that has ridges.  usage: ridges.py <fixture folder> file.h..."""
import os, sys, math
import numpy as np
from ortler import R, V, nbs, drops, P
N = int(os.environ.get('SIDE', 40))
def noise(x, y, wl, seed, octaves=4):
    out = 0; amp = 1; tot = 0
    for o in range(octaves):
        g = np.random.default_rng((seed, o)).uniform(-1, 1, (90, 90)); u, v = x / wl + 7.3, y / wl + 5.1; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
        a = a*a*(3-2*a); b = b*b*(3-2*b); q = lambda di, dj: g[(j+dj) % 90, (i+di) % 90]
        out = out + amp * ((q(0,0)*(1-a)+q(1,0)*a)*(1-b) + (q(0,1)*(1-a)+q(1,1)*a)*b); tot += amp; amp *= .5; wl /= 2
    return out / tot
QS = [187,562,872,1101,1301,1470,1614,1739,1856,1959,2070,2153,2245,2332,2418,2502,2592,2686,2797,2964,3932]
def height(u):
    p = np.clip((u - .65) / .35 * 20, 0, 20); return np.where(u < .35, -180 * (.35-u)/.35, np.where(u < .65, 10 + 550*(u-.35)/.3, np.maximum(560, np.interp(p, range(21), QS))))
def world(seed, k, wl):
    r, c = np.mgrid[0:N, 0:N]; x = (c + .5*(r & 1)) * R; y = r * V
    f = noise(x, y, 22000, seed); ridge = 1 - 2*np.abs(noise(x, y, wl, seed + 100, 2)) / .45     # 1 on a crest, down between
    f = f / f.std() + k * ridge / ridge.std() * np.clip(.55 + .45 * f / f.std(), .1, 1)              # flat land keeps few ridges
    return height(np.argsort(np.argsort(f.ravel())).reshape(N, N) / (N*N))
def valleys(seed, cut, wl, wide=22000):
    """the clump, with valleys cut in it: narrow where a second noise crosses zero, high ground between them.
    `cut` is metres from a valley's floor to a crest; heights are then dealt out by rank once more"""
    r, c = np.mgrid[0:N, 0:N]; x = (c + .5*(r & 1)) * R; y = r * V
    f = noise(x, y, wide, seed); h = height(np.argsort(np.argsort(f.ravel())).reshape(N, N) / (N*N))
    w = np.minimum(1, np.abs(noise(x, y, wl, seed + 100, 2)) / .28)                  # 0 on a valley's line, 1 on the high ground
    return np.where(h > 560, np.maximum(560 + .15 * (h - 560), h + cut * (w - .6) * np.clip((h - 560) / 1200, 0, 1)), h)
def bands(h):
    m = h[h > 700]; return ' '.join(f"{100*np.mean((m >= a) & (m < b)):3.0f}" for a, b in ((700, 1500), (1500, 2150), (2150, 2500), (2500, 2970), (2970, 9999)))
def shape(h, by=150):
    """of the cells over 1500 m: how many are a valley (lower than both cells on a line through them, by
    `by` metres) or a ridge (higher), on one of the three lines"""
    v = g = n = both = 0
    for r in range(1, h.shape[0]-1):
        for c in range(1, h.shape[1]-1):
            if h[r, c] < 1500: continue
            e = nbs(c, r); lines = ((e[0], e[1]), (e[2], e[5]), (e[3], e[4])); z = h[r, c]; n += 1
            a = any(min(h[p[1], p[0]], h[q[1], q[0]]) > z + by for p, q in lines); b = any(max(h[p[1], p[0]], h[q[1], q[0]]) < z - by for p, q in lines)
            v += a; g += b; both += a and b
    return np.array([v, g, both]) * 100 / n
def clump(h):
    """of a high cell's neighbours, how many are high too"""
    H = h >= 2150; return np.mean([H[y, x] for r in range(h.shape[0]) for c in range(h.shape[1]) if H[r, c] for x, y in nbs(c, r) if 0 <= x < h.shape[1] and 0 <= y < h.shape[0]])
def line(name, hs):
    w = np.mean([shape(h) for h in hs], 0); d = np.concatenate([drops(h, h > 700)[0] for h in hs])
    print(f"{name:34s} {100*np.mean([clump(h) for h in hs]):4.0f}%   {w[0]:4.0f}% {w[1]:5.0f}% {w[2]:5.0f}%      {P(d)}   {bands(np.concatenate([h.ravel() for h in hs]))}  {max(h.max() for h in hs):5.0f}")
if __name__ == '__main__':
    real = np.load(sys.argv[1] + '/ortler_hexes.npz', allow_pickle=False)['h'].astype(float)
    print("                                   high beside   over 1500 m:            drop to the steepest neighbour\n                                   high    valley  ridge  saddle         10, 50, 90, 99 in 100      over 700 m, %: to 1500 2150 2500 2970 more  highest")
    line('the real map', [real]); line("the game's worlds", [np.array([float(l) for l in open(f)]).reshape(N, N) for f in sys.argv[2:]])
    line('this program, no ridges', [world(s, 0, 9000) for s in range(1, 9)])
    for wl in (6000, 9000): line(f'ridges {wl/1000:.0f} km', [world(s, .5, wl) for s in range(1, 9)])
    for wide in (22000, 30000):
        for wl in (4500, 6000, 8000):
            for cut in (600, 900, 1200): line(f'valleys {wl/1000:.1f} km, {cut} m, on {wide//1000} km', [valleys(s, cut, wl, wide) for s in range(1, 9)])
