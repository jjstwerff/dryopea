#!/usr/bin/env python3
# Copyright (c) 2026 Jurjen Stellingwerff
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Put pictures on the page in build/show, in place of all that were there.

    scripts/show.py "what this shows" picture.png "caption" [picture.png "caption" ...]

Each stands with the time it was made.  Serve the page with
    python3 -m http.server 8035 --bind <this machine's address> --directory build/show
"""
import html, pathlib, shutil, sys, time

out = pathlib.Path(__file__).resolve().parent.parent / "build" / "show"
title, rest = sys.argv[1], sys.argv[2:]
pics = [(pathlib.Path(p), c) for p, c in zip(rest[::2], rest[1::2])]
if len(rest) % 2 or not pics or not all(p.is_file() for p, _ in pics):
    sys.exit(__doc__)
new = out.with_name("show.new")
shutil.rmtree(new, ignore_errors=True)
new.mkdir(parents=True)
figures = ""
for n, (p, c) in enumerate(pics, 1):
    made = p.stat().st_mtime
    name = f"{n:02}-{time.strftime('%H%M%S', time.localtime(made))}{p.suffix}"
    shutil.copy2(p, new / name)
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(made))
    figures += (f'<figure><a href="{name}"><img src="{name}" alt="{html.escape(c, True)}"></a>'
                f"<figcaption><b>{n}.</b> {html.escape(c)}<br><time>{stamp}</time></figcaption></figure>")
(new / "index.html").write_text(
    '<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
    "<title>dryopea pictures</title><style>body{font:16px system-ui;margin:1.5rem;background:#1c1f1d;color:#e6e8e4}"
    "div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:1rem}figure{margin:0}"
    "img{width:100%;height:auto}figcaption,p{color:#b4bab0}time{color:#e6e8e4}</style>"
    f"<h1>dryopea pictures</h1><p>{html.escape(title)}</p><div>{figures}</div></html>")
# The folder itself stays: a server may be standing in it.
out.mkdir(exist_ok=True)
for old in out.iterdir():
    old.unlink()
for f in new.iterdir():
    f.rename(out / f.name)
new.rmdir()
