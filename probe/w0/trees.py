# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0c (plans/35): several great trees in a triangle, and what happens at a side when the two
triangles do not send equally many.  A way may leave another (`off`, at `t` of its length): a limb.  Each triangle draws its piece (triangles/trees.json) as if alone.  A SIDE
then pairs the trees that reach it from both: a pair meets on one spot, and both grow towards it; a
tree left over ends, short of the side or past it, never on it.
Roads (@X374) go through the same side code: a triangle sends the sides its route crosses.
usage: trees.py out.png triangles-file... ; `trees.py - file` measures only; PAIR=0 is the control."""
import sys, json, math, os
from itertools import combinations
N = int(os.environ.get('CELLS', 40)); H = math.sqrt(3) / 2; HALF = 0.05; PAIR = os.environ.get('PAIR', '1') == '1'
REACH = 0.45          # of a side: further apart than this two trees are not a pair
ROOM = 0.13           # the least between two spots on a side, and from a spot to a corner
STEPS = 40
LEAST = 0.30          # a shorter tree is not laid
TREES = {1, 4, 6, 7, 8}
PIECES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../triangles/trees.json')))
NAMES = {'AB': (0, 1), 'AC': (0, 2), 'BC': (1, 2)}
TURN = [(0,1,2),(1,2,0),(2,0,1),(0,2,1),(2,1,0),(1,0,2)]

def h01(*k):
    x = 0x9E3779B97F4A7C15
    for v in k:
        x = ((x ^ (v & 0xFFFFFFFF)) * 0xBF58476D1CE4E5B9) & (2**64 - 1); x ^= x >> 29
    x = (x * 0x94D049BB133111EB) & (2**64 - 1); x ^= x >> 32
    return x / 2**64
def centre(c, r): return (c + 0.5 * (r & 1), r * H)
def tri(c, r, k):
    o = r & 1; ne, nw = (c + o, r + 1), (c + o - 1, r + 1)
    return [(c, r), (c + 1, r), ne] if k == 0 else [(c, r), ne, nw]
def lerp(p, q, u): return (p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1]))
def unit(x, y): n = math.hypot(x, y) or 1.0; return (x / n, y / n)

class Side:
    """a side seen from its lower cell; `n` points to the side of its FIRST triangle"""
    def __init__(s, a, b, inner):
        s.p, s.q = centre(*a), centre(*b); d = unit(s.q[0]-s.p[0], s.q[1]-s.p[1]); s.n = (-d[1], d[0])
        if (inner[0]-s.p[0])*s.n[0] + (inner[1]-s.p[1])*s.n[1] < 0: s.n = (d[1], -d[0])
    def dist(s, z): return (z[0]-s.p[0])*s.n[0] + (z[1]-s.p[1])*s.n[1]
    def along(s, z): return (z[0]-s.p[0])*(s.q[0]-s.p[0]) + (z[1]-s.p[1])*(s.q[1]-s.p[1])

def pair(us, vs):
    """the closest one-to-one pairing in order along the side: as many pairs as can be within REACH"""
    I = sorted(range(len(us)), key=lambda i: us[i]); J = sorted(range(len(vs)), key=lambda j: vs[j])
    for n in range(min(len(I), len(J)), 0, -1):
        best = None
        for a in combinations(I, n):
            for b in combinations(J, n):
                g = [abs(us[i] - vs[j]) for i, j in zip(a, b)]
                if max(g) <= REACH and (best is None or sum(g) < best[0]): best = (sum(g), list(zip(a, b)))
        if best: return best[1]
    return []

def curve(P):
    """a cubic B-spline over these points: it starts at the first, ends at the last, leaves both along
    the line to the next point, and stays inside the hull of them all — so inside the triangle"""
    P = [P[0], *P, P[-1]] if len(P) == 2 else list(P)
    if len(P) == 3: P = [P[0], lerp(P[0], P[1], .67), lerp(P[2], P[1], .67), P[2]]
    n = len(P); K = [0]*4 + list(range(1, n-3)) + [n-3]*4; out = []
    for i in range(STEPS + 1):
        t = (n-3) * i / STEPS; k = min(3 + int(t), n-1); d = [P[j] for j in range(k-3, k+1)]
        for q in range(1, 4):
            for j in range(3, q-1, -1):
                x = j + k - 3; d[j] = lerp(d[j-1], d[j], (t - K[x]) / (K[x+4-q] - K[x]))
        out.append(d[3])
    return out

def lay(path, seed, routes=None):
    """with `routes` (a triangle's crossed sides, in order) it lays roads instead: only what a
    triangle SENDS differs, the side does the same"""
    bio = [int(v) for l in open(path) for v in l.split()]
    T = {}; S = {}
    for r in range(1, N-2):
        for c in range(1, N-2):
            for k in (0, 1):
                cs = tri(c, r, k); key = (c, r, k); ways = []
                if routes is not None:
                    q = [centre(*z) for z in cs]; mid = tuple(sum(p[ax] for p in q)/3 + 0.12*(h01(seed, c, r, k, 20+ax)-0.5) for ax in (0, 1))
                    to = [{'side': sk, 'u': 0.35 + 0.3*h01(seed, c, r, k, 30+i)} for i, sk in enumerate(routes.get(key, []))]
                    # between its two sides, not through the middle: along a row of triangles that is straight
                    if len(to) > 1: mid = lerp(*[lerp(centre(*x['side'][0]), centre(*x['side'][1]), x['u']) for x in to[:2]], .5)
                    # two sides are one road; a third side's road runs up to it; one side's ends at its place
                    for i in range(0, 1 if len(to) else 0): ways.append({'tri': key, 'ends': [to[0], to[1] if len(to) > 1 else None], 'via': [mid], 'n': 0})
                    for i in range(2, len(to)): ways.append({'tri': key, 'ends': [to[i], None], 'via': [mid], 'n': i-1, 'fork': True})
                elif bio[(r*N+c)*2+k] in TREES:
                    tot = sum(p['weight'] for p in PIECES); x = h01(seed, c, r, k, 1) * tot
                    for p in PIECES:
                        x -= p['weight']
                        if x < 0: break
                    turn = TURN[int(h01(seed, c, r, k, 2) * 6)]; q = [centre(*cs[i]) for i in turn]
                    for w in p['ways']:
                        ends = []
                        for name, u in ((w['from'], w['at']), (w['to'], w.get('end', 0))):
                            if not name: ends.append(None); continue
                            i, j = NAMES[name]; a, b = cs[turn[i]], cs[turn[j]]
                            u += 0.10 * (h01(seed, c, r, k, 3 + len(ways) * 2 + len(ends)) - 0.5)
                            if b < a: a, b, u = b, a, 1 - u
                            ends.append({'side': (a, b), 'u': u})
                        via = [tuple(sum(f*q[m][ax] for m, f in enumerate((1-v[0]-v[1], v[0], v[1]))) for ax in (0, 1)) for v in w['via']]
                        ways.append({'tri': key, 'ends': ends, 'via': via, 'n': len(ways), 'off': (w['off'], w['t']) if 'off' in w else None})
                T[key] = ways; mid = tuple(sum(centre(*z)[ax] for z in cs)/3 for ax in (0, 1))
                for i, j in ((0,1),(0,2),(1,2)):
                    a, b = sorted((cs[i], cs[j])); S.setdefault((a, b), []).append((key, mid))
    st = dict(sides=0, pairs=0, equal=0, uneven=0, left=0, over=0, full=0, small=0, shift=[])
    sides = {}
    for sk, both in S.items():
        if len(both) < 2: continue
        sd = Side(*sk, both[0][1]); sides[sk] = sd; L = []
        for key, _ in both: L.append([(w, e) for w in T[key] for e in (0, 1) if w['ends'][e] and w['ends'][e]['side'] == sk])
        if not L[0] and not L[1]: continue
        st['sides'] += 1; st['equal' if len(L[0]) == len(L[1]) else 'uneven'] += 1
        used = []
        for i, j in pair([w['ends'][e]['u'] for w, e in L[0]], [w['ends'][e]['u'] for w, e in L[1]]) if PAIR else []:
            (w, e), (v, f) = L[0][i], L[1][j]; a, b = w['ends'][e], v['ends'][f]
            p0 = w['via'][0 if e == 0 else -1]; p1 = v['via'][0 if f == 0 else -1]
            # the spot: where the straight way between the two trees crosses the side
            u = sd.along(lerp(p0, p1, sd.dist(p0) / (sd.dist(p0) - sd.dist(p1)))); u = max(ROOM, min(1 - ROOM, u))
            if any(abs(u - o) < ROOM for o in used): st['full'] += 1; continue
            used.append(u); z = lerp(sd.p, sd.q, u); d = unit(p0[0]-p1[0], p0[1]-p1[1])
            a.update(spot=z, dir=d, mate=(v, f)); b.update(spot=z, dir=(-d[0], -d[1]), mate=(w, e))
            st['pairs'] += 1; st['shift'] += [abs(a['u'] - u), abs(b['u'] - u)]
    def bend(w):
        """the inner points lean half way to the spot, so a tree is on its way there from the start"""
        P = list(w['via']); m = len(P)
        for e in (0, 1):
            x = w['ends'][e]
            if x and 'spot' in x:
                want = lerp(centre(*x['side'][0]), centre(*x['side'][1]), x['u']); dx, dy = x['spot'][0]-want[0], x['spot'][1]-want[1]
                for i in range(m):
                    f = 0.3 * (1 - (i if e == 0 else m-1-i) / m); P[i] = (P[i][0]+f*dx, P[i][1]+f*dy)
        return P
    def draw(w, tips, stem=None):
        P = bend(w); head = []; tail = []
        if stem:                       # a limb runs with its trunk first, then bends away
            i = max(1, min(len(stem)-2, int(w['off'][1]*(len(stem)-1)))); z = stem[i]; g = unit(stem[i+1][0]-stem[i-1][0], stem[i+1][1]-stem[i-1][1])
            k = 0.55 * math.dist(z, P[0]); w['root'] = z; head = [z, (z[0]+g[0]*k, z[1]+g[1]*k)]
        for e, into in ((0, head), (1, tail)):
            x = w['ends'][e]
            if not x: continue
            if 'spot' in x:
                z = x['spot']; k = 0.4 * math.dist(z, P[0 if e == 0 else -1]); into += [z, (z[0]+x['dir'][0]*k, z[1]+x['dir'][1]*k)]
            elif tips.get(e) == 'inner': continue      # it stops at its last inner point
            else: into.append(tips.get(e) or lerp(centre(*x['side'][0]), centre(*x['side'][1]), x['u']))
        P = head + P + tail[::-1]
        return curve(P) if len(P) > 1 else P * 2             # nothing left of it: too short to lay
    # a tree left over: drawn to its side first, then ended short of it or past it
    base = {}
    for k, ws in T.items():
        base[k] = []
        for w in ws: base[k].append(draw(w, {}, base[k][w['off'][0]] if w.get('off') else None))
    lines = []
    for k, ws in T.items():
        for w in ws:
            tips = {}
            for e in (0, 1):
                x = w['ends'][e]
                if not x or 'spot' in x or x['side'] not in sides or not PAIR: continue
                sd = sides[x['side']]; z = lerp(sd.p, sd.q, x['u']); inner = w['via'][0 if e == 0 else -1]
                go = unit(z[0]-inner[0], z[1]-inner[1]); far = 0.12 + 0.10 * h01(seed, *k, w['n'], e, 9); q = abs(go[0]*sd.n[0]+go[1]*sd.n[1])
                st['left'] += 1; past = (z[0]+go[0]*far/max(q, .5), z[1]+go[1]*far/max(q, .5))
                other = [m for m, _ in S[x['side']] if m != k][0]; room = other in T and T[other] is not None and bio[(other[1]*N+other[0])*2+other[2]] in TREES and h01(seed, *k, w['n'], e, 8) < 0.5
                own = sd.dist(inner) > 0
                near = [c for c in base[other]] + [c for i, c in enumerate(base[k]) if i != w['n']] if room else []
                if room and all(math.dist(past, s) > 4*HALF for c in near for s in c): x['over'] = True; st['over'] += 1; tips[e] = past
                else:
                    y = w['ends'][1-e]; m = len(w['via'])
                    before = w['via'][1 if e == 0 else -2] if m > 1 else y['spot'] if y and 'spot' in y else lerp(centre(*y['side'][0]), centre(*y['side'][1]), y['u']) if y else None
                    if before:
                        come = unit(inner[0]-before[0], inner[1]-before[1])
                        if come[0]*go[0] + come[1]*go[1] < 0.5: tips[e] = 'inner'; continue     # a hook of over 60 degrees
                    s0 = abs(sd.dist(inner)); s1 = min(far, s0 * 0.6); tips[e] = lerp(z, inner, s1 / s0)
            if w.get('fork'):                       # it meets the road it joins, not that road's inner point
                on = ws[0]['line']; z = w['ends'][0]['spot']; m = min(on, key=lambda p: math.dist(p, w['via'][0])); w['via'] = [lerp(z, m, .6), m]
            stem = ws[w['off'][0]].get('line') if w.get('off') else None
            if not stem: w.pop('root', None)          # its trunk was too short to lay: it stands alone
            c = draw(w, tips, stem)
            if routes is None and not stem and not any(x and 'spot' in x for x in w['ends']) and sum(math.dist(a, b) for a, b in zip(c, c[1:])) < LEAST: st['small'] += 1; continue
            w['line'] = c; w['tips'] = [tips.get(e) for e in (0, 1)]; lines.append(w)
    return bio, T, S, sides, lines, st

LIMB = 0.68           # of its trunk's width
def thick(w, e):
    """at an end: what both trees have at a spot, a limb's own at its trunk, thin at a tip"""
    own = lambda v: LIMB if v.get('root') else 1.0
    x = w['ends'][e]
    if x and 'spot' in x: return min(own(w), own(x['mate'][0]))
    return LIMB if e == 0 and w.get('root') else 0.40 * own(w)
def width(w, n):
    a, b = thick(w, 0), thick(w, 1); out = []
    for i in range(n):
        t = i / (n-1); own = LIMB if w.get('root') else 1.0
        # full in the middle, towards what each end is
        out.append(HALF * min(a + (own - a) * min(1, t / 0.5), b + (own - b) * min(1, (1-t) / 0.5)))
    return out

def measure(path, T, sides, lines, st):
    tip = []; bends = []; radius = []; close = []; seen = set()
    for w in lines:
        L = w['line']
        for e in (0, 1):
            x = w['ends'][e]
            if x and x['side'] in sides:
                if 'spot' not in x: tip.append(abs(sides[x['side']].dist(L[0 if e == 0 else -1])))
                elif x['side'] not in seen or True:
                    v, f = x['mate']; M = v['line']
                    a = (L[1][0]-L[0][0], L[1][1]-L[0][1]) if e == 0 else (L[-2][0]-L[-1][0], L[-2][1]-L[-1][1])
                    b = (M[1][0]-M[0][0], M[1][1]-M[0][1]) if f == 0 else (M[-2][0]-M[-1][0], M[-2][1]-M[-1][1])
                    bends.append(180 - math.degrees(math.acos(max(-1, min(1, (a[0]*b[0]+a[1]*b[1])/(math.hypot(*a)*math.hypot(*b)))))))
        rr = 9.0
        for i in range(2, len(L)-2):
            a, b, c = L[i-2], L[i], L[i+2]; A = abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
            if A > 1e-9: rr = min(rr, math.dist(a, b)*math.dist(b, c)*math.dist(a, c)/(2*A))
        radius.append(rr / HALF)
    grid = {}
    for i, w in enumerate(lines):
        W = width(w, len(w['line']))
        for z, h in zip(w['line'], W): grid.setdefault((int(z[0]*4), int(z[1]*4)), []).append((i, z, h))
    hit = set(); mates = set()
    stem = lambda i: (lines[i]['tri'], lines[i]['off'][0] if lines[i].get('root') else lines[i]['n'])   # a trunk and its limbs are one
    for i, w in enumerate(lines):
        for e in (0, 1):
            x = w['ends'][e]
            if x and 'mate' in x: mates.add((i, next(j for j, v in enumerate(lines) if v is x['mate'][0])))
        if w.get('root'): mates.add((i, next(j for j, v in enumerate(lines) if v is T[w['tri']][w['off'][0]])))
    for (gx, gy), pts in grid.items():
        near = [q for ax in (-1, 0, 1) for ay in (-1, 0, 1) for q in grid.get((gx+ax, gy+ay), [])]
        for i, z, h in pts:
            for j, y, g in near:
                if j > i and stem(i) != stem(j) and (i, j) not in mates and (j, i) not in mates and math.dist(z, y) < h + g: hit.add((i, j))
    par = list(range(len(lines)))
    def root(a):
        while par[a] != a: a = par[a]
        return a
    ring = 0
    for i, j in {tuple(sorted(m)) for m in mates}:
        a, b = root(i), root(j)
        if a == b: ring += 1
        else: par[a] = b
    size = {}
    for i, w in enumerate(lines): size[root(i)] = size.get(root(i), 0) + sum(math.dist(a, b) for a, b in zip(w['line'], w['line'][1:]))
    km = sorted(1.5 * v for v in size.values()); over = sorted(x for x in radius)
    pc = lambda v, p: v[min(len(v)-1, int(len(v)*p))] if v else 0
    sh = sorted(st['shift'])
    print(f"{os.path.basename(path)}: {len(km)} trees of {len(lines)} parts; {st['sides']} sides reached, {st['uneven']} by unequal numbers; {st['pairs']} joined, {st['left']} left over ({st['over']} end past the side), {st['small']} too short to lay, {st['full']} pairs without room")
    print(f"   joints: worst bend {max(bends or [0]):.1f} deg; moved to the spot {1500*pc(sh,.5):.0f} m typical, {1500*max(sh or [0]):.0f} most | ends: nearest to a side {1500*min(tip or [0]):.0f} m")
    print(f"   touching another tree: {len(hit)}; tightest bend {over[0]:.1f} half widths, under 2: {sum(r < 2 for r in over)} | length {pc(km,.5):.1f} km typical, {pc(km,.9):.1f} one in ten, {km[-1]:.1f} longest, {ring} closed rings | {sum(1 for w in lines if w.get('root'))} limbs")
    return hit

def picture(out, results, roads=None):
    from PIL import Image, ImageDraw
    RGB = [(24,62,110),(96,160,96),(226,238,248),(150,142,134),(160,196,96),(60,130,190),(92,122,66),(214,196,140),(176,200,120)]
    Z = 150; ims = []
    for (bio, T, S, sides, lines, st), (x0, y0) in results:
        im = Image.new('RGB', (Z*8, Z*8)); d = ImageDraw.Draw(im); xy = lambda p: ((p[0]-x0)*Z, (p[1]-y0)*Z)
        for (c, r, k) in T: d.polygon([xy(centre(*z)) for z in tri(c, r, k)], fill=RGB[bio[(r*N+c)*2+k]])
        for a, b in S: d.line([xy(centre(*a)), xy(centre(*b))], fill=(255,255,255), width=1)
        for w in lines:
            for z, h in zip(w['line'], width(w, len(w['line']))):
                (x, y), q = xy(z), h*Z; d.ellipse([x-q, y-q, x+q, y+q], fill=(112,58,32))
        for w in (roads or {}).get(id(lines), []):
            for i in range(len(w['line'])-1): d.line([xy(w['line'][i]), xy(w['line'][i+1])], fill=(245,240,225), width=7)
        for w in lines:
            for e in (0, 1):
                x = w['ends'][e]
                if x and 'spot' in x: (a, b) = xy(x['spot']); d.ellipse([a-4, b-4, a+4, b+4], fill=(255,214,70))
                elif x and w['tips'][e]: (a, b) = xy(w['line'][0 if e == 0 else -1]); d.ellipse([a-4, b-4, a+4, b+4], fill=(230,50,50))
        ims.append(im)
    W = Image.new('RGB', (Z*8*len(ims)+8*(len(ims)-1), Z*8), 'white')
    for i, im in enumerate(ims): W.paste(im, (i*(Z*8+8), 0))
    W.save(out, optimize=True)

COST = {1: 1.6, 3: 5, 4: 1.2, 6: 2.5, 7: 1.4, 8: 1}
def network(path, seed, places=9):
    """places on land, joined by the cheapest ways through the triangles; a way already there is cheap,
    so roads run together.  This looks at the whole map, once: what a tile reads is only its sides."""
    import heapq
    bio = [int(v) for l in open(path) for v in l.split()]; cost = {}; S = {}
    for r in range(1, N-2):
        for c in range(1, N-2):
            for k in (0, 1):
                b = bio[(r*N+c)*2+k]
                if b not in COST: continue
                cost[(c, r, k)] = COST[b]; cs = tri(c, r, k)
                for i, j in ((0,1),(0,2),(1,2)): S.setdefault(tuple(sorted((cs[i], cs[j]))), []).append((c, r, k))
    nb = {}
    for sk, t in S.items():
        if len(t) == 2: nb.setdefault(t[0], []).append((t[1], sk)); nb.setdefault(t[1], []).append((t[0], sk))
    spots = sorted((k for k in nb if cost[k] < 1.5), key=lambda k: h01(seed, *k, 40))[:places]
    routes = {}; done = [spots[0]]; missed = 0
    for goal in spots[1:]:
        D = {goal: 0}; back = {}; Q = [(0, goal)]; end = None
        while Q:
            d, t = heapq.heappop(Q)
            if d > D[t]: continue
            if t in done or t in routes: end = t; break
            for n, sk in nb[t]:
                e = d + cost[n]
                if e < D.get(n, 1e9): D[n] = e; back[n] = (t, sk); heapq.heappush(Q, (e, n))
        if end is None: missed += 1; done.append(goal); continue
        t = end
        while t != goal:
            p, sk = back[t]
            for x in (t, p):
                if sk not in routes.setdefault(x, []): routes[x].append(sk)
            t = p
        done.append(goal)
    return routes, spots, missed

if __name__ == '__main__':
    res = []; roads = {}
    for i, f in enumerate(sys.argv[2:]):
        g = lay(f, i + 1); measure(f, *g[1:2], *g[3:6])
        net, places, missed = network(f, i + 1); q = lay(f, i + 1, net); st = q[5]; W = q[4]; roads[id(g[4])] = W
        ends = sum(1 for w in W for e in (0, 1) if w['ends'][e] and 'spot' not in w['ends'][e])
        bend = max(180 - math.degrees(math.acos(max(-1, min(1, sum((a['spot'][m]-A[m])*(a['spot'][m]-B[m]) for m in (0, 1)) / (math.dist(a['spot'], A)*math.dist(a['spot'], B))))))
                   for w in W for e in (0, 1) if w['ends'][e] and 'mate' in w['ends'][e] for a in [w['ends'][e]]
                   for A in [w['line'][1 if e == 0 else -2]] for v, h in [a['mate']] for B in [v['line'][1 if h == 0 else -2]])
        turn = sum(abs(math.remainder(math.atan2(c[1]-b[1], c[0]-b[0]) - math.atan2(b[1]-a[1], b[0]-a[0]), 2*math.pi)) for w in W for a, b, c in zip(w['line'], w['line'][1:], w['line'][2:])) * 57.3 / len(W)
        near = lambda w, v: min(math.dist(a, b) for a in w['line'] for b in v['line'])
        box = lambda w, v: math.dist(w['line'][20], v['line'][20]) < 2.5
        hit = [v for v in g[4] if any(box(w, v) and near(w, v) < HALF + 0.015 for w in W)]
        spots = {}
        for G in (g, q):
            for w in G[4]:
                for x in w['ends']:
                    if x and 'spot' in x: spots.setdefault(x['side'], set()).add((G is q, x['spot']))
        clash = sum(1 for v in spots.values() if any(a[0] != b[0] and math.dist(a[1], b[1]) < HALF + 0.015 for a in v for b in v))
        print(f"   ROADS {len(W)} parts between {len(places)} places ({missed} on land of their own): {st['pairs']} joined, {st['uneven']} sides unequal, {ends} ends at a line, {sum(1 for w in W if w.get('fork'))} forks, worst bend {bend:.1f} deg, {turn:.0f} deg of turning a triangle; {len(hit)} of {len(g[4])} trees lie over a road, {clash} of them at a side")
        near = [w['line'][0] for w in roads[id(g[4])]]
        best = max(((x, y) for x in range(2, 30, 2) for y in range(2, 26, 2)), key=lambda o: sum(o[0] < z[0] < o[0]+8 and o[1] < z[1] < o[1]+8 for z in near))
        res.append((g, best))
    if sys.argv[1] != '-': picture(sys.argv[1], res[:2], roads)
