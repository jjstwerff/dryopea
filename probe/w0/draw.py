# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Draw world.loft's samples: left the ground, right the triangle biomes (dark red: holds cliff faces)."""
import sys
import numpy as np
from PIL import Image
RGB = np.array([[24,62,110],[214,196,140],[226,238,248],[70,140,190],[150,142,134],[150,186,96],[84,130,72],[170,196,110]], float)
out = []
for f in sys.argv[2:]:
    a = np.loadtxt(f).reshape(240, 240, 4)
    h, wet, b, st = a[..., 0], a[..., 1], a[..., 2].astype(int), a[..., 3]
    gy, gx = np.gradient(np.maximum(h, 0), 200.0, 237.5)
    sh = np.clip(0.95 - 1.1 * (gx + gy), 0.45, 1.35)[..., None]
    land = np.select([h < 120, h < 1100, h < 2150, h < 2500, h < 2970], [7, 6, 6, 5, 4], 2)
    g = RGB[land] * sh
    g[wet > 0] = (60, 120, 180)
    g[(wet == 2) | (h <= 0)] = RGB[0]
    t = RGB[b].copy()
    t[st > 0] = t[st > 0] * 0.55 + np.array([120, 30, 20]) * 0.45
    out.append(np.hstack([g, np.full((240, 6, 3), 255.0), t]))
im = np.vstack([out[0], np.full((6, 486, 3), 255.0)] + out[1:])
Image.fromarray(np.clip(im, 0, 255).astype('uint8')).resize((im.shape[1] * 2, im.shape[0] * 2), 0).save(sys.argv[1])
