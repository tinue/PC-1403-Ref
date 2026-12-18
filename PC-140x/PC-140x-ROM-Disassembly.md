# PC-140x ROM disassemblies

Summary: What the annotated disassemblies of the PC-1401/1402, PC-1403/1403H and PC-1421 ROMs cover, how to use them, and structural findings.
Scope: PC-1401, PC-1402 (the same ROMs), PC-1403, PC-1403H (the same ROMs), PC-1421
Sources: ROM:pc1401/*, ROM:pc1403/*, ROM:pc1421/*, ROM:pc1425/b1-1425.bin, FISCHEL-1401-SH
Status: ROM-verified. The three listings are finished (December 2026): every routine is named, headed and commented, the comments were reviewed against the code, and every image rebuilds byte-identical.

**To answer "what does the ROM do at X", grep the `.asm` for the address** (every line carries it in the comment column),
not the hex dump. The listings are public: PC-1403-ROM `disasm/pc1403h/`, `disasm/pc1401/` and `disasm/pc1421/`, also in
Calc-U-SDK `machines/<machine>/disasm/`. Their sources are in the maintainer's private PC-1403-ROM-Dev: `disasm/rom/<model>/*.asm`,
with symbol tables in `disasm/notes/<TARGET>-Symbols.md`. In the listings `?` marks a probable reading and `***` a suspected ROM bug
or a quirk. The bugs are collected in [PC-140x-ROM-Defects.md](PC-140x-ROM-Defects.md), the tests for real machines in
[PC-140x-ROM-Hardware-Tests.md](PC-140x-ROM-Hardware-Tests.md).

## Images

| Target | Image | Window | Not code |
|---|---|---|---|
| PC1401-CPU | `roms/pc1401/cpu-1401.rom`, SC61860A08 | 0000–1FFF | constants, tables |
| PC1401-BAS | `roms/pc1401/bas-1401.rom` | 8000–FFFF | keyword and key tables, character generator; D3C9–FFFF is unused |
| PC1403-INTROM | `roms/pc1403/introm.bin`, SC61860A31 | 0000–1FFF | constant table 0796–0825 |
| PC1403-BANK08 | `roms/pc1403/extrom08.bin` | 4000–7FFF, bank 08 | BASIC interpreter; keyword and key tables |
| PC1403-BANK09 | `roms/pc1403/extrom09.bin` | bank 09 | display, printer; character generator; half empty |
| PC1403-BANK0A | `roms/pc1403/extrom0a.bin` | bank 0A | start, tape, serial, CE-140F; texts, old-series code table 55E0 |
| PC1403-BANK0B | `roms/pc1403/extrom0b.bin` | bank 0B | CAL mode, matrices; romaji table 4100–4507, texts 6297–6359 |
| PC1421-CPU | `roms/pc1421/cpu-1421.rom`, SC61860A12 | 0000–1FFF | constants, tables |
| PC1421-BAS | `roms/pc1421/bas-1421.rom` | 8000–FFFF | tables; F200–FFFF is unused |

Bank selection: write 08–0B to 3C00 (see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md)).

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
| Bank 08 has no 55 marker (7FFE–7FFF = FF FF). DELETE and RENUM (77C6–7EE3) are the PC-1425's bank-09 code 5C96–63B3 moved by 1B30 (113 of 1822 bytes differ, the relocated addresses); 6975 and 69FA are the PC-1425's BASIC and TEXT commands, relocated and unreachable | [ROM:pc1403/extrom08.bin@7FFE] [ROM:pc1403/extrom08.bin@77C6] [ROM:pc1425/b1-1425.bin@5C96] [ROM:pc1403/extrom08.bin@6975] |
| Fischel's "Rom Liste" is a raw disassembly of the PC-1401 internal ROM (decimal addresses, no comments). It confirms the decoding but adds no names | [S:FISCHEL-1401-SH p.86-95] |
