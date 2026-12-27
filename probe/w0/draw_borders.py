# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Draw borders.loft's samples (left: straight triangles; right: contested, with cliffs and trunks)
and say how far the biome borders lie from any side of the straight ones."""
import sys
import numpy as np
from PIL import Image
N = 240
RGB = np.array([[24,62,110],[96,160,96],[226,238,248],[150,142,134],[160,196,96],[60,130,190],[92,122,66],[214,196,140],[176,200,120]], float)
def edge(b):
    e = np.zeros(b.shape, bool)
    e[:, 1:] |= b[:, 1:] != b[:, :-1]; e[1:] |= b[1:] != b[:-1]
    return e
def grow(e):
    g = e.copy()
    g[1:] |= e[:-1]; g[:-1] |= e[1:]; g[:, 1:] |= e[:, :-1]; g[:, :-1] |= e[:, 1:]
    return g
rows = []
for f in sys.argv[2:]:
    a = np.loadtxt(f, dtype=int).reshape(N, N, 3)
    s, c, m = a[..., 0], a[..., 1], a[..., 2]
    es, ec = edge(s), edge(c)
    d, g, k = np.full(s.shape, 40), es, 0
    while k < 40:
        d[g & (d == 40)] = k; g = grow(g); k += 1
    q = np.percentile(d[ec], [25, 50, 75]) * 15000 / N
    print(f"a contested border lies {q[0]:.0f} / {q[1]:.0f} / {q[2]:.0f} m (quartiles) from the straight ones; "
          f"cells changed hands {100 * (s != c).mean():.0f}%; faces {(m == 1).sum()}, ways up {(m == 3).sum()}, trunks {(m == 2).sum()}")
    right = RGB[c].copy()
    right[m == 1] = (40, 34, 34); right[m == 3] = (240, 190, 60); right[m == 2] = (122, 62, 34)
    rows += [np.hstack([RGB[s], np.full((N, 6, 3), 255.0), right]), np.full((6, 2 * N + 6, 3), 255.0)]
im = np.vstack(rows[:-1])
Image.fromarray(im.astype('uint8')).resize((im.shape[1] * 2, im.shape[0] * 2), 0).save(sys.argv[1])
