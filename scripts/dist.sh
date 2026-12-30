#!/usr/bin/env bash
# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
#
# The game as a download: dist/dryopea-<system>.tar.gz (a .zip on Windows), which runs where it
# is unpacked, with no loft and no compiler.  Builds for the system it runs on.
#
#   scripts/dist.sh            # or: make dist
#
# `--static` links the native libraries in.  The data goes beside the program, because the
# game reads it from the folder it runs in (`#cwd`); the starter goes there first.
set -euo pipefail
cd "$(dirname "$0")/.."
LOFT="${LOFT_BIN:-loft}"
export LOFT_PER_FILE=0      # loft#3233, as in the Makefile

exe=""
case "$(uname -s)" in
  Darwin) system="macos-$(uname -m)"; start=dryopea.command
          export MACOSX_DEPLOYMENT_TARGET="${MACOSX_DEPLOYMENT_TARGET:-13.0}" ;;
  Linux)  system="linux-$(uname -m)"; start=dryopea.sh ;;
  MINGW*|MSYS*|CYGWIN*) system="windows-x86_64"; start=dryopea.bat; exe=.exe ;;
  *) echo "dist: no starter for $(uname -s)" >&2; exit 2 ;;
esac

out="dist/dryopea-$system"
rm -rf "$out" "$out.tar.gz" "$out.zip" dist/build
mkdir -p "$out"
"$LOFT" --no-warnings --ship --static --out dist/build src/main.loft
[ -f "dist/build/main$exe" ] || { echo "dist: loft wrote no program" >&2; ls -la dist/build >&2; exit 1; }
mv "dist/build/main$exe" "$out/dryopea-game$exe"
# What could not be linked in goes along.
cp -R dist/build/. "$out/"
rm -rf dist/build
cp -R examples assets triangles maps "$out/"
[ ! -f LICENSE ] || cp LICENSE "$out/"

if [ "$start" = dryopea.bat ]; then
  printf '@echo off\r\ncd /d "%%~dp0"\r\nif "%%~1"=="" (dryopea-game.exe world=1) else (dryopea-game.exe %%*)\r\n' > "$out/$start"
else
  cat > "$out/$start" <<'S'
#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ $# -gt 0 ] || set -- world=1
exec ./dryopea-game "$@"
S
  chmod +x "$out/$start"
fi

cat > "$out/README.txt" <<R
dryopea, $system
commit $(git rev-parse HEAD 2>/dev/null || echo unknown)
built with $("$LOFT" --version 2>/dev/null | head -1)

Start $start.  It opens world 1; another world is another number:
  $start world=7
W/S lean forward and back, A/D turn, hold Shift to boost, Esc leaves.
Making a world takes some seconds before the window opens.
What the game saves is written in this folder.
R
[ "$exe" = "" ] || sed -i 's/$/\r/' "$out/README.txt"

# An archive of its own: a workflow's artifact forgets which files may be run.
if [ "$exe" = "" ]; then tar -czf "$out.tar.gz" -C dist "dryopea-$system"; echo "dist: $out.tar.gz"
else (cd dist && 7z a -bso0 "dryopea-$system.zip" "dryopea-$system"); echo "dist: $out.zip"; fi
