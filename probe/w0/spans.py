# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0h (plans/35): the great trees with a height of their own.  A tip climbs until its own
weight pulls it down, and climbs again from where it is held.  Asks how often a stem stands clear, how high,
and whether a road can pass under.  usage: spans.py write|read triangles-file...  (heights.loft runs between)"""
import sys, math
from trees import lay, network
M = 1500; DRAWN = 1.299038 / 15          # metres of map a cell; drawn metres to a metre of map
WIDE = 13; STEP = 8                      # drawn metres
SINK = 3; HEAD = 4                       # how far it may lie sunk in a hump; what a road needs under it
def chains(lines):
    """whole trees: parts joined at their shared spots"""
    seen = set(); out = []
    for w in lines:
        if id(w) in seen: continue
        def step(v, e):                                       # out through end e; the next part and the end it leaves by
            x = v['ends'][e]
            return (x['mate'][0], 1 - x['mate'][1]) if x and 'mate' in x and 'line' in x['mate'][0] else None
        v, e = w, 0; trail = {id(w)}
        while (n := step(v, e)) and id(n[0]) not in trail: v, e = n; trail.add(id(v))
        e = 1 - e; pts = []
        while True:
            seen.add(id(v)); pts += v['line'] if e == 1 else v['line'][::-1]; n = step(v, e)
            if not n or id(n[0]) in seen: break
            v, e = n
        out.append(pts)
    return out
def even(pts):
    out = [pts[0]]; need = STEP / DRAWN / M
    for a, b in zip(pts, pts[1:]):
        while math.dist(out[-1], b) >= need and math.dist(a, b) > 0:
            d = math.dist(out[-1], b); out.append((out[-1][0] + (b[0]-out[-1][0]) * need / d, out[-1][1] + (b[1]-out[-1][1]) * need / d))
    return out
def grow(g, arch, tall=1.0):
    """the underside of a stem over ground g, grown from its middle to both ends.  Its tip climbs; the longer
    it has gone without support the harder it is pulled down; where it meets the land it is held, and climbs
    again.  On level land that is one arch after another, `arch` trunk widths long, and `tall` high at a young
    end, about half that near the middle."""
    L = arch * WIDE; free0 = L / 3                               # pulled as hard as it climbs, after this far
    rise = tall * WIDE * 6 * free0 / L**3 * 4.5                  # radians a metre, so that the arch is `tall`
    n = len(g); mid = n // 2; z = list(g); held = [True] * n
    for way in (range(mid + 1, n), range(mid - 1, -1, -1)):
        prev = mid; angle = 0.0; free = 0.0
        for q in way:
            left = (n - 1 - q if q > mid else q) * STEP; young = max(0.3, 1 - left / (2 * L))    # the old middle climbs less
            angle += (rise * young - rise * free / free0) * STEP; angle = max(-1.2, min(0.7, angle)); free += STEP
            z[q] = z[prev] + math.tan(angle) * STEP; held[q] = False
            if z[q] <= g[q]:
                land = math.atan2(g[q] - g[prev], STEP)
                z[q] = max(z[q], g[q] - SINK); held[q] = True; free = 0.0; angle = max(angle, min(land, 1.2)) if land > angle else angle * 0.3
            prev = q
    return z, held
def cross(a, b, c, d):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0

def picture(out, shots):
    from PIL import Image, ImageDraw
    pick = sorted((s for s in shots if 26 <= len(s[0]) <= 44 and min(s[0]) > 1), key=lambda s: max(s[0]) - min(s[0])); pick = [pick[int(len(pick) * f)] for f in (.1, .35, .55, .7, .8, .88)]
    K = 3; W = 44 * STEP * K; rows = []
    for h, z, held in pick:
        lo = min(h) - 6; hi = max(max(z) + WIDE, max(h)) + 8; im = Image.new('RGB', (W, int((hi - lo) * K)), (206, 224, 236)); d = ImageDraw.Draw(im)
        at = lambda q, y: (q * STEP * K, (hi - y) * K); n = len(h)
        fat = [WIDE * min(1, .4 + .6 * min(q, n-1-q) * STEP / 60) for q in range(n)]
        d.polygon([at(q, z[q]) for q in range(n)] + [at(q, z[q] + fat[q]) for q in range(n-1, -1, -1)], fill=(124, 84, 52), outline=(70, 44, 24))
        d.polygon([at(0, lo)] + [at(q, h[q]) for q in range(n)] + [at(n-1, lo)], fill=(104, 134, 78)); rows.append(im)
    T = Image.new('RGB', (W, sum(r.height + 8 for r in rows)), 'white'); y = 0
    for r in rows: T.paste(r, (0, y)); y += r.height + 8
    T.save(out, optimize=True)

if __name__ == '__main__':
    tot = {}; shots = []
    for i, f in enumerate(sys.argv[2:6]):
        g = lay(f, i + 1); trees = [even(c) for c in chains(g[4])]; trees = [t for t in trees if len(t) > 2]
        if sys.argv[1] == 'write':
            open(f + '.p', 'w').write(''.join(f"{x*M:.1f} {y*M:.1f}\n" for t in trees for x, y in t)); continue
        H = [l.split() for l in open(f + '.q')]; k = 0; land = []
        for t in trees: land.append([float(h[0]) * DRAWN for h in H[k:k+len(t)]]); k += len(t)
        assert k == len(H), (k, len(H))
        net, _, _ = network(f, i + 1); roads = [w['line'] for w in lay(f, i + 1, net)[4]]
        grid = {}
        for l in roads:
            for a, b in zip(l, l[1:]): grid.setdefault((int(a[0]*4), int(a[1]*4)), []).append((a, b))
        for arch in (5, 8, 12):
            r = tot.setdefault(arch, dict(trees=0, m=0, free=0, gaps=[], over=0, under=0, tips=0, tipup=[], high=[], way=[]))
            for t, h in zip(trees, land):
                z, held = grow(h, arch); air = [a - b for a, b in zip(z, h)]; n = len(h); r['trees'] += 1; r['m'] += n; r['free'] += sum(a >= HEAD for a in air)
                for e in (0, -1): r['tips'] += air[e] >= 1; r['tipup'].append(air[e])
                clear = [q for q in range(1, n-1) if min(air[q-1:q+2]) >= HEAD]; k = 0
                for q in range(n + 1):
                    if q < n and air[q] >= HEAD: k += 1
                    elif k: r['gaps'].append(k * STEP); r['high'].append(max(air[q-k:q])); k = 0
                for q in range(n-1):
                    cx, cy = int(t[q][0]*4), int(t[q][1]*4)
                    if any(cross(t[q], t[q+1], *s) for x in (-1, 0, 1) for y in (-1, 0, 1) for s in grid.get((cx+x, cy+y), ())):
                        r['over'] += 1; r['under'] += min(air[q], air[q+1]) >= HEAD; r['way'].append(min([abs(q-c) for c in clear] + [q, n-1-q]) * STEP)
                if arch == 8 and i == 0: shots.append((h, z, held))
    for arch, r in tot.items():
        G = sorted(r['gaps']); T = sorted(r['high']); W = sorted(r['way']); U = sorted(r['tipup'])
        print(f"arches {arch} trunk widths long ({arch*WIDE} m): {100*r['tips']/2/r['trees']:.0f}% of the ends are off the ground, {U[len(U)//2]:.0f} m typical; {100*r['free']/r['m']:.0f}% of the stem has {HEAD} m or more under it, in {len(G)} stretches {G[len(G)//2]} m long and {T[len(T)//2]:.0f} m high typical, {T[-1]:.0f} m highest; "
              f"roads cross {r['over']} times: {r['under']} fit under as they lie, the others' nearest opening or end is {W[len(W)//2]} m off typical, {W[int(len(W)*.9)]} m for nine in ten, {W[-1]} m at most")
    if len(sys.argv) > 6 and sys.argv[6].endswith('.png'): picture(sys.argv[6], shots)
