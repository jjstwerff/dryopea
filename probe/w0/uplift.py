# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0l (plans/35): forwards.  A whole landscape is lifted, higher than its mountains are today, and
water cuts it down.  Asks how much the real map has lost, and whether its heights come out by themselves
when none are dealt.  usage: SIDE=80 uplift.py <fixture folder>"""
import sys
import numpy as np
import ridges
from ridges import N, R, V, noise, nbs, line
from streams import drain
def cap(h, reach):
    """the land with its valleys filled to the crests: the highest within `reach` cells, evened out"""
    n = h.shape[0]; a = h.copy()
    for _ in range(reach): a = np.array([[max([a[r, c]] + [a[y, x] for x, y in nbs(c, r) if 0 <= x < n and 0 <= y < n]) for c in range(n)] for r in range(n)])
    for _ in range(reach): a = np.array([[np.mean([a[r, c]] + [a[y, x] for x, y in nbs(c, r) if 0 <= x < n and 0 <= y < n]) for c in range(n)] for r in range(n)])
    return np.maximum(a, h)
def forward(seed, lift, power, gather=.5, rough=.3, rounds=20, even=.75):
    """`lift` metres raised in all, evenly over the whole landscape but for a broad swell; no height is dealt"""
    r, c = np.mgrid[0:N, 0:N]; x = (c + .5*(r & 1)) * R; y = r * V
    swell = noise(x, y, 60000, seed, 2); swell = (swell - swell.min()) / np.ptp(swell)
    up = lift * (even + (1 - even) * swell) * (1 + rough * noise(x, y, 4000, seed + 7, 2)); h = 200 + 60 * noise(x, y, 3500, seed + 9, 2)
    for _ in range(rounds):
        to, order, acc = drain(h)
        for k in order:
            if not to[k]: continue                                     # the way out of the map stays where it is
            e = power / rounds * acc[k] ** gather; h[k] = (h[k] + up[k] / rounds + e * h[to[k]]) / (1 + e)
    return h, 200 + up
q = lambda h: np.percentile(h, (5, 25, 50, 75, 95, 100))
inner = lambda h: h[4:-4, 4:-4]
BEST = (3800, 3, .5, .4)                                             # found by `find`: lift, power, gather, even
if __name__ == '__main__':
    real = np.load(sys.argv[1] + '/ortler_hexes.npz', allow_pickle=False)['h'].astype(float); want = q(inner(real))
    if len(sys.argv) > 2:                                              # find <gather> <power>: heights scale with the lift, so solve for it
        g, p = float(sys.argv[3]), float(sys.argv[4])
        for even in (.4, .7, 1):
            a = np.mean([q(inner(forward(s, 6000, p, g, even=even)[0])) for s in (1, 2, 3)], 0) - 200; k = np.sum(a * (want - 200)) / np.sum(a * a); b = a * k + 200
            print(f"{np.mean(np.abs(b - want)):4.0f} m off: lift {6000*k:6.0f} power {p} gather {g} even {even}  ", ' '.join(f"{v:5.0f}" for v in b), flush=True)
        sys.exit()
    print('THE REAL MAP: the land under its crests, filled again')
    for reach in (2, 3, 4):
        a = cap(real, reach); print(f"   crests within {reach} cells ({reach*1.5:.1f} km): that land stood {np.mean(inner(a)):.0f} m high on average, today's {np.mean(inner(real)):.0f}; {np.mean(inner(a-real)):.0f} m are gone, {100*np.mean(inner(a-real))/np.mean(inner(a)):.0f}%")
    print('\nFORWARDS, no heights dealt.  heights: 5, 25, 50, 75, 95 in 100, highest')
    print(f"   {'the real map':62s}", ' '.join(f"{v:5.0f}" for v in want))
    raw = [forward(s, *BEST) for s in range(11, 19)]; W = []; lifts = []
    for h, u in raw:                                                     # heights scale with the lift: one lift for all, or each world's own
        k = (np.mean(inner(real)) - 200) / (np.mean(inner(h)) - 200); W.append((200 + (h - 200) * k, 200 + (u - 200) * k)); lifts.append(BEST[0] * k)
    for name, X in (('forwards, lift %d m, power %g, gather %g, even %g' % BEST, raw), ('forwards, each lifted to the real average', W)):
        Q = np.array([q(inner(h)) for h, _ in X]); print(f"   {name:62s}", ' '.join(f"{v:5.0f}" for v in Q.mean(0)), f"  highest of each {Q[:, 5].min():.0f}-{Q[:, 5].max():.0f}")
    print(f"   lifts of their own: {min(lifts):.0f}-{max(lifts):.0f} m")
    top = [np.unravel_index(np.argmax(np.where(np.pad(np.ones((N-8, N-8), bool), 4), h, 0)), h.shape) for h, _ in W]
    print(f"   raised to {np.mean([inner(u).max() for _, u in W]):.0f} m at the most, {np.mean([inner(u).mean() for _, u in W]):.0f} on average; {100*np.mean([1 - inner(h).mean()/inner(u).mean() for h, u in W]):.0f}% of it worn away")
    print(f"   the highest crests (2 in 100) lost {np.mean([(inner(u)-inner(h))[inner(h) >= np.percentile(inner(h), 98)].mean() for h, u in W]):.0f} m; the very highest {np.mean([u[t] - h[t] for (h, u), t in zip(W, top)]):.0f} m")
    print(); line('the real map', [real]); line('forwards', [h for h, _ in W])
