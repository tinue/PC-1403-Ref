#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["xlrd"]
# ///
"""Compare the SC61860 opcode tables of several sources, opcode by opcode.

Sources (all read from the NAS / repo, nothing is downloaded):
  MLRM    CPU/data/mlrm-opcodes.csv   Sharp PC-1350 ML Reference Manual appendix (transcribed)
  UTZ82   utz82 SC61860-Instruction-Set README (markdown table)
  MAME    MAME scdasm.cpp disassembler table
  YT2FSG  yt2fsg opcode matrix (.xls)

Prints one line per opcode where the sources disagree on mnemonic, length or cycles, plus a coverage summary.
Usage: uv run --script tools/isa_diff.py [--all] [--markdown]
"""
from __future__ import annotations
import os

import argparse
import csv
import re
from pathlib import Path

import xlrd

REF = Path(__file__).resolve().parent.parent
NAS = Path(os.environ["SHARP_NAS"]) / "SC61860" if "SHARP_NAS" in os.environ else Path.home() / "SynologyDrive/Dokumente/PDF/Vintage/Sharp/SC61860"
UTZ82 = NAS / "PC-140x/web/utz82_SC61860-Instruction-Set_README.md"
MAME = NAS / "CPU-and-General/tools/MAME_sc61860_cpu_src/scdasm.cpp"
YT2FSG = NAS / "CPU-and-General/SC61860_Instruction_Set_Stankovic_yt2fsg.xls"
MLRM = REF / "CPU/data/mlrm-opcodes.csv"

# Synonyms used across sources; normalise to the Sharp (MLRM) name where Sharp names one.
SYN = {"PTC": "CASE1", "DTC": "CASE2", "ETC": "CASE2", "CASE": "CASE2", "SET": "CASE1", "IPXL": "CUP",
       "IPXH": "CDN", "READM": "MVMP", "READ": "LDPC", "MVWP": "DATA", "RZ": "LIIH", "SZ": "CPID",
       "HALT": "HALT", "STH": "STH", "ACDM": "ADCM", "INCV": "INCM", "DECV": "DECM", "INCW": "INCN",
       "DECW": "DECN", "LDS": "CLRA", "RA": "CLRA",
       "LPQ": "LDQ", "LPR": "LDR"}  # LPQ/LPR: typos in MAME's table


def norm(m: str | None) -> str | None:
    if not m:
        return None
    m = m.strip().upper().split()[0]
    return SYN.get(m, m)


def expand(op: str) -> list[int]:
    if op.startswith("80+"):
        return list(range(0x80, 0xC0))
    if op.startswith("E0+"):
        return list(range(0xE0, 0x100))
    return [int(op, 16)]


def load_mlrm() -> dict[int, dict]:
    rows = [r for r in csv.DictReader(l for l in MLRM.open() if not l.startswith("#"))]
    out = {}
    for r in rows:
        op = "7D" if r["mnemonic"] == "JPNC" else r["opcode"]  # documented misprint
        for o in expand(op):
            out[o] = {"m": norm(r["mnemonic"]), "len": r["bytes"], "cyc": r["cycles"].replace(" ", "")}
    return out


def load_utz82() -> dict[int, dict]:
    out = {}
    for line in UTZ82.read_text().splitlines():
        m = re.match(r"\|\*\*([A-Z0-9]+)(?: [a-z,]+)?\*\*²?\s*\|([\d*]*)\s*\|([0-9A-F]{2})(?:\+n)?[^|]*\|([^|]*)\|", line)
        if not m:
            continue
        mn, ln, op, cyc = m.groups()
        cyc = cyc.strip().replace("*I", "d").replace("*J", "d").replace("*d", "d").replace("+I", "+d")
        ops = list(range(0xE0, 0x100)) if op == "E0" and mn == "CAL" else (
            list(range(0x80, 0xC0)) if op == "80" and mn == "LP" else [int(op, 16)])
        for o in ops:
            out[o] = {"m": norm(mn), "len": ln, "cyc": cyc}
        alt = re.search(r"alt: ([0-9A-F/]+)", line)
        if alt:
            for a in alt.group(1).split("/"):
                out.setdefault(int(a, 16), {"m": norm(mn), "len": ln, "cyc": cyc, "alt": True})
    return out


def load_mame() -> dict[int, dict]:
    src = MAME.read_text()
    body = src[src.index("table[]={"):src.index("};", src.index("table[]={"))]
    body = re.sub(r"/\*.*?\*/", "", body)
    body = re.sub(r"//[^\n]*", "", body)
    entries = re.findall(r"\{\s*(nullptr|\"[A-Z0-9]+\")\s*(?:,\s*(\w+))?\s*\}", body)
    out = {}
    for o, (mn, mode) in enumerate(entries):
        if o >= 0x100:
            break
        if 0x80 <= o < 0xC0:
            mn, mode = '"LP"', "Lp"
        elif o >= 0xE0:
            mn, mode = '"CAL"', "Cal"
        if mn == "nullptr":
            continue
        ln = {"Imm": "2", "ImmW": "3", "Abs": "3", "RelP": "2", "RelM": "2", "Ptc": "4", "Imp": "1",
              "Lp": "1", "Cal": "2", "Etc": "?"}.get(mode, "?")
        out[o] = {"m": norm(mn.strip('"')), "len": ln, "cyc": ""}
    return out


def load_yt2fsg() -> dict[int, dict]:
    sh = xlrd.open_workbook(str(YT2FSG)).sheet_by_index(0)
    hdr_row = next(r for r in range(sh.nrows) if str(sh.cell_value(r, 1)).strip() == "0x")
    cols = [str(sh.cell_value(hdr_row, c)).strip() for c in range(sh.ncols)]
    out = {}
    for r in range(hdr_row + 1, hdr_row + 17):
        low = int(str(sh.cell_value(r, 0)).strip()[1], 16)
        for c, h in enumerate(cols):
            m = re.fullmatch(r"([0-9A-F])x", h)
            cell = str(sh.cell_value(r, c)).strip()
            if not m or not cell:
                continue
            o = int(m.group(1), 16) * 16 + low
            out[o] = {"m": norm(cell), "len": "", "cyc": ""}
        # 8x-Bx (LP) and Ex-Fx (CAL) columns
    for o in range(0x80, 0xC0):
        out[o] = {"m": "LP", "len": "1", "cyc": ""}
    for o in range(0xE0, 0x100):
        out[o] = {"m": "CAL", "len": "2", "cyc": ""}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="print every opcode, not only disagreements")
    ap.add_argument("--markdown", action="store_true")
    a = ap.parse_args()
    srcs = {"MLRM": load_mlrm(), "UTZ82": load_utz82(), "MAME": load_mame(), "YT2FSG": load_yt2fsg()}
    names = list(srcs)
    if a.markdown:
        print("| Op | " + " | ".join(names) + " | Issue |")
        print("|---|" + "---|" * (len(names) + 1))
    conflicts = 0
    for o in range(0x100):
        if 0x81 <= o < 0xC0 or 0xE1 <= o:
            continue
        row = {n: srcs[n].get(o) for n in names}
        mns = {r["m"] for r in row.values() if r}
        lens = {r["len"] for r in row.values() if r and r["len"] not in ("", "?")}
        cycs = {r["cyc"] for r in row.values() if r and r["cyc"]}
        issues = []
        if len(mns) > 1:
            issues.append("mnemonic")
        if len(lens) > 1:
            issues.append("length")
        if len(cycs) > 1:
            issues.append("cycles")
        present = [n for n in names if row[n]]
        if 0 < len(present) < len(names):
            issues.append("missing in " + ",".join(n for n in names if not row[n]))
        if not present:
            issues.append("unassigned everywhere")
        if issues:
            conflicts += 1
        if issues or a.all:
            cells = [(f"{r['m']}/{r['len'] or '-'}/{r['cyc'] or '-'}" if r else "—") for r in row.values()]
            if a.markdown:
                print(f"| {o:02X} | " + " | ".join(cells) + f" | {'; '.join(issues)} |")
            else:
                print(f"{o:02X}  " + "  ".join(f"{c:18}" for c in cells) + "  " + "; ".join(issues))
    print(f"\n{conflicts} opcodes with a disagreement or gap (LP 80-BF and CAL E0-FF counted once each)")


if __name__ == "__main__":
    main()
