# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0e (plans/35): the robots' mines and factories, joined by rail and road over the triangles.
Routes come first, so every side knows what crosses it; then a triangle type is looked up.  Asks how
many types that takes, and how steep a railway must be allowed to be for every mine to be joined.
usage: puzzle.py out.png triangles-file...   (each with its .h of cell heights beside it)"""
import sys, heapq, itertools, math
from collections import Counter
from trees import N, centre, tri, h01, lerp, curve, unit, H
WET = {0, 5}; FLAT = {4, 7, 8}; STEEP = {3, 6}
SIDE = ((0, 1), (0, 2), (1, 2))

def world(path):
    bio = [int(v) for l in open(path) for v in l.split()]; hs = [float(v) for v in open(path + '.h')]
    T = {}; S = {}
    for r in range(1, N-2):
        for c in range(1, N-2):
            for k in (0, 1):
                b = bio[(r*N+c)*2+k]; cs = tri(c, r, k)
                if b in WET: continue
                T[(c, r, k)] = (b, sum(max(0, hs[z[1]*N+z[0]]) for z in cs)/3)
                for i, j in SIDE: S.setdefault(tuple(sorted((cs[i], cs[j]))), []).append((c, r, k))
    nb = {t: [] for t in T}
    for sk, t in S.items():
        if len(t) == 2: nb[t[0]].append((t[1], sk)); nb[t[1]].append((t[0], sk))
    return bio, T, nb

MID = 1500 * 2 * H / 3 * 1.0                # metres from one triangle's middle to the next: 866
PLAIN = 0.12; LOOPS = 3                     # a railway's own grade; a climbing piece lays its line in loops, this much longer
def climbs(T, a, b): return abs(T[a][1] - T[b][1]) / MID > PLAIN
def route(T, nb, goal, stop, laid, grade, rail):
    """the cheapest way from goal to any of `stop`; a railway pays for turning twice the same way"""
    Q = [(0, 0, goal, None, 0)]; D = {}; back = {}; n = 0
    while Q:
        d, _, t, came, bent = heapq.heappop(Q); key = (t, came, bent)
        if key in D: continue
        D[key] = d
        if t in stop and t != goal: return key, back
        for m, sk in nb[t]:
            if sk == came: continue
            g = abs(T[t][1] - T[m][1]) / MID
            if g > grade: continue
            turn = 0
            if came:                                          # which way round the shared cell it turns
                hub = (set(came) & set(sk)).pop(); a = [z for z in came if z != hub][0]; b = [z for z in sk if z != hub][0]
                (x, y), (p, q), (u, v) = centre(*hub), centre(*a), centre(*b); turn = 1 if (p-x)*(v-y)-(q-y)*(u-x) > 0 else -1
            loop = 4 if rail and g > PLAIN else 0
            cost = loop * (sk not in laid) + (0.15 if sk in laid else 1) * (1 + 6 * g / grade) + (3 if rail and turn and turn == bent else 0)
            nk = (m, sk, turn)
            if nk not in D:
                n += 1; heapq.heappush(Q, (d + cost, n, m, sk, turn))
                if nk not in back or back[nk][0] > d + cost: back[nk] = (d + cost, key)
    return None, back

def connect(T, nb, seed, grade, mines, works, rail):
    laid = set(); missed = 0; far = []
    for i, m in enumerate(mines if rail else mines + works):
        # a mine goes to any factory or to a line already leading there; factories are joined in turn
        stop = set(works) if rail else set((mines + works)[:i])
        if not stop: continue
        end, back = route(T, nb, m, stop, laid, grade, rail)
        if end is None: missed += 1; continue
        k = end; n = 0
        while k[1]: laid.add(k[1]); n += 1; k = back[k][1]
        far.append(n)
    return laid, missed, far

def sites(T, nb, seed, n, kinds, salt, apart, taken=()):
    out = []
    for t in sorted((t for t in T if T[t][0] in kinds and nb[t]), key=lambda t: h01(seed, *t, salt)):
        if all(math.dist(centre(*t[:2]), centre(*o[:2])) > apart for o in [*out, *taken]): out.append(t)
        if len(out) == n: break
    return out

def reach(T, nb, works, grade):
    """the triangles a line of this grade can come to from a factory"""
    seen = set(works); Q = list(works)
    for t in Q:
        for m, _ in nb[t]:
            if m not in seen and abs(T[t][1] - T[m][1]) / MID <= grade: seen.add(m); Q.append(m)
    return seen

def types(T, rails, roads, mines, works):
    C = Counter()
    for t in T:
        cs = tri(*t); sd = [tuple(sorted((cs[i], cs[j]))) for i, j in SIDE]
        have = tuple(sorted((s in roads) + 2 * (s in rails) for s in sd)); mid = 'mine' if t in mines else 'factory' if t in works else ''
        if any(have) or mid: C[(have, mid)] += 1
    return C

def needed():
    """every type a map can ask for: a network that crosses only one side must have a place inside"""
    out = []
    for have in itertools.combinations_with_replacement(range(4), 3):
        ends = any(sum(1 for h in have if h & bit) == 1 for bit in (1, 2))
        if any(have) and not ends: out.append((have, ''))
        if any(have): out += [(have, 'mine'), (have, 'factory')]
    return out

if __name__ == '__main__':
    need = needed(); used = Counter(); shots = []
    print(f"types a map of roads and railways can ask for: {len(need)} — {sum(1 for n in need if not n[1])} without a place, {sum(1 for n in need if n[1] == 'mine')} round a mine, {sum(1 for n in need if n[1] == 'factory')} round a factory")
    for i, f in enumerate(sys.argv[2:]):
        bio, T, nb = world(f); seed = i + 1
        works = sites(T, nb, seed, 5, FLAT, 61, 6); mines = sites(T, nb, seed, 14, STEEP, 62, 2.5, works)
        row = []
        for g in (.04, .08, .12, .16, .31, 9):
            _, miss, far = connect(T, nb, seed, g, mines, works, True); row.append(f"{f'{g:.0%}' if g < 1 else 'any'}: {len(mines)-miss}")
        print(f"{f.split('/')[-1]}: mines set anywhere steep, of {len(mines)} joined at a steepest grade of  " + ', '.join(row))
        for name, g in (('plain pieces only', PLAIN), ('with climbing pieces', PLAIN * LOOPS)):
            ok = reach(T, nb, works, g); steep = [t for t in T if T[t][0] in STEEP]
            mines = sites({t: T[t] for t in T if t in ok}, nb, seed, 14, STEEP, 62, 2.5, works)
            rails, miss, far = connect(T, nb, seed, g, mines, works, True); far.sort()
            sharp = {t for t in T for m, sk in nb[t] if sk in rails and climbs(T, t, m)}; on = {t for t in T for m, sk in nb[t] if sk in rails}
            print(f"   {name}: {100*sum(t in ok for t in steep)/len(steep):.0f}% of the steep land can hold a mine; {len(mines)} set there, {miss} not joined; {far[len(far)//2] if far else 0} triangles to its factory typical, {far[-1] if far else 0} most; {len(sharp)} of {len(on)} triangles climb")
        roads, lost, _ = connect(T, nb, seed, PLAIN * LOOPS, mines, works, False)
        C = types(T, rails, roads, set(mines), set(works)); used += C; far.sort()
        bad = [k for k in C if k not in need and k[0] != (0, 0, 0)]
        print(f"   roads miss {lost} (factories on land of their own); {len(C)} types used, {len(bad)} not in the list")
        shots.append((bio, T, rails, roads, mines, works))
    n = sum(used.values()); top = used.most_common()
    print(f"all together {len([k for k in used if k in need])} of the {len(need)} types used; the commonest 10 make up {100*sum(v for _, v in top[:10])/n:.0f}%")
    if sys.argv[1] == '-': sys.exit()
    from PIL import Image, ImageDraw
    RGB = [(24,62,110),(96,160,96),(226,238,248),(150,142,134),(160,196,96),(60,130,190),(92,122,66),(214,196,140),(176,200,120)]
    Z = 60; W = Image.new('RGB', (2*Z*20+8, Z*17), 'white')
    for m, (bio, T, rails, roads, mines, works) in enumerate(shots[:2]):
        best = max(((x, y) for x in range(0, 20, 2) for y in range(0, 18, 2)), key=lambda o: sum(o[0] < centre(*s[0])[0] < o[0]+20 and o[1] < centre(*s[0])[1] < o[1]+17 for s in rails))
        im = Image.new('RGB', (Z*20, Z*17)); d = ImageDraw.Draw(im); xy = lambda p: ((p[0]-best[0])*Z, (p[1]-best[1])*Z)
        for r in range(N-1):
            for c in range(1, N-1):
                for k in (0, 1): d.polygon([xy(centre(*z)) for z in tri(c, r, k)], fill=RGB[bio[(r*N+c)*2+k]], outline=(120,140,110))
        for net, off, col, wide in ((roads, .36, (245,240,225), 5), (rails, .62, (30,30,34), 5)):
            for t in T:
                cs = tri(*t); on = [tuple(sorted((cs[i], cs[j]))) for i, j in SIDE]; on = [s for s in on if s in net]
                if not on: continue
                mid = tuple(sum(centre(*z)[a] for z in cs)/3 for a in (0, 1)); q = [lerp(centre(*s[0]), centre(*s[1]), off) for s in on]
                hub = mid if len(on) != 2 or t in mines or t in works else lerp(*q, .5)
                for p in q: d.line([xy(p), xy(hub)], fill=col, width=wide)
        for s, col in ((mines, (225,70,40)), (works, (250,205,60))):
            for t in s:
                (x, y) = xy(tuple(sum(centre(*z)[a] for z in tri(*t))/3 for a in (0, 1))); d.rectangle([x-9, y-9, x+9, y+9], fill=col, outline=(20,20,20), width=2)
        W.paste(im, (m*(Z*20+8), 0))
    W.save(sys.argv[1], optimize=True)
