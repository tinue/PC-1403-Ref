"""Shared helpers for the tools in this folder (standard library only)."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NON_TOPIC = {"tools", "skills", "sources", "node_modules", "_text", "_pages"}
STATUSES = ("draft", "cited", "ROM-verified", "emulator-verified")
HEADER_KEYS = ("Summary", "Scope", "Sources", "Status")

def topics():
    """Topic folders: every top-level folder except tools/skills/sources and hidden ones."""
    out = []
    for n in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, n)
        if os.path.isdir(p) and n not in NON_TOPIC and not n.startswith("."):
            out.append(n)
    return out

def docs(topic):
    """Reference documents of a topic, as repo-relative paths (README.md excluded, subfolders included)."""
    res = []
    base = os.path.join(ROOT, topic)
    for dp, _, fs in os.walk(base):
        for f in sorted(fs):
            if f.endswith(".md") and f != "README.md":
                res.append(os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, "/"))
    return sorted(res)

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

def header(text):
    """(title, {Summary, Scope, Sources, Status}) from the first lines of a document."""
    lines = text.split("\n")
    title = lines[0][2:].strip() if lines and lines[0].startswith("# ") else ""
    h = {}
    for ln in lines[1:14]:
        m = re.match(r"^(Summary|Scope|Sources|Status):\s*(.*)$", ln)
        if m:
            h[m.group(1)] = m.group(2).strip()
    return title, h

FAMILY = {"PC-125x-126x": "125x/126x", "PC-1350-1360": "1350/1360", "PC-140x": "140x", "PC-14x5-1475": "14x5/1475"}

def machines(rel):
    """Model family of a document, from its folder: one of FAMILY's values, or 'all' (CPU, Shared, Family)."""
    return FAMILY.get(rel.split("/")[0], "all")

def status_word(status):
    """The status keyword at the start of a Status line (a remark may follow)."""
    m = re.match(r"[A-Za-z-]+", status or "")
    return m.group(0) if m else ""

def kb(rel):
    return max(1, round(os.path.getsize(os.path.join(ROOT, rel)) / 1024))
