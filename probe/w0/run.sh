#!/usr/bin/env bash
# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
# Probe W0 and W0b (plans/35).  Checks triangles/*.json, and that broken copies of it are refused;
# measures six seeds; draws worlds.png and borders.png.  About half a minute.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
loft borders.loft 1 2>/dev/null | tee "$tmp/set"      # builds its native cache once, before the parallel runs
grep -q 'no fault' "$tmp/set"
loft world.loft 1 > "$tmp/s1" 2>/dev/null
n=0
for e in 's/"rank": 70/"rank": 80/;biomes' 's/"ground": "sand"/"ground": "moss"/;biomes' \
         's/"gap": \[0.42, 0.58\]/"gap": []/;faces' 's/"via": \[{"b": [0-9.]*/"via": [{"b": 0.99/;trunks'; do
  n=$((n + 1)); cp -r ../../triangles "$tmp/bad$n"; sed -i "${e%;*}" "$tmp/bad$n/${e##*;}.json"
  if cmp -s "$tmp/bad$n/${e##*;}.json" "../../triangles/${e##*;}.json"; then echo "control $n changes nothing: fix it"; exit 1; fi
  loft borders.loft 1 "" "$tmp/bad$n" 2>/dev/null | tee "$tmp/why" | sed 's/^/control: /'; grep -q REFUSED "$tmp/why"
done
for s in 1 2 3 4 5 6; do loft world.loft $s "" steps > "$tmp/s$s" 2>/dev/null & done
loft world.loft 1 "$tmp/w1" >/dev/null 2>&1 & loft world.loft 3 "$tmp/w3" >/dev/null 2>&1 &
loft borders.loft 1 "$tmp/a" ../../triangles 14000 20000 >/dev/null 2>&1 &
loft borders.loft 3 "$tmp/b" ../../triangles 24000 6000 >/dev/null 2>&1 &
wait
cat "$tmp"/s?
for s in 1 2 3 4; do loft borders.loft $s "$tmp/t$s" ../../triangles tri >/dev/null 2>&1 & done; wait
PYTHONDONTWRITEBYTECODE=1 python3 trees.py trees.png "$tmp"/t[1-4]
PYTHONDONTWRITEBYTECODE=1 python3 puzzle.py puzzle.png "$tmp"/t[1-4]
PYTHONDONTWRITEBYTECODE=1 python3 crossings.py "$tmp"/t[1-4]
export PYTHONDONTWRITEBYTECODE=1; python3 spans.py write "$tmp"/t[1-4]
for s in 1 2 3 4; do loft --native-c heights.loft $s "$tmp/t$s.p" "$tmp/t$s.q" 0 0.2 >/dev/null 2>&1 & done; wait
python3 spans.py read "$tmp"/t[1-4] spans.png
real=../../../crawler/plans/1-ortler-worldgen-fixture/data     # the real map; without crawler beside this checkout its part is skipped
if [ -d "$real" ]; then
  SIDE=80 python3 unequal.py 1 40 & SIDE=80 python3 peaks.py $real & SIDE=80 python3 uplift.py $real & SIDE=80 python3 ice.py $real ice.png & python3 streams.py $real "$tmp"/t[1-4].h & python3 ridges.py $real "$tmp"/t[1-4].h & wait
fi
python3 draw.py worlds.png "$tmp/w1" "$tmp/w3"
python3 draw_borders.py borders.png "$tmp/a" "$tmp/b"
