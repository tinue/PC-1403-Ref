---
name: SC61860
description: Routes to the SC61860 (ESR-H) knowledge base for Sharp pocket computers PC-1245…1262, PC-1350/1360/2500, PC-1401/1402/1403(H)/1421/1425/1450/1475 and EL-5500 — CPU instruction set, internal RAM, ports, memory maps, system RAM, ROM routines, 11-pin port and CE-12x/CE-140F peripherals, tape and BASIC file formats, ROM dumps. Use whenever a task needs facts about these machines' hardware or firmware, or writes machine code or BASIC for them.
---

# SC61860 knowledge-base router

`$REF` is the local clone of **PC-1403-Ref** ([github.com/tinue/PC-1403-Ref](https://github.com/tinue/PC-1403-Ref)).
If this skill folder is a symlink, `$REF` is two levels above its real path (`realpath ~/.claude/skills/SC61860/../..`);
otherwise edit this line: `REF=~/PC-1403-Ref`.

Two private sibling repositories of the maintainer are used only if they sit next to `$REF` (the family folder
`sharp/PC-1403/`): `$ROMDEV` = `PC-1403-ROM-Dev` (ROM images and annotated disassemblies of every machine) and
`$MAT` = `PC-1403-Material` (research reports). If one is missing, say that the ROM code or report is not available
instead of guessing. The ROMs of the PC-1403/1403H, PC-1401/1402, PC-1421, PC-1460 and PC-1360 are public: `$ROM` = **PC-1403-ROM**
([github.com/tinue/PC-1403-ROM](https://github.com/tinue/PC-1403-ROM)) holds the dumps and their annotated listings
(`disasm/pc1403h/`, `pc1401/`, `pc1421/`, `pc1460/`, `pc1360/`, `pc1360v2/`; also in Calc-U-SDK `machines/<machine>/disasm/`).

Identify the machine and the topic, then Read **only** the file named in the matching row. Every fact in
those files carries a citation; [`$REF/CONVENTIONS.md`](../../CONVENTIONS.md) explains the citation forms and
the source rank. Read it once before you add facts or settle a conflict.

## CPU (all models)

| Task / topic | Read (under `$REF/`) |
|---|---|
| An opcode: encoding, bytes, cycles, flags, aliases; the opcode matrix | `CPU/SC61860-Instruction-Set.md` (data: `CPU/data/sc61860-opcodes.csv`) |
| Registers, internal RAM 00–5F, stack, byte order, BCD number format | `CPU/SC61860-Programmers-Model.md` |
| Ports IA/IB/FO, control port 5F (display, halt, power off, buzzer), `TEST` bits, timers | `CPU/SC61860-IO-and-Timers.md` |
| Undocumented opcodes (`DATA`, `LDPC`, `MVMP`, `LIIH` …) and which ones Sharp's ROMs use | `CPU/SC61860-Undocumented.md` |
| **Writing machine code**: idioms, loading, `CALL`, where code can live per model (self-contained prompt document) | `CPU/SC61860-Assembly-Guide.md` |

## Models

| Task / topic | Read |
|---|---|
| Which model has which CPU mask, clock, ROM/RAM layout, dump | `Family/Model-Matrix.md` |
| Telling models and ROM revisions apart; reading the internal ROM | `Family/ROM-Identification.md` |
| ROM image files, hashes, load addresses | `$ROMDEV/roms/README.md`, then `$ROMDEV/roms/<model>/README.md` |

## Shared interfaces and formats

| Task / topic | Read (under `$REF/`) |
|---|---|
| 11-pin connector: pinout, per-model port bits, CE-126P/CE-140F protocol | `Shared/11-Pin-Port.md` |
| 15-pin serial (PC-1350/1360/1460/1475), CE-130T | `Shared/15-Pin-Serial.md` |
| Printers, cassette interfaces, disk drive, memory modules | `Shared/Peripherals.md` |
| Cassette encoding, headers, checksums, file types | `Shared/Tape-Format.md` |
| Katakana (Japanese mode) on an export machine: the POKEs per model | `Shared/Japanese-Mode.md` |
| BASIC program layout in memory/on tape, token tables | `Shared/BASIC-Program-Format.md` (tables: `Shared/data/tokens-*.csv`) |

## PC-140x (PC-1401, 1402, 1403, 1403H, 1421; EL-5500II/III)

| Task / topic | Read (under `$REF/PC-140x/`) |
|---|---|
| Model differences, chips, 1403 → 1403H | `PC-140x-Machine-Overview.md` |
| PC-1401/1402 memory map | `PC-1401-Memory-Map.md` |
| PC-1403/1403H memory map, gate array 3800–3FFF, ROM banks | `PC-1403-Memory-Map.md` |
| System variables, BASIC pointers, variable area, reserving ML space | `PC-140x-System-RAM.md` |
| LCD: RAM-to-dot mapping, status segments, character generator, display routines | `PC-140x-Display.md` |
| Keyboard: matrix, scan routine, key codes, power switch | `PC-140x-Keyboard.md` |
| Callable ROM routines for machine code: arithmetic, display, keys, tape, printer, PC-1403 far calls between banks | `PC-140x-ROM-Routines.md` |
| **Writing BASIC** for these models (self-contained prompt document: dialect, limits, errors, pitfalls) | `PC-140x-BASIC.md` |
| **What the ROM does** at an address / which routine does X / which listings exist | `PC-140x-ROM-Disassembly.md`, then grep `$ROMDEV/disasm/rom/pc1401/*.asm` or `$ROMDEV/disasm/rom/pc1403/*.asm` (the PC-1421 in `pc1421/`; without `$ROMDEV`: `$ROM/disasm/pc1401/`, `pc1403h/`, `pc1421/`; every line carries its address) |
| Known **ROM bugs** (trigger, effect, confirmed how); tests still to run on a real machine | `PC-140x-ROM-Defects.md`, `PC-140x-ROM-Hardware-Tests.md` |

## PC-125x / PC-126x (PC-1245, 1250, 1251, 1255, Tandy PC-3; PC-1260, 1261, 1262)

| Task / topic | Read (under `$REF/PC-125x-126x/`) |
|---|---|
| Model differences, chips, clocks, ROM versions, hidden PC-1251 keywords | `PC-125x-126x-Machine-Overview.md` |
| PC-1245/1250/1251/1255 memory map, display F800, system RAM, ML area | `PC-1250-Memory-Map.md` |
| PC-1260/1261/1262 memory map, display 2000/2800, system RAM, ML area | `PC-1260-Memory-Map.md` |

## PC-1350 / PC-2500 / PC-1360

| Task / topic | Read (under `$REF/PC-1350-1360/`) |
|---|---|
| Model differences, chips, memory modules, ROM versions, PC-1360K kanji ROM | `PC-1350-1360-Machine-Overview.md` |
| PC-1350 (and PC-2500) memory map, LCD 7000, system RAM, ML system subroutines | `PC-1350-Memory-Map.md` |
| PC-1360 memory map, ROM banks at 3400, gate-array registers, module slots | `PC-1360-Memory-Map.md` |

## PC-1425 / 1450 / 1460 / 1475 / 1280

| Task / topic | Read (under `$REF/PC-14x5-1475/`) |
|---|---|
| Model differences, chips, banking per model | `PC-14x5-1475-Machine-Overview.md` |
| PC-1460 ROM: contents, differences from the PC-1403, bugs, extra keywords | `PC-1460-ROM.md` |
| PC-1475 memory map (and PC-1450, PC-1425 notes) | `PC-1475-Memory-Map.md` |

## ROM disassembly toolchain

Byte-identical disassemblies of every dumped ROM (16 machines, `$ROMDEV/disasm/rom/<model>/`) live in `$ROMDEV/disasm/`;
the PC-1401 and PC-1403 are annotated furthest. Answer ROM questions
from the `.asm` sources and `disasm/notes/<TARGET>-Symbols.md`, not from a hex dump of `$ROMDEV/roms/`. To **change** the
disassembly, edit the `.ann` (never the `.asm`), then regenerate and verify:
`python3 $ROMDEV/disasm/tools/sc61860.py <TARGET> --verify` (must print IDENTICAL). The pipeline and the `.ann` directives
are in `$ROMDEV/disasm/README.md`. cuasm, which verifies them, assembles new programs too (`cuasm X.asm`).

For anything these pages do not cover, use the research reports `$MAT/research/report-<family>.md` and the source texts
(next section), and say so in your answer.

## Going to the sources

- To find or show a page of a source (citations use the **PDF page index**, not the printed page number):
  look the ID up in the catalog, grep the text cache, then render the page.
- Catalog of all ~210 documents: `$REF/sources/Bibliography.md` (IDs, titles, page counts, text quality).
- Searchable text: `$REF/_text/<ID>/pNNNN.txt` (PDF page index). Grep it, but read **page images** for tables,
  hex listings, pinouts and schematics: `uv run --script $REF/tools/sources.py page <ID> <first> [<last>]`
  prints PNG paths. If `_text/` is missing, rebuild it with `uv run --script $REF/tools/sources.py extract`.
- Before trusting a fact that has no citation, or citing emulator code, check the source rank in `CONVENTIONS.md`:
  ROM code and Sharp documents outrank books, and books outrank web pages and emulators.
- Unsettled facts: `$REF/Open-Questions.md`. Add a conflict you find there instead of picking a side silently.

## Scope

SC61860 machines only. The PC-1246/1247/1248, PC-1405G and Tandy PC-8 use the 4-bit SC61720; the PC-E500 and
later use the SC62015. For the PC-1500/1600 use the `sharp-pc1500-1600` skill (PC-1600-Ref).
