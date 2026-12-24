# Sharp SC61860 Pocket Computers: Reference

Hardware, firmware and programming reference for the Sharp pocket computers built around the 8-bit CMOS CPU
**SC61860** (ESR-H, 576/768 kHz) and their 11-pin peripheral port: PC-1245/125x, PC-126x, PC-1350/1360/2500,
PC-1401/1402/1403/1403H/1421, PC-1425/1450/1460/1475/1280, the Tandy PC-3 and the EL-5500 series.

It is the knowledge base behind the **Calc-U-1403** emulator (a product of the
[Calc-U](https://github.com/tinue/Calc-U) family) and for writing programs and hardware for these machines. Every fact
carries a citation to a Sharp manual, a period book, a web source or the ROM code, and every document states how far
it is verified. Written so that an AI agent (or a human) can answer questions without rereading the scanned manuals.

## Find what you need

The documents are grouped by **topic**: CPU and shared interfaces for all models, one folder per model family.
[`INDEX.md`](INDEX.md) lists every document in one table.

| Topic | Folder | In it |
|---|---|---|
| CPU | [`CPU/`](CPU/README.md) | instruction set (with the opcode CSV), programmer's model, I/O and timers, undocumented opcodes, machine-code guide |
| The models | [`Family/`](Family/README.md) | model matrix (CPU mask, clock, ROM/RAM), telling models and ROM revisions apart |
| Interfaces and formats | [`Shared/`](Shared/README.md) | 11-pin port, 15-pin serial, peripherals, tape format, BASIC program format and token tables |
| PC-1401/1402/1403/1403H/1421 | [`PC-140x/`](PC-140x/README.md) | in depth: memory maps, system RAM, display, keyboard, ROM routines, BASIC guide, ROM defects, ROM disassemblies |
| PC-125x/126x | [`PC-125x-126x/`](PC-125x-126x/README.md) | machine overview, memory maps |
| PC-1350/2500/1360 | [`PC-1350-1360/`](PC-1350-1360/README.md) | machine overview, memory maps |
| PC-1425/1450/1460/1475/1280 | [`PC-14x5-1475/`](PC-14x5-1475/README.md) | machine overview, memory map |

Contradictions and unknowns, each with a proposed test: [`Open-Questions.md`](Open-Questions.md). How facts are
sourced and rated: [`CONVENTIONS.md`](CONVENTIONS.md). The catalogue of the ≈210 source documents (manuals, books,
newsletters, web pages): [`sources/Bibliography.md`](sources/Bibliography.md). The scans themselves are not published.

## Using it with Claude Code

Install the router skill so that an agent working on a Sharp project elsewhere reads only the page it needs:

```sh
git clone https://github.com/tinue/PC-1403-Ref.git
mkdir -p ~/.claude/skills
ln -s "$PWD/PC-1403-Ref/skills/SC61860" ~/.claude/skills/SC61860
```

Inside this repository an agent opens `INDEX.md` or the topic `README.md` first. The skill's evals are in
[`skills/SC61860/evals.md`](skills/SC61860/evals.md).

## ROM code

Many facts are verified against the machines' ROM code (`[ROM:…]` citations). The ROM images and the byte-identical,
annotated disassemblies of the PC-1403/1403H, PC-1401/1402, PC-1421, PC-1460, PC-1261, PC-1350 (both ROM versions) and
PC-1360 (ROM versions 5 and 2) are public in [PC-1403-ROM](https://github.com/tinue/PC-1403-ROM) (`dumps/`, `disasm/`). Those of the other machines are not published.

## Related repositories

| Repository | What |
|---|---|
| [Calc-U](https://github.com/tinue/Calc-U) | Emulators; Calc-U-1403 runs the PC-1401, PC-1402, PC-1403 and PC-1403H |
| [PC-1600-Ref](https://github.com/tinue/PC-1600-Ref) | The same kind of reference for the Sharp PC-1500/1500A/1600 (LH5801 family) |
| [Sharp-BASIC-Ref](https://github.com/tinue/Sharp-BASIC-Ref) | BASIC language references (PC-1401/1402/1421, PC-1403, PC-1500, PC-1600) |
| [Sharp-Data-Exchange](https://github.com/tinue/Sharp-Data-Exchange) | Serial transfer and BASIC tokenizer for Sharp pocket computers |

## Out of scope

The PC-1246/1247/1248, PC-1405G and Tandy PC-8 use the 4-bit SC61720; the PC-E500 and later the SC62015; the
PC-1500/1600 the LH5801 (see PC-1600-Ref).

## Working on this repository

```sh
python3 tools/index.py                    # regenerate INDEX.md and the file tables of the topic READMEs
python3 tools/check.py                    # headers, links, sizes, private paths, generated files
uv run --script tools/sources.py check    # citations resolve (needs the local text cache)
python3 tools/render_isa.py               # regenerate the instruction-set tables from CPU/data/sc61860-opcodes.csv
```

The text cache (`_text/`) and page images (`_pages/`) are built from the maintainer's scans by `tools/sources.py` and
are not in git; set `SHARP_NAS` to the archive root.

## License

Copyright (C) 2026 Martin Erzberger.

- **Documents** (all Markdown files, the CSV data tables and the skill) are licensed under
  [Creative Commons Attribution-ShareAlike 4.0 International](LICENSE-CC-BY-SA) (CC BY-SA 4.0).
  Not covered: `CPU/data/mlrm-opcodes.csv`, transcribed from Sharp's PC-1350 Machine Language Reference Manual, which
  remains Sharp's.
- **Programs** (`tools/`) are free software under the [GNU General Public License, version 3](LICENSE-GPL).

Sharp and the model names are trademarks of Sharp Corporation. Sharp's manuals and ROMs and the third-party documents
cited here remain the property of their owners and are not covered by these licenses.
