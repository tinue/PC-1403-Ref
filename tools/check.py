#!/usr/bin/env python3
"""Validate the repository: headers, links, sizes, generated files, private paths.

    python3 tools/check.py

Exit code 1 if anything is an error. Size above 25 KB is only a warning.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refdocs import *
import index

WARN_KB, MAX_KB = 25, 50
EXEMPT_SIZE = set()
LINK = re.compile(r"\]\(([^)\s]+)\)")
PRIVATE = re.compile(r"~/(Development|SynologyDrive|Downloads)|/Users/|SynologyDrive|file://|Austausch")
SKILL = "SC61860"
errors, warns = [], []

def err(m): errors.append(m)

all_md = []
for dp, dn, fs in os.walk(ROOT):
    dn[:] = [d for d in dn if not d.startswith(".") and d not in ("node_modules", "_text", "_pages")]
    for f in fs:
        if f.endswith(".md"):
            all_md.append(os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, "/"))

for t in topics():
    if not os.path.exists(os.path.join(ROOT, t, "README.md")):
        err(f"{t}/: no README.md")
    for f in docs(t):
        title, h = header(read(f))
        for k in HEADER_KEYS:
            if k not in h: err(f"{f}: header line '{k}:' missing")
        if h.get("Status") and status_word(h["Status"]) not in STATUSES:
            err(f"{f}: Status '{h['Status'][:40]}' does not start with one of {STATUSES}")
        size = kb(f)
        if size > MAX_KB and f not in EXEMPT_SIZE: err(f"{f}: {size} KB > {MAX_KB} KB, split it")
        elif size > WARN_KB and f not in EXEMPT_SIZE: warns.append(f"{f}: {size} KB > {WARN_KB} KB")

for f in all_md:
    text = read(f)
    fence = False
    for n, ln in enumerate(text.split("\n"), 1):
        if ln.lstrip().startswith(("```", "~~~")): fence = not fence
        if PRIVATE.search(ln):
            err(f"{f}:{n}: private path in a public document: {ln.strip()[:80]}")
        if fence: continue
        for m in LINK.finditer(ln):
            tgt = m.group(1).split("#")[0]
            if not tgt or re.match(r"^[a-z]+:", tgt): continue
            p = os.path.normpath(os.path.join(os.path.dirname(os.path.join(ROOT, f)), tgt))
            if not os.path.exists(p): err(f"{f}:{n}: broken link {m.group(1)}")

# sources.yaml: the only file allowed to name the maintainer's local copies (`local:` lines)
src = os.path.join(ROOT, "sources", "sources.yaml")
ids = set()
if os.path.exists(src):
    for n, ln in enumerate(open(src, encoding="utf8"), 1):
        m = re.match(r"([A-Za-z0-9][A-Za-z0-9._-]*):\s*$", ln)   # top-level key = source ID
        if m: ids.add(m.group(1))
        if PRIVATE.search(ln):
            err(f"sources/sources.yaml:{n}: private path")
for f in all_md:
    for m in re.finditer(r"\[S:([A-Za-z0-9][A-Za-z0-9._-]*[A-Za-z0-9])", read(f)):
        if m.group(1) not in ids and m.group(1) not in ("ID", "id"): err(f"{f}: citation [S:{m.group(1)}] not in sources/sources.yaml")

if any((open(os.path.join(ROOT, r), encoding="utf8").read() if os.path.exists(os.path.join(ROOT, r)) else None) != t
       for r, t in index.render().items()):
    err("INDEX.md or a topic README table is stale: run tools/index.py")

ev = os.path.join(ROOT, "skills", SKILL, "evals.md")
if os.path.exists(ev):
    for m in re.finditer(r"`([A-Za-z0-9_./-]+\.md)`", open(ev, encoding="utf8").read()):
        if "/" in m.group(1) and not os.path.exists(os.path.join(ROOT, m.group(1))):
            err(f"skills/{SKILL}/evals.md: {m.group(1)} does not exist")

for w in warns: print("warning:", w)
for e in errors: print("error:", e)
print(f"{len(all_md)} Markdown files, {len(errors)} errors, {len(warns)} warnings")
sys.exit(1 if errors else 0)
