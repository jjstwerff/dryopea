# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Probe W0i (plans/35): the seeded worlds beside the real map round the Ortler (crawler's fixture).
usage: ortler.py picture <data folder> before after out.png | ortler.py write|read <fixture data folder> triangles-file...   (heights.loft runs between, on file.v)"""
import sys, math
import numpy as np
R = 1500; V = R * math.sqrt(3) / 2; SEAT = R * 1.02
def nbs(c, r): return [(c-1, r), (c+1, r)] + [(c + d - 1 + (r & 1), r + s) for s in (-1, 1) for d in (0, 1)]
def drops(h, land):
    out = []; steep = []
    for r in range(h.shape[0]):
        for c in range(h.shape[1]):
            if not land[r, c]: continue
            d = [abs(h[r, c] - h[y, x]) for x, y in nbs(c, r) if 0 <= x < h.shape[1] and 0 <= y < h.shape[0] and land[y, x]]
            if len(d) > 3: out.append(max(d)); steep.append(sum(x > 60 for x in d))
    return np.array(out), np.array(steep)
def blend(h, x, y):
    """what the coarse cells alone say, as hex_terrain blends them"""
    r0 = np.round(y / V).astype(int); W = np.zeros(len(x)); Z = np.zeros(len(x))
    for dr in (-1, 0, 1):
        r = r0 + dr; off = .5 * (r & 1); c0 = np.floor(x / R - off).astype(int)
        for dc in (-1, 0, 1, 2):
            c = c0 + dc; d2 = (x - (c + off) * R) ** 2 + (y - r * V) ** 2; w = np.where(d2 < SEAT ** 2, (1 - d2 / SEAT ** 2) ** 2, 0)
            W += w; Z += w * h[np.clip(r, 0, h.shape[0]-1), np.clip(c, 0, h.shape[1]-1)]
    return Z / W
P = lambda a: ' '.join(f"{v:6.0f}" for v in np.percentile(a, (10, 50, 90, 99)))
BANDS = [(-1e9, 0), (0, 700), (700, 1500), (1500, 2150), (2150, 2500), (2500, 2970), (2970, 1e9)]
def shares(h): return ' '.join(f"{100*np.mean((h >= a) & (h < b)):5.0f}" for a, b in BANDS)
def far(h, land, k):
    """height range within k cells"""
    return np.array([np.ptp(h[max(0,r-k):r+k+1, max(0,c-k):c+k+1][land[max(0,r-k):r+k+1, max(0,c-k):c+k+1]]) for r in range(k, h.shape[0]-k, 2) for c in range(k, h.shape[1]-k, 2) if land[r, c]])

def picture(d, before, after, out):
    """30 km of each, lit from the north-west, one colour scale: the real map, the game's, and the proposal"""
    from PIL import Image, ImageDraw
    n = 200; G = 30000 / n; m = np.load(d + '/ortler_trimesh.npz', allow_pickle=False); v = m['verts']; mh = m['height'].astype(float); px = 480
    def paint(h, gx, gy):
        ramp = [(0, (70, 120, 70)), (700, (110, 150, 80)), (1500, (90, 125, 70)), (2150, (150, 170, 100)), (2500, (150, 142, 132)), (2970, (225, 232, 240)), (4500, (255, 255, 255)), (9000, (255, 120, 120))]
        light = np.clip(.62 + .5 * (gx + gy) / np.sqrt(2) / np.sqrt(1 + gx**2 + gy**2) * 1.3, .15, 1.25)
        return np.stack([np.clip(np.interp(h, [k[0] for k in ramp], [k[1][c] for k in ramp]) * light, 0, 255) for c in range(3)], -1).astype('uint8')
    im = Image.new('RGB', (px, px)); dr = ImageDraw.Draw(im)
    for t in m['tris'].reshape(-1, 3):
        a, b, c = v[t]; ha, hb, hc = mh[t]; M = np.array([b - a, c - a])
        if abs(np.linalg.det(M)) < 1: continue
        gx, gy = np.linalg.solve(M, [hb - ha, hc - ha]); col = paint(np.array([(ha + hb + hc) / 3]), np.array([gx]), np.array([gy]))[0]
        dr.polygon([((p[0] - 15000) / 30000 * px, (p[1] - 10000) / 30000 * px) for p in (a, b, c)], fill=tuple(int(k) for k in col))
    W = Image.new('RGB', (px * 3 + 16, px), 'white'); W.paste(im, (0, 0))
    for i, f in enumerate((before, after)):
        h = np.array([float(l.split()[0]) for l in open(f)]).reshape(n, n); gy, gx = np.gradient(h, G); W.paste(Image.fromarray(paint(h, gx, gy)).resize((px, px), Image.BICUBIC), ((i + 1) * (px + 8), 0))
    W.save(out, optimize=True)

if __name__ == '__main__':
    if sys.argv[1] == 'picture': picture(*sys.argv[2:]); sys.exit()
    d = sys.argv[2]; z = np.load(d + '/ortler_hexes.npz', allow_pickle=False); m = np.load(d + '/ortler_trimesh.npz', allow_pickle=False); real = z['h'].astype(float)
    v = m['verts']; mh = m['height'].astype(float); lo = v.min(0); 
    ours = [np.array([float(l) for l in open(f + '.h')]).reshape(40, 40) for f in sys.argv[3:]]
    if sys.argv[1] == 'write':
        rng = np.random.default_rng(1); p = rng.uniform((4000, 4000), (54000, 46000), (6000, 2))
        for f in sys.argv[3:]: open(f + '.v', 'w').write(''.join(f"{x:.1f} {y:.1f}\n" for x, y in p))
        sys.exit()
    print('share of cells, %       <0  <700 <1500 <2150 <2500 <2970  more')
    print('the real map        ', shares(real))
    for i, h in enumerate(ours): print(f'world {i+1}             ', shares(h))
    print('height, by drop to the steepest neighbour (10, 50, 90, 99 in 100) and steep neighbours of six')
    a, s = drops(real, real > 0); print('the real map        ', P(a), f'  {s.mean():.1f}')
    for i, h in enumerate(ours): a, s = drops(h, h > 0); print(f'world {i+1}, land       ', P(a), f'  {s.mean():.1f}'); a, s = drops(h, h > 700); print(f'world {i+1}, over 700 m ', P(a), f'  {s.mean():.1f}')
    print('height range within 1, 3, 6 cells, median'); 
    print('the real map        ', [int(np.median(far(real, real > 0, k))) for k in (1, 3, 6)])
    for i, h in enumerate(ours): print(f'world {i+1}, over 700 m ', [int(np.median(far(h, h > 700, k))) for k in (1, 3, 6)])
    # the detail between the cells: the real one against ours.  The mesh is the map's middle 40 x 40 cells
    cc = [(c, r) for c, r in m['hexcr']]; tri = m['tris']; best = None
    for c0 in range(18, 23):
        for r0 in range(18, 23, 2):
            x = v[:, 0] + c0 * R; y = v[:, 1] + r0 * V
            e = np.median(np.abs(blend(real, x, y) - mh)); best = min(best or (e, 0, 0), (e, c0, r0))
    print('mesh laid at cell', best[1:], f'middle error {best[0]:.0f} m; spacing', round(float(np.median([np.linalg.norm(v[t[0]] - v[t[1]]) for t in tri.reshape(-1, 3)[:500]]))), 'm')
    x = v[:, 0] + best[1] * R; y = v[:, 1] + best[2] * V; off = mh - blend(real, x, y)
    print('detail over the blended cells (1, 10, 50, 90, 99 in 100) and highest point')
    print('the real map        ', ' '.join(f"{q:6.0f}" for q in np.percentile(off, (1, 10, 50, 90, 99))), '  highest', int(mh.max()), 'of cells', int(real.max()))
    for i, (f, h) in enumerate(zip(sys.argv[3:], ours)):
        p = np.array([[float(k) for k in l.split()] for l in open(f + '.v')]); q = np.array([float(l.split()[0]) for l in open(f + '.w')]); b = blend(h, p[:, 0], p[:, 1]); on = b > 700
        print(f'world {i+1}, over 700 m ', ' '.join(f"{k:6.0f}" for k in np.percentile((q - b)[on], (1, 10, 50, 90, 99))), '  highest', int(q.max()), 'of cells', int(h.max()))
