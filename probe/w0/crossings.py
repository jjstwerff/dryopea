# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0f (plans/35): a railway with a height of its own, not the land's.  Where the land is higher it
is a cutting or a tunnel, where lower a bank or a bridge.  Asks whether every mine can then be joined, and
how much of the lines is tunnel and bridge.  usage: crossings.py triangles-file...  (with its .h and .f)"""
import os, sys, heapq, math
from puzzle import world, sites, MID, STEEP, FLAT, N, tri
LEVEL = 52; GRADE = 0.12; MOST = int(GRADE * MID // LEVEL)      # metres a height step; steps a triangle
OPEN, HIGH = 0, 1                                               # the land is level to 26 m either way; the highest bridge, 52 m or so
RIVER = 8                                                       # cells draining through it: a river worth a bridge

TUNNEL = float(os.environ.get('TUNNEL', 7)); DEEPEST = 20      # a triangle of tunnel, in triangles of open line; 1040 m under
BRIDGE = 6; LOOPS = 3                                           # a high bridge likewise; how much longer a line may be laid in loops
def price(d):
    """d: steps the land stands above the line.  None: cannot be built"""
    return 0 if abs(d) <= OPEN else None if d > DEEPEST else TUNNEL if d > 0 else BRIDGE if -d <= HIGH else None

def join(T, nb, ground, goal, laid, rivers):
    """the cheapest line from goal to any laid (triangle, height)"""
    Q = [(0, goal, ground[goal], None)]; D = {}; back = {(goal, ground[goal]): None}; best = {(goal, ground[goal]): 0}
    while Q:
        d, t, h, came = heapq.heappop(Q); key = (t, h)
        if key in D: continue
        D[key] = d
        if key in laid and t != goal:
            out = []
            while key: out.append(key); key = back[key]
            return out
        for m, sk in nb[t]:
            for step in range(-MOST * LOOPS, MOST * LOOPS + 1):
                far = max(1, -(-abs(step) // MOST))                 # triangles' worth of line it takes to climb so much
                nk = (m, h + step)
                if nk in D: continue
                p = price(ground[m] - nk[1])
                if p is None or far > 1 and (p or ground[t] != h): continue     # loops are laid on open land
                e = d + (0.15 * far if nk in laid else far + p + (1 if sk in rivers else 0))
                if e < best.get(nk, 1e9): best[nk] = e; back[nk] = key; heapq.heappush(Q, (e, m, nk[1], sk))
    return None

def one(a):
    f, seed = a; bio, T, nb = world(f); ground = {t: round(T[t][1] / LEVEL) for t in T}
    rivers = set()
    for i, l in enumerate(open(f + '.f')):
        c, r, acc = l.split()
        if float(acc) >= RIVER and int(c) >= 0: rivers.add(tuple(sorted(((i % N, i // N), (int(c), int(r))))))
    works = sites(T, nb, seed, 5, FLAT, 61, 6); mines = sites(T, nb, seed, 14, STEEP, 62, 2.5, works)
    out = []
    for name, cap in (('open line only', True), ('with tunnels and bridges', False)):
        laid = {(w, ground[w]) for w in works}; miss = 0; far = []; links = set(); alone = []
        g = {t: ground[t] for t in T}
        for m in mines:
            if cap: line = plain(T, nb, g, m, laid, rivers)
            else: line = join(T, nb, g, m, laid, rivers)
            if line is None: miss += 1; continue
            far.append(sum(max(1, -(-abs(a[1] - b[1]) // MOST)) for a, b in zip(line, line[1:]))); laid.update(line); links.update(zip(line, line[1:]))
        on = [k for k in laid]; far.sort()
        tun = sum(g[t] - h > OPEN for t, h in on); br = sum(h - g[t] > OPEN for t, h in on)
        riv = len({(a, b) for a, b in links for m, sk in nb[a[0]] if m == b[0] and sk in rivers})
        deep = max([g[t] - h for t, h in on] + [0]) * LEVEL
        stack = len(on) - len({t for t, _ in on})
        # the longest tunnel: triangles one after the other
        nxt = {}
        for a, b in links: nxt.setdefault(a, set()).add(b); nxt.setdefault(b, set()).add(a)
        seen = set(); runs = []
        for k in on:
            if k in seen or g[k[0]] - k[1] <= OPEN: continue
            q = [k]; seen.add(k)
            for z in q:
                for y in nxt.get(z, ()):
                    if y not in seen and g[y[0]] - y[1] > OPEN: seen.add(y); q.append(y)
            runs.append(len(q))
        runs.sort()
        long = sum(max(1, -(-abs(a[1] - b[1]) // MOST)) for a, b in links); loops = sum(abs(a[1] - b[1]) > MOST for a, b in links)
        out.append(f"   {name}: {len(mines)-miss} of {len(mines)} joined; {long * MID / 1000:.0f} km of line, {tun} triangles tunnel in {len(runs)} tunnels, longest {runs[-1] if runs else 0}, {br} high bridge, {loops} climbed in loops, {riv} rivers crossed; a mine to its factory {far[len(far)//2] * MID / 1000 if far else 0:.0f} km typical, {far[-1] * MID / 1000 if far else 0:.0f} most")
    return f"{f.split('/')[-1]}:\n" + '\n'.join(out)

def plain(T, nb, g, m, laid, rivers):
    global price
    keep = price; price = lambda d: 0 if abs(d) <= OPEN else None
    try: return join(T, nb, g, m, laid, rivers)
    finally: price = keep

if __name__ == '__main__':
    for i, f in enumerate(sys.argv[1:]): print(one((f, i + 1)))
