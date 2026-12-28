# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0n (plans/35): no two worlds alike.  Each seed draws how much is sea, how much is mountain, how high
and how broad the mountains are; the uneven lift goes in before the streams run.
usage: SIDE=80 unequal.py <first seed> <last seed>"""
import sys
import numpy as np
import ridges, streams
from ridges import N, R, V, QS, noise, nbs
from streams import cut, drain
def draw(seed):
    g = np.random.default_rng(seed * 7919); sea = g.uniform(.15, .55); high = g.uniform(.15, .55) * (1 - sea) / .65
    return sea, high, g.uniform(2600, 4800), g.uniform(26000, 60000)
def curve(rank, sea, high, top):
    """the share of sea, then lowland, then the Ortler's curve stretched to this world's top"""
    q = np.array(QS, float); q = q[0] + (q - q[0]) * (top - q[0]) / (q[-1] - q[0]); a = 1 - high
    return np.where(rank < sea, -200 * (sea - rank) / sea - 1, np.where(rank < a, 10 + (q[0] - 10) * (np.clip(rank - sea, 0, 1) / (a - sea)) ** 1.6, np.interp((rank - a) / high * 20, range(21), q)))
def world(seed):
    sea, high, top, wide = draw(seed); r, c = np.mgrid[0:N, 0:N]; x = (c + .5*(r & 1)) * R; y = r * V
    s = noise(x, y, 60000, seed + 500, 1); s = 1 - .3 * (s.max() - s) / np.ptp(s)
    was = streams.height; streams.height = lambda k: (lambda b: np.where(b > 0, b * top / b.max(), b))((lambda b: np.where(b > 0, b * s, b))(curve(k, sea, high, top)))    # the drawn top is reached
    try: h, base = cut(seed, 2.5, .3, .5, wide=wide)
    finally: streams.height = was
    return streams.dealt(h, base), (sea, high, top, wide)
def largest(m):
    best = 0; todo = {(r, c) for r, c in zip(*np.nonzero(m))}
    while todo:
        q = [todo.pop()]; n = 0
        while q:
            r, c = q.pop(); n += 1
            for x, y in nbs(c, r):
                if (y, x) in todo: todo.remove((y, x)); q.append((y, x))
        best = max(best, n)
    return best
def uphill(h):
    """land cells no water can leave without a climb: a lake, or a fault"""
    to, _, _ = drain(h); return np.mean([h[to[k]] > h[k] + 1 for k in to if to[k] and h[k] > 0])
if __name__ == '__main__':
    g = np.random.default_rng(1).uniform(0, 3000, (N, N)); print(f"  0  control, heights thrown at random: no way down {100*uphill(g):.0f}%")
    for s in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        h, (sea, high, top, wide) = world(s); v, g, _ = ridges.shape(h) if (h > 1500).sum() > 50 else (float('nan'),) * 3
        print(f"{s:3d}  sea {100*np.mean(h <= 0):3.0f}%  over 700 m {100*np.mean(h > 700):3.0f}%  over 2000 m {100*np.mean(h > 2000):3.0f}%  highest {h.max():5.0f}  largest range {largest(h > 1500) * R * V / 1e6:5.0f} km2  valleys {v:3.0f}% ridges {g:3.0f}%  no way down {100*uphill(h):3.1f}%", flush=True)
