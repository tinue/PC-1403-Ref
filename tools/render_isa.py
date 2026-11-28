#!/usr/bin/env python3
"""Render CPU/data/sc61860-opcodes.csv into the tables of CPU/SC61860-Instruction-Set.md.

The tables sit between <!-- opcodes:alpha:begin/end --> and <!-- opcodes:matrix:begin/end --> markers; everything
else in the file is hand-written. Edit the CSV, never the generated tables.  Usage: python3 tools/render_isa.py
"""
import csv
import re
from pathlib import Path

REF = Path(__file__).resolve().parent.parent
CSV = REF / "CPU/data/sc61860-opcodes.csv"
DOC = REF / "CPU/SC61860-Instruction-Set.md"
SRC_ID = {"MLRM": "SHARP-1350-MLRM", "UTZ82": "UTZ82-ISA", "MAME": "MAME", "YT2FSG": "YT2FSG-ISA"}


def esc(s: str) -> str:
    return s.replace("|", "\\|")


def alpha(rows) -> str:
    out = ["| Mnemonic | Op | Bytes | Cycles | Flags C Z | Operation | Status | Aliases | Notes |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["mnemonic"] == "?", r["mnemonic"], r["op"])):
        if r["status"] == "unknown":
            continue
        mn = f"**{r['mnemonic']}**" + (f" {r['operand']}" if r["operand"] else "")
        out.append(f"| {mn} | `{r['op']}` | {r['bytes']} | {r['cycles']} | {r['flags'] or '?'} | "
                   f"{esc(r['operation'])} | {r['status']} | {esc(r['aliases'])} | {esc(r['notes'])} |")
    unknown = ", ".join(r["op"] for r in rows if r["status"] == "unknown")
    out.append("")
    out.append(f"Unknown (no source documents an effect): {unknown}.")
    return "\n".join(out)


def matrix(rows) -> str:
    cell = {}
    for r in rows:
        a = int(r["op"][:2], 16)
        b = int(r["op"][-2:], 16) if "-" in r["op"] else a
        for o in range(a, b + 1):
            name = r["mnemonic"] if r["status"] != "unknown" else "·"
            cell[o] = name + ("*" if r["status"] == "undoc" else "")
    out = ["| | " + " | ".join(f"x{l:X}" for l in range(16)) + " |", "|---" * 17 + "|"]
    for hi in range(16):
        out.append(f"| **{hi:X}x** | " + " | ".join(cell.get(hi * 16 + lo, "·") for lo in range(16)) + " |")
    return "\n".join(out)


def splice(text: str, name: str, body: str) -> str:
    pat = re.compile(rf"(<!-- opcodes:{name}:begin -->\n)(?:.*?\n)?(<!-- opcodes:{name}:end -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"marker opcodes:{name} missing in {DOC}")
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)


def main() -> None:
    rows = list(csv.DictReader(CSV.open()))
    text = DOC.read_text()
    text = splice(text, "matrix", matrix(rows))
    text = splice(text, "alpha", alpha(rows))
    DOC.write_text(text)
    print(f"rendered {len(rows)} rows into {DOC.relative_to(REF.parent)}")


if __name__ == "__main__":
    main()
