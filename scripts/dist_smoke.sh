#!/usr/bin/env bash
# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
#
# Does the download run?  Unpacks what scripts/dist.sh made somewhere else, starts it by its
# starter with no loft in reach, and waits for a line of its output.
#
#   scripts/dist_smoke.sh                  # until it has landed in its world
#   scripts/dist_smoke.sh "editor open"    # until its window is open (needs a display with GL)
set -euo pipefail
cd "$(dirname "$0")/.."
want="${1:-landed in}"
tmp=$(mktemp -d)
pid=""
trap '[ -z "$pid" ] || kill "$pid" 2>/dev/null || true; rm -rf "$tmp" 2>/dev/null || true' EXIT
shopt -s nullglob
packs=(dist/dryopea-*.tar.gz dist/dryopea-*.zip)
[ ${#packs[@]} -eq 1 ] || { echo "smoke: ${#packs[@]} downloads in dist/, not 1" >&2; exit 1; }
case "${packs[0]}" in
  *.zip) 7z x -bso0 -o"$tmp" "${packs[0]}"; cd "$tmp"/dryopea-*; set -- cmd //c dryopea.bat world=1 ;;
  *)     tar -xzf "${packs[0]}" -C "$tmp"; cd "$tmp"/dryopea-*
         for s in dryopea.command dryopea.sh; do [ ! -f $s ] || set -- env -i HOME="$tmp" PATH=/usr/bin:/bin ${DISPLAY:+DISPLAY="$DISPLAY"} ${XAUTHORITY:+XAUTHORITY="$XAUTHORITY"} "./$s" world=1; done ;;
esac
"$@" > "$tmp/log" 2>&1 &
pid=$!
for _ in $(seq 1 120); do
  if grep -q "$want" "$tmp/log"; then cat "$tmp/log"; echo "smoke: ok, '$want'"; exit 0; fi
  kill -0 "$pid" 2>/dev/null || break
  sleep 1
done
if grep -q "$want" "$tmp/log"; then cat "$tmp/log"; echo "smoke: ok, '$want'"; exit 0; fi
cat "$tmp/log" >&2
echo "smoke: FAILED, never said '$want'" >&2
exit 1
