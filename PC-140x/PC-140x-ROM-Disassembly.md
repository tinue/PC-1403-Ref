# PC-140x ROM disassembly: state and open-paths ledger

Summary: State of the PC-1401/1403 ROM disassembly and the ledger of open paths.
Scope: the annotated disassemblies of the PC-1401 (new ROM) and PC-1403/1403H ROM images in `disasm/`.
Sources: ROM:pc1401/*, ROM:pc1403/*, ROM:pc1425/b1-1425.bin, FFXX68-INTROM, FFXX68-EXTROM08, FFXX68-EXTROM09, FISCHEL-1401-SH
Status: draft. Every image rebuilds byte-identical. PC-1403: the I/O paths and all of bank 0A are named, commented and reviewed (INTROM 0900–0BFF, 1300–15FF; bank 09 4800–4FFF, 5600–5DFF; bank 0A; bank 0B 5C00–5DFF, 6900–69FF), and so are the rest of the internal ROM, bank 09 and bank 08 (the BASIC interpreter); most of bank 0B still has sparse names and headers.

How the pipeline works: `disasm/README.md`. The sources to read are
`disasm/rom/pc1401/*.asm` and `disasm/rom/pc1403/*.asm`; the symbol tables (labels with their cross references) are
`disasm/notes/<TARGET>-Symbols.md`. **To answer "what does the ROM do at X", grep the `.asm` for the address
(every line carries it in the comment column), not the hex dump.**

## Images

| Target | Image | Window | Traced (of non-fill bytes) | Seeds |
|---|---|---|---|---|
| PC1401-CPU | `roms/pc1401/cpu-1401.rom`, SC61860A08 | 0000–1FFF | 81.8 % | reset at 0000; calls from PC1401-BAS |
| PC1401-BAS | `roms/pc1401/bas-1401.rom` | 8000–FFFF | 60.0 % (D3C9–FFFF looks unused, see ledger) | 34 JP vectors at 8000–8065; keyword-table handlers; calls from PC1401-CPU |
| PC1403-INTROM | `roms/pc1403/introm.bin`, SC61860A31 | 0000–1FFF | 91.9 % | reset; calls from the four banks; ffxx68 comments |
| PC1403-BANK08 | `roms/pc1403/extrom08.bin` | 4000–7FFF, bank 08 | 76.0 % | 66 JP vectors at 4000; keyword-table handlers; ffxx68 comments |
| PC1403-BANK09 | `roms/pc1403/extrom09.bin` | bank 09 | 86.6 % | 44 JP vectors; ffxx68 comments |
| PC1403-BANK0A | `roms/pc1403/extrom0a.bin` | bank 0A | 98.3 %; the rest is named data (texts, the old-series code table 55E0) and FF fill | 51 JP vectors (6 of them `JP 0000`, unused slots) |
| PC1403-BANK0B | `roms/pc1403/extrom0b.bin` | bank 0B | 90.4 % | 46 JP vectors |

"Non-fill" excludes runs of 32 or more 00/FF bytes. Bank selection: write 08–0B to 3C00
(see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md)).

## Findings

| Finding | Evidence |
|---|---|
| BASIC keyword tables: entries of `[class<<4 \| length] name token handler(hi,lo)`; PC-1401: 90 keywords at AA91–AD47, all functions share the handler 0D03 in the internal ROM; PC-1403: 97 keywords in bank 08 at 446E–475E and 17 `EF` keywords at 485A–48E4, functions share 5EFB; per-letter and per-token indexes at 435C/4390 and 4760/4794; tokenizer at 6E0E (bank 08), rule in [PC-140x-BASIC.md](PC-140x-BASIC.md#keyword-tables-and-abbreviations-pc-1403). The statement dispatch calls the handler through a `JP` built at FF60 without a bank switch, so handlers in 4000–7FFF are bank-08 code | [ROM:pc1401/bas-1401.rom@AA91] [ROM:pc1403/extrom08.bin@446E] [ROM:pc1403/extrom08.bin@6E0E] [ROM:pc1403/extrom08.bin@66C0] |
| Character generators and key tables: PC-1401 8066–81BE (codes 1B–5F) then key tables 81C4/8220/826E; PC-1403 bank 09 4100 (glyph of c at 4100+5(c−20), byte 0 = right column) and CAL glyphs 4461; PC-1403 key tables in bank 08 4240/4296/42EC and bank 0B 4508. Details: [PC-140x-Display.md](PC-140x-Display.md), [PC-140x-Keyboard.md](PC-140x-Keyboard.md) | [ROM:pc1401/bas-1401.rom@8066] [ROM:pc1403/extrom09.bin@4100] |
| Both external ROMs start with a table of `JP` vectors (PC-1403: one per bank at 4000; PC-1401: 34 at 8000). Code in other images enters through these slots | [ROM:pc1403/extrom08.bin@4000] [ROM:pc1401/bas-1401.rom@8000] |
| The only undocumented opcode in traced code is `DATA` (35): 5 uses per machine (PC-1401: 4 in the CPU ROM, 1 in the BASIC ROM; PC-1403: 3 internal, 1 each in banks 08 and 0A) | `sc61860.py --report` |
| Both reset routines start with `WAIT A0/E0`, write 01 to 5F (display on, other control bits off), then 00 (display off), and read `TEST 40`; it counts as set only when a second read after another `WAIT` agrees (cleared meanwhile: start over). On Z (bit clear) the PC-1401 jumps to 8000; the PC-1403 goes to 009F: R := 5C, J := 01, banks 09 and 0B must carry 55 at 7FFE (08 and 0A are not checked), then bank 0A 4000 (cold start); a missing marker shows a fault mark and powers off after a wait. `TEST 40` set: a factory test path (IA = 01: display and RAM pattern test; else the byte at external address 0000 picks a control-port state), which waits for `TEST 40` to drop and restarts. What drives `TEST 40` is open | [ROM:pc1401/cpu-1401.rom@000D] [ROM:pc1403/introm.bin@0000] [ROM:pc1403/introm.bin@000D] [ROM:pc1403/introm.bin@009F] |
| The PC-1401 internal ROM reads the LCD area through `LIDP 6000`; the PC-1403 one clears 3000–30BF | [ROM:pc1401/cpu-1401.rom@004B] [ROM:pc1403/introm.bin@004B] |
| The two internal ROMs share code: an identical 144-byte table sits at 09B0 (PC-1401) and 0796 (PC-1403) | byte comparison |
| PC-1403 I/O paths located: tape write INTROM 0900–0BFF, tape read bank 0A 5700–5FFF; 11-pin device select bank 09 4A82 (printer) and bank 0A 6312/658E (codes 00, 0F, 10, 20, 41, 45); CE-126P byte and line output bank 09 4A13/4C63; CE-140F byte layer bank 0A 6672–67FF and its commands 6800–7FFF; PC-1460-style serial port bank 0A 4700–50FF, bank 09 5600–5DFF, INTROM 13FB–1445; cold start, RAM probe and MEMORY ALL CLEAR bank 0A 4100–48FF. Protocols: [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md), [../Shared/Tape-Format.md](../Shared/Tape-Format.md), [../Shared/15-Pin-Serial.md](../Shared/15-Pin-Serial.md) | [ROM:pc1403/introm.bin@0900] [ROM:pc1403/extrom0a.bin@57F5] [ROM:pc1403/extrom0a.bin@6672] [ROM:pc1403/extrom09.bin@4A82] |
| Suspected ROM bugs (`***` in the listings): CE-126P byte wait without time-out or BRK (bank 09 4A34); dead ERROR 8 tails (bank 09 4AE3, bank 0A 6377); the password-block checksum is never compared (bank 0A 5841); an ASCII disk file starting with CR or 1A hangs (bank 0A 6F34); 76E9 does not test the carry after the select | [ROM:pc1403/extrom09.bin@4A34] [ROM:pc1403/extrom0a.bin@5841] [ROM:pc1403/extrom0a.bin@6F34] |
| ROM bug, confirmed: the small-argument series of HSN and AHS (magnitude below 1E-3, HYP_SMALL) uses the constant 7 where 6 is needed (`ORIM 60` turns the 3 into 7), so the result is off by x³/42. A PC-1403H gives `HSN 0.0009` = 9.000001041E-04; the correct value is 9.000001215E-04 | [ROM:pc1403/extrom08.bin@5546] [HW:2026-12-01 PC-1403H] |
| Suspected ROM bugs in bank 08 (code reading, `***` in the listing): DELETE's block move counts K with `JRNZ`, then L with `JRNC`, so when the bytes after the range (FF mark included) are a multiple of 256 it moves 256 bytes too many and FF03 ends 256 too high (78C0); RENUM writes a wrong length byte for a target with leading zeros (`GOTO 020`) and stops with ERROR 9 on `THEN LOAD`, which a program may contain (7D6D, 7CF5); a single subscript in HEX form loses the array letter (5EB4); `GOTO 0+20` (and `GOTO 70000-60000`) is ERROR 4, because a literal that is no valid line number is rejected before the operator after it is seen (735B); the text expander stops at any page crossing (XL = 00), not only at FF00, so a string that crosses a page may show cut off in PRINT (6B0B, bank 09 52B2). Refuted: a page crossing in the string compare (strings are always in FE60–FEAF) | [ROM:pc1403/extrom08.bin@78C0] [ROM:pc1403/extrom08.bin@7D6D] [ROM:pc1403/extrom08.bin@7CF5] [ROM:pc1403/extrom08.bin@5EB4] [ROM:pc1403/extrom08.bin@735B] [ROM:pc1403/extrom08.bin@6B0B] [ROM:pc1403/extrom09.bin@52B2] |
| Bank 08 has no 55 marker (7FFE–7FFF = FF FF). DELETE and RENUM (77C6–7EE3) are the PC-1425's bank-09 code 5C96–63B3 moved by 1B30 (113 of 1822 bytes differ, the relocated addresses); 6975 and 69FA are the PC-1425's BASIC and TEXT commands, relocated and unreachable | [ROM:pc1403/extrom08.bin@7FFE] [ROM:pc1403/extrom08.bin@77C6] [ROM:pc1425/b1-1425.bin@5C96] [ROM:pc1403/extrom08.bin@6975] |
| Fischel's "Rom Liste" is a raw disassembly of the PC-1401 internal ROM (decimal addresses, no comments). It confirms the decoding but adds no names | [S:FISCHEL-1401-SH p.86-95] |

## Open-paths ledger

One row per region or routine that is not understood yet. *Settle by*: **DOC** = a book or listing, **ROM** = static
reading, **EMU** = run a scenario in the emulator and trace it (pass 2 onward). Close a row by naming the region
in the `.ann` (with a citation) and deleting the row.

| Image | Range | What it probably is | Settle by |
|---|---|---|---|
| PC1401-BAS | A995–AA90, AD48–AE08 | around the keyword table: a per-letter index of pointers before it (AA79…), data after it | ROM |
| PC1401-BAS | 9D00–A0E5, A1D5–A498, BCFC–BE71, C0D8–C8A2, D098–D1B0 | statement/function routines reached only through the keyword dispatch, or constant tables | ROM after the keyword table; EMU: run each BASIC keyword |
| PC1401-BAS | D3C9–FFFF | repeating `00 01` / `00 FF` pattern: probably unused mask-ROM space | ROM: confirm no pointer into it |
| PC1401-CPU | 09B0–0A3F | table shared with the PC-1403 (0796) | ROM/DOC |
| PC1401-CPU | 1B6E–1FFF | 1170 bytes not reached: code entered through a table, or constants | EMU: trace power-on, CLOAD/CSAVE, LPRINT |
| PC1403-INTROM | 0796–0825 | same table as PC-1401 09B0 | ROM/DOC |
| PC1403-INTROM | 1E72–1FFF | regular structure (`M…M…M` every 4 bytes): table | ROM |
| PC1403-BANK0B | 40EF–455C | regular `A.A.A.B.B.…` pattern: a table indexed by letters (variables? keywords?) | ROM |
| PC1403-BANK0B | 6297–6359 | error and message strings ("IMPOSSIBLE CALCULATION", "MEMORY OVER", …) | ROM: name them |
| PC1403-BANK0B | 7A16–7FFF | mostly fill, contains "SHARP" | ROM |
| all | cross-bank calls | the far-call stubs (FAR09_xx, V0A_xx, ROM 1D6E) name their bank in the reviewed ranges; elsewhere a call into 4000–7FFF still does not say which bank, and those targets are not followed | ROM: annotate the remaining stubs' callers with the bank |

## Next passes

1. **Pass 1b (ROM, no emulator)**: annotate the bank-switch routine and the keyword tables. Add `name`/`h` lines from
   the PC-140x system-RAM and memory-map pages (every `LIDP` of a known system address gets that address's name),
   and from Fischel, Schulze, Lehmayr's ROM routines and the PC-14xx internals notes, with citations.
2. **Pass 2+ (EMU)**: the emulator needs a headless mode with an instruction trace, a coverage map and RAM watch.
   Each scenario (a key sequence or a BASIC line) is stored under `PC-140x/scenarios/` and cited as
   `[EMU:<scenario>]`. Each pass picks ledger rows, runs the scenario, adds the traced entry points and names
   to the `.ann`, and closes or narrows the rows. Unexecuted regions in the coverage map become the next targets.
