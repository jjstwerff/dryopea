"""show.py ground.png out.png seed x0 y0 metres-a-pixel : lays what places.py made over a map (x0, y0 in metres)"""
import sys, json
from PIL import Image, ImageDraw
src, out, seed, x0, y0, st = sys.argv[1], sys.argv[2], sys.argv[3], *map(float, sys.argv[4:7]); Z = 2
im = Image.open(src).convert('RGB'); st /= Z; im = im.resize((im.width*Z, im.height*Z), Image.LANCZOS); d = ImageDraw.Draw(im)
P = json.load(open(f'p{seed}.json')); xy = lambda p: ((p[0]*1500-x0)/st, (p[1]*1500-y0)/st); big = st < 60
for l, w in P['trees']:
    for (a, b, f) in zip(l, l[1:], w): d.line([xy(a), xy(b)], fill=(44, 62, 34) if not big else (92, 58, 34), width=max(Z if not big else 3, round(f*3000/st)))
for k, c, w in (('road', (250, 240, 205), 2), ('rail', (28, 26, 30), 2), ('tunnel', (200, 60, 170), 2)):
    for l in P[k]: d.line([xy(p) for p in l], fill=c, width=w*Z if big else 3, joint='curve')
for k, c in (('mines', (226, 70, 40)), ('works', (252, 208, 60))):
    for p in P[k]: x, y = xy(p); s = 7 if not big else 14; d.rectangle([x-s, y-s, x+s, y+s], fill=c, outline=(20, 20, 20), width=2)
im.save(out, optimize=True)
