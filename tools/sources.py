#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pyyaml", "xlrd"]
# ///
"""Source catalog and text cache for the SC61860 knowledge base.

Subcommands
  catalog            scan the NAS roots, merge new files into sources/sources.yaml (existing IDs are kept)
  extract [IDS...]   build the gitignored text cache _text/<id>/p0001.txt … (pdftotext; --ocr adds tesseract
                     for pages without a usable text layer); records pages/quality back into sources.yaml
  bib                regenerate sources/Bibliography.md from sources.yaml
  page ID N [M]      render PDF page(s) N..M of a source to _pages/<ID>/pNNNN.png (gitignored) for visual
                     reading: tables, hex listings and schematics are unreliable in the text cache
  check              verify every [S:<id> p.<n>] citation in **/*.md (ID exists, page exists in the cache)

Run from anywhere:  uv run --script tools/sources.py <subcommand>
"""
from __future__ import annotations
import os

import argparse
import concurrent.futures as cf
import html.parser
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REF = Path(__file__).resolve().parent.parent
REPO = REF.parent
CATALOG = REF / "sources" / "sources.yaml"
BIB = REF / "sources" / "Bibliography.md"
CACHE = REF / "_text"
NAS = Path(os.environ["SHARP_NAS"]) if "SHARP_NAS" in os.environ else Path.home() / "SynologyDrive/Dokumente/PDF/Vintage/Sharp"
ROOT = NAS / "SC61860"

# Files outside SC61860/ on the NAS that belong to the family (path relative to NAS).
EXTRA = [
    "Andere/Anwendungshandbuch-Sharp-PC1245-1251-1260-1261-Ingo-Laue-1986-Fischel-GmbH-A-M-6970.pdf",
    "Andere/Sharp-PC-1403-Systemhandbuch-Ingo-Laue-Fischel-1987-6970.pdf",
    "Andere/CE-125_Instruction_Manual.pdf",
    "Andere/CE-125_Service_Manual.pdf",
    "Andere/PC-1260_Instruction_Manual.pdf",
    "Andere/PC-1260-manual-EN.pdf",
    "Andere/PC1262_OM_DE.pdf",
    "Alles_fuer_Sharp_Computer/AfSC_1985_10.pdf",
]

# Hand-assigned short IDs for the key sources (filename stem -> ID). Everything else gets an automatic ID.
ALIASES = {
    "PC-1350_Machine_Language_Reference_Manual": "SHARP-1350-MLRM",
    "PC-1401_PC-1402_Systemhandbuch_Fischel_1984_DE": "FISCHEL-1401-SH",
    "PC-1403_PC-1404_System-und-Programmbuch_Schulze_BeckerPartner_DE": "SCHULZE-1403-SPB",
    "PC-1350_1450_2500_System-und-Programmbuch_Saretz_BeckerPartner_DE_PartA": "SARETZ-1350-SPB-A",
    "PC-1350_1450_2500_System-und-Programmbuch_Saretz_BeckerPartner_DE_PartB": "SARETZ-1350-SPB-B",
    "PC-1360_System1360_Systemhandbuch_Berwanger_Viscom_DE": "BERWANGER-1360-SH",
    "PC-1260_PC-1261_Maschinensprache-Handbuch_Stange_Fischel_DE": "STANGE-1260-MLH",
    "PC-1401_ROM-Routinen_Lehmayr_DE": "LEHMAYR-1401-ROM",
    "SC61860_Maschinensprache_Uebersicht_Lehmayr_DE": "LEHMAYR-SC61860",
    "Le_Grand_Livre_du_Langage_Machine_SHARP_PC_1245-1475_FR": "GLLM-FR",
    "SC61860_Instruction_Set_Tolias_2010": "TOLIAS-ISA",
    "SC61860_Instruction_Set_v1.11_2014_(basic.hopto.org)": "HOPTO-ISA",
    "SC61860_Instruction_Set_Stankovic_yt2fsg": "YT2FSG-ISA",
    "PC-14xx_Internals_Highlights_compiled": "PC14XX-INTERNALS",
    "PC-1403_Notes_HrastProgrammer_1987_handwritten": "HRAST-1403-NOTES",
    "PC-1475_Service_Manual_EN": "SM-1475",
    "PC-1350_Service_Manual": "SM-1350",
    "PC-1360_Service_Manual": "SM-1360",
    "PC-1250_PC-1251_Service_Manual": "SM-1250",
    "PC-1260_PC-1261_Service_Manual": "SM-1260",
    "PC-1262_Service_Manual": "SM-1262",
    "PC-2500_Service_Manual": "SM-2500",
    "PC-1285_Service_Manual_EN": "SM-1285",
    "CE-126P_Service_Manual": "SM-CE126P",
    "CE-129P_Service_Manual": "SM-CE129P",
    "CE-130T_Service_Manual_RS-232C_Level_Converter": "SM-CE130T",
    "CE-140F_Service_Manual_EN": "SM-CE140F",
    "PC-1250A_Tape_Format": "SHARP-1250A-TAPE",
    "PC-1260_PC-1261_Tape_Format": "SHARP-1260-TAPE",
    "PocketTools_2.1_Manual_EN_Muecker": "POCKETTOOLS-EN",
    "PocketTools_2.1_Handbuch_DE_Muecker": "POCKETTOOLS-DE",
    "Einfuehrung_in_die_Maschinensprache_Henkel_Fischel_DE": "HENKEL-ML-DE",
    "Introduction_to_Machine_Language_Henkel_Fischel_EN": "HENKEL-ML-EN",
    "Hardware-Erweiterungen_fuer_Sharp-Taschencomputer_Kainka_Franzis_DE": "KAINKA-HW",
    "Das_grosse_Pocket_Computer_Buch_DataBecker_1986_complete_DE": "DATABECKER-PCB",
    "Sharp-PC-1403-Systemhandbuch-Ingo-Laue-Fischel-1987-6970": "LAUE-1403-SH",
    "ct_1987-10_PC-1403_32KB_RAM_Upgrade_DE": "CT-1987-10",
    "PC-1401_PC-1402_Instruction_Manual_EN": "OM-1401-EN",
    "PC-1403_Operation_Manual_EN": "OM-1403-EN",
    "PC-1475_Service_Manual": "SM-1475",
    "utz82_SC61860-Instruction-Set_README": "UTZ82-ISA",
    "yagshi_sc61860op": "YAGSHI-ISA",
    "osamus_ESR-H_instruction_set_JP_(archived)": "OSAMUS-ISA",
}

DOC_EXT = {".pdf", ".docx", ".doc", ".xls", ".html", ".htm", ".md", ".txt", ".asm", ".jpg"}
SKIP_NAMES = {"README.md", ".DS_Store"}
LANGS = {"DE": "deu", "EN": "eng", "FR": "fra", "JP": "jpn", "IT": "ita"}


# ----------------------------------------------------------------------------- catalog

def load() -> dict:
    if CATALOG.exists():
        return yaml.safe_load(CATALOG.read_text()) or {}
    return {}


def save(cat: dict) -> None:
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    header = ("# Source catalog for the SC61860 knowledge base. Maintained by tools/sources.py.\n"
              "# IDs are stable: never rename one that is cited. Hand-edit title/author/year/scope/notes freely;\n"
              "# 'pages', 'text' and 'method' are overwritten by `extract`.\n")
    body = yaml.safe_dump(dict(sorted(cat.items())), allow_unicode=True, sort_keys=False, width=120)
    CATALOG.write_text(header + body)


def auto_id(rel: Path) -> str:
    stem = rel.stem
    if stem in ALIASES:
        return ALIASES[stem]
    parts = rel.parts
    if "web" in parts and parts.index("web") < len(parts) - 2:  # web/<site>/<page>: prefix the site
        site = parts[parts.index("web") + 1].split("_")[0]
        stem = f"{site}-{stem}"
    s = re.sub(r"[^A-Za-z0-9]+", "-", stem).strip("-").upper()
    return s[:48].rstrip("-")


def guess_lang(name: str) -> str:
    for tag, code in LANGS.items():
        if re.search(rf"(^|[_\-]){tag}([_\-.]|$)", name):
            return code
    if name.endswith("_JP.html") or "_JP" in name:
        return "jpn"
    return "eng"


def origins_from_reports() -> dict[str, str]:
    """filename -> origin URL, parsed from the research report tables (best effort)."""
    out: dict[str, str] = {}
    for rep in sorted((REPO / "research").glob("report-*.md")):
        for line in rep.read_text().splitlines():
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 2:
                continue
            fname = Path(cells[0].split()[0].strip("`")).name if cells[0] else ""
            url = next((c for c in cells[1:] if re.match(r"(https?://|web\.archive|archive\.org|[a-z0-9.-]+\.[a-z]{2,}/)", c)), None)
            if fname and url and "." in fname:
                out.setdefault(fname, url)
    return out


def iter_files():
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.name in SKIP_NAMES or p.suffix.lower() not in DOC_EXT:
            continue
        rel = p.relative_to(NAS)
        if rel.parts[1] == "_Recherche":
            continue
        # web/ subfolders hold whole saved sites: keep top-level pages, skip their asset folders' images
        if p.suffix.lower() == ".jpg" and "web" in rel.parts:
            continue
        if p.suffix.lower() in (".html", ".htm") and p.with_suffix(".md").exists():
            continue  # saved page already converted to markdown
        yield rel
    for e in EXTRA:
        if (NAS / e).exists():
            yield Path(e)


def cmd_catalog(_args) -> None:
    cat = load()
    by_path = {v["path"]: k for k, v in cat.items()}
    origins = origins_from_reports()
    added = 0
    for rel in iter_files():
        key = str(rel)
        if key in by_path:
            continue
        sid = auto_id(rel)
        base, n = sid, 2
        while sid in cat:
            sid, n = f"{base}-{n}", n + 1
        parts = rel.parts
        cat[sid] = {
            "path": key,
            "title": rel.stem.replace("_", " "),
            "folder": parts[1] if parts[0] == "SC61860" else parts[0],
            "kind": "web" if "web" in parts else ("tool" if "tools" in parts else "document"),
            "lang": guess_lang(rel.name),
            "origin": origins.get(rel.name, ""),
            "pages": None, "text": None, "method": None,
        }
        added += 1
    missing = [k for k, v in cat.items() if not (NAS / v["path"]).exists()]
    save(cat)
    print(f"{len(cat)} sources ({added} new). Missing on NAS: {missing or 'none'}")


# ----------------------------------------------------------------------------- extract

WORD = re.compile(r"[A-Za-zÄÖÜäöüßÀ-ÿ]{2,}|[&#$]?[0-9A-Fa-f]{2,}[Hh]?|\d+[.,]?\d*")
CJK = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")


def quality(text: str) -> float:
    """Share of tokens that look like words, numbers or hex (crude; garbled text layers score low)."""
    toks = text.split()
    if not toks:
        return 0.0
    good = sum(1 for t in toks if CJK.search(t) or WORD.fullmatch(t.strip(".,;:()[]\"'!?-=|")))
    return good / len(toks)


def poor_pages(pages: list[str], threshold: float) -> list[int]:
    return [i for i, t in enumerate(pages, 1) if len(t.strip()) < 40 or quality(t) < threshold]


def pdf_pages(path: Path) -> int:
    info = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True).stdout
    m = re.search(r"^Pages:\s+(\d+)", info, re.M)
    return int(m.group(1)) if m else 0


def ocr_page(pdf: Path, page: int, lang: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / "p"
        subprocess.run(["pdftoppm", "-r", "300", "-gray", "-f", str(page), "-l", str(page), "-png",
                        "-singlefile", str(pdf), str(img)], check=True, capture_output=True)
        langs = lang if lang == "eng" else f"{lang}+eng"
        r = subprocess.run(["tesseract", str(img) + ".png", "-", "-l", langs, "--psm", "3"],
                           capture_output=True, text=True)
        return r.stdout


class _Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("p", "br", "tr", "li", "h1", "h2", "h3", "h4", "div", "pre", "table"):
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag in ("td", "th"):
            self.out.append(" | ")

    def handle_data(self, data):
        if not self._skip:
            self.out.append(data)


def read_html(p: Path) -> str:
    raw = p.read_bytes()
    for enc in ("utf-8", "shift_jis", "euc_jp", "cp1252"):
        try:
            s = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        s = raw.decode("utf-8", "replace")
    t = _Text()
    t.feed(s)
    return re.sub(r"\n\s*\n+", "\n\n", "".join(t.out))


def extract_one(sid: str, src: dict, ocr: bool, threshold: float, force: bool) -> dict:
    path = NAS / src["path"]
    out = CACHE / sid
    meta_f = out / "meta.json"
    if meta_f.exists() and not force:
        meta = json.loads(meta_f.read_text())
        cached = [f.read_text(errors="replace") for f in sorted(out.glob("p*.txt"))]
        meta["poor_pages"] = [i for i in poor_pages(cached, threshold) if i not in meta.get("ocr_pages", [])]
        meta["quality"] = round(sum(quality(t) for t in cached) / max(1, len(cached)), 2)
        meta_f.write_text(json.dumps(meta))
        if not (ocr and meta["poor_pages"] and path.suffix.lower() == ".pdf"):
            return meta
    out.mkdir(parents=True, exist_ok=True)
    ext = path.suffix.lower()
    pages: list[str] = []
    method = "copy"
    if ext == ".pdf":
        n = pdf_pages(path)
        method = "pdftotext"
        r = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, errors="replace")
        pages = r.stdout.split("\f")[:n]  # pdftotext ends every page with a form feed
        pages += [""] * (n - len(pages))
    elif ext in (".html", ".htm"):
        pages, method = [read_html(path)], "html"
    elif ext in (".docx", ".doc"):
        r = subprocess.run(["textutil", "-convert", "txt", "-stdout", str(path)], capture_output=True, text=True)
        pages, method = [r.stdout], "textutil"
    elif ext == ".xls":
        import xlrd
        wb = xlrd.open_workbook(str(path))
        for sh in wb.sheets():
            rows = ["\t".join(str(c.value) for c in sh.row(r)) for r in range(sh.nrows)]
            pages.append(f"# sheet {sh.name}\n" + "\n".join(rows))
        method = "xlrd"
    elif ext in (".md", ".txt", ".asm"):
        pages = [path.read_text(errors="replace")]
    else:  # images: OCR only
        pages, method = [""], "image"

    poor = poor_pages(pages, threshold)
    ocred = []
    if ocr and ext == ".pdf" and poor:
        for i in poor:
            pages[i - 1] = ocr_page(path, i, src.get("lang", "eng"))
            ocred.append(i)
        method = "pdftotext+tesseract" if len(ocred) < len(pages) else "tesseract"
    for i, t in enumerate(pages, 1):
        (out / f"p{i:04d}.txt").write_text(t)
    still_poor = [i for i in poor_pages(pages, threshold) if i not in ocred]
    q = sum(quality(t) for t in pages) / max(1, len(pages))
    meta = {"pages": len(pages), "method": method, "quality": round(q, 2),
            "poor_pages": still_poor, "ocr_pages": ocred}
    meta_f.write_text(json.dumps(meta))
    return meta


def grade(meta: dict) -> str:
    n, bad = meta["pages"], len(meta["poor_pages"])
    if n == 0 or bad == n:
        return "none"
    return "good" if bad <= max(1, n // 10) else "partial"


def cmd_extract(args) -> None:
    cat = load()
    ids = args.ids or sorted(cat)
    unknown = [i for i in ids if i not in cat]
    if unknown:
        sys.exit(f"unknown IDs: {unknown}")
    CACHE.mkdir(exist_ok=True)
    done = 0
    with cf.ThreadPoolExecutor(args.jobs) as ex:
        futs = {ex.submit(extract_one, i, cat[i], args.ocr, args.threshold, args.force): i for i in ids}
        for f in cf.as_completed(futs):
            sid = futs[f]
            try:
                meta = f.result()
            except Exception as e:  # keep going; report at the end
                print(f"FAIL {sid}: {e}", file=sys.stderr)
                continue
            cat[sid].update(pages=meta["pages"], text=grade(meta), method=meta["method"])
            done += 1
            print(f"{sid:48} {meta['pages']:4}p {grade(meta):8} {meta['method']}", flush=True)
            if done % 10 == 0:
                save(cat)
    save(cat)


# ----------------------------------------------------------------------------- bib / check

def cmd_bib(_args) -> None:
    cat = load()
    groups: dict[str, list] = {}
    for sid, s in cat.items():
        groups.setdefault(s["folder"], []).append((sid, s))
    lines = ["# Bibliography", "",
             "Generated from `sources.yaml` by `tools/sources.py bib`. Cite as `[S:<ID> p.<n>]`.",
             "Paths are relative to the maintainer's archive root (`$SHARP_NAS`, the scans are not published).",
             "Text: `good` = searchable cache, `partial` = some pages unreadable, `none` = look at the page images.", ""]
    for folder in sorted(groups):
        lines += [f"## {folder}", "", "| ID | Title | Lang | Pages | Text | Path |", "|---|---|---|---|---|---|"]
        for sid, s in sorted(groups[folder]):
            lines.append(f"| `{sid}` | {s['title']} | {s.get('lang', '')} | {s.get('pages') or ''} | "
                         f"{s.get('text') or '—'} | `{s['path']}` |")
        lines.append("")
    BIB.write_text("\n".join(lines))
    print(f"wrote {BIB.relative_to(REPO)} ({len(cat)} sources)")


def cmd_page(args) -> None:
    cat = load()
    src = cat.get(args.id) or sys.exit(f"unknown ID {args.id}")
    pdf = NAS / src["path"]
    if pdf.suffix.lower() != ".pdf":
        sys.exit(f"{args.id} is not a PDF: read {pdf} directly")
    out = REF / "_pages" / args.id
    out.mkdir(parents=True, exist_ok=True)
    for n in range(args.first, (args.last or args.first) + 1):
        target = out / f"p{n:04d}"
        if not target.with_suffix(".png").exists():
            subprocess.run(["pdftoppm", "-r", str(args.dpi), "-f", str(n), "-l", str(n), "-png", "-singlefile",
                            str(pdf), str(target)], check=True)
        print(target.with_suffix(".png"))


CITE = re.compile(r"\[S:([A-Z0-9][A-Za-z0-9.\-]*)(?:\s+p\.?\s*(\d+)(?:[–-](\d+))?)?\]")


def cmd_check(_args) -> None:
    cat = load()
    errors = total = 0
    for md in sorted(REF.rglob("*.md")):
        if "_text" in md.parts:
            continue
        for ln, line in enumerate(md.read_text().splitlines(), 1):
            for m in CITE.finditer(line):
                total += 1
                sid, p = m.group(1), m.group(2)
                where = f"{md.relative_to(REPO)}:{ln}"
                if sid not in cat:
                    print(f"{where}: unknown source {sid}")
                    errors += 1
                elif p and cat[sid].get("pages") and int(p) > cat[sid]["pages"]:
                    print(f"{where}: {sid} has {cat[sid]['pages']} pages, cited p.{p}")
                    errors += 1
    print(f"{total} citations, {errors} problems")
    sys.exit(1 if errors else 0)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("catalog").set_defaults(fn=cmd_catalog)
    e = sub.add_parser("extract")
    e.add_argument("ids", nargs="*")
    e.add_argument("--ocr", action="store_true", help="OCR pages without a usable text layer (slow)")
    e.add_argument("--force", action="store_true", help="re-extract even if cached")
    e.add_argument("--threshold", type=float, default=0.35, help="word-likeness below which a page is poor")
    e.add_argument("-j", "--jobs", type=int, default=6)
    e.set_defaults(fn=cmd_extract)
    sub.add_parser("bib").set_defaults(fn=cmd_bib)
    pg = sub.add_parser("page")
    pg.add_argument("id")
    pg.add_argument("first", type=int)
    pg.add_argument("last", type=int, nargs="?")
    pg.add_argument("--dpi", type=int, default=150)
    pg.set_defaults(fn=cmd_page)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    args = ap.parse_args()
    if not shutil.which("pdftotext"):
        sys.exit("pdftotext (poppler) missing")
    args.fn(args)


if __name__ == "__main__":
    main()
