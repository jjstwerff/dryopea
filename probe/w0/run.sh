#!/usr/bin/env bash
# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
# Probe W0: six seeds side by side, with what one map sees; then two of them drawn (worlds.png).
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
loft world.loft 1 > "$tmp/s1"            # builds the native cache once, before the parallel runs
for s in 1 2 3 4 5 6; do loft world.loft $s "" steps > "$tmp/s$s" 2>/dev/null & done; wait
cat "$tmp"/s?
loft world.loft 1 "$tmp/w1" >/dev/null 2>&1 & loft world.loft 3 "$tmp/w3" >/dev/null 2>&1 & wait
python3 draw.py worlds.png "$tmp/w1" "$tmp/w3"
