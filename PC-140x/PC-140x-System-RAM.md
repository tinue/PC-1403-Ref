# PC-140x system RAM: pointers, buffers and system variables

Summary: PC-140x system variables, BASIC pointers, buffers, variable area, reserving machine-code space.
Scope: PC-1401 (= EL-5500II), PC-1402, PC-1421 (= EL-5510), PC-1403, PC-1403H (= EL-5500III). Region overview in [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md) and [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md).
Sources: FISCHEL-1401-SH, SCHULZE-1403-SPB, LAUE-1403-SH, HRAST-1403-NOTES, PC14XX-INTERNALS, POCKETTOOLS-EN, SHARPER-CLUBZEITSCHRIFT-02-1986, FFXX68-EXTROM09, ROM:pc1401, ROM:pc1403, ROM:pc1421
Status: cited; entries marked "ROM" in the last column are also referenced by `LIDP` in the ROM dumps (the meaning is from the book unless stated).

Pointers are 2 bytes, **low byte first** [S:FISCHEL-1401-SH p.47] [S:SCHULZE-1403-SPB p.206]. Fischel's authors
give decimal addresses; they are converted here. "ROM" in a source column means the address appears as an `LIDP`
operand in the dump, which confirms that the system uses it, not what it means.

## Common rules

| Item | PC-1401/1402 | PC-1421 | PC-1403/1403H | Source |
|---|---|---|---|---|
| fixed variable `X` / `X$` (8 bytes) | 48A0 − 8·ASC(X) (decimal 18592 − 8·ASC) | 4850 − 8·ASC(X) | FDE0 − 8·ASC(X) (decimal 64992 − 8·ASC) | [S:FISCHEL-1401-SH p.17] [S:LAUE-1403-SH p.17] [ROM:pc1401/cpu-1401.rom@0478] [ROM:pc1421/cpu-1421.rom@0478] [ROM:pc1403/introm.bin@0490] |
| fixed variable block | 45D0 (Z) – 469F (A) | 4580 – 464F | FB10 (Z) – FBDF (A) | same |
| string in a fixed variable | byte 0 = F5, bytes 1–7 = up to 7 characters, padded with 00 | | same | [S:FISCHEL-1401-SH p.18-19] [S:LAUE-1403-SH p.26] |
| BASIC start pointer → | the FF start marker; first line one byte later | | same | [S:FISCHEL-1401-SH p.54] [S:SCHULZE-1403-SPB p.148] |
| `NEW` | writes FF behind the start marker and sets end = start + 1; the old program stays in RAM | | same | [S:FISCHEL-1401-SH p.20] [S:SCHULZE-1403-SPB p.148] |
| Reserving machine-code space | set the start pointer higher (low/high byte), then `NEW` | | `POKE &FF01,…` then `NEW` | [S:FISCHEL-1401-SH p.54] [S:PC14XX-INTERNALS] [S:POCKETTOOLS-EN p.38] |

Example for the PC-1403: in RUN mode type `POKE &FF01,&30,&E8` (ENTER), switch to PRO mode, type `NEW` (ENTER). This moves the BASIC start from E030 to E830 and leaves E030–E82F
(2 KB) free; MEM drops from 6878 to 4830 [S:PC14XX-INTERNALS]. Typed as one line, `POKE &FF01,&30,&E8: NEW`
gives ERROR 1: a direct command takes one statement only [HW:2026-11-30 maintainer's SC61860 machines].

## PC-1401 / PC-1402 (system area 46A0–47FF)

Saretz's list [S:FISCHEL-1401-SH p.78-80] was made on an old-ROM PC-1401 [S:FISCHEL-1401-SH p.44]; Gindhart's and
Birkicht's pages do not say which version.

| Address | Size | Meaning | Source |
|---|---|---|---|
| 46A0 | 8 | BCD value used by the CPU ROM's register-save routines (meaning unknown) | [ROM:pc1401/cpu-1401.rom@0434] |
| 46A8 | 8 | BCD value; sits where the PC-1403 ROM uses FFE8 (memory M), so probably M (unverified) | [ROM:pc1401/cpu-1401.rom@03F2] |
| 46B5 | 2 | pointer to just before the last executed statement | [S:FISCHEL-1401-SH p.78] ROM |
| 46B8 | 1 | printer: 0 = connected and on, 15 = off or absent | [S:FISCHEL-1401-SH p.46-47] ROM |
| 46B9 | 2 | pointer into the input/output buffer | [S:FISCHEL-1401-SH p.78] ROM |
| 46BD | 1 | 4 = printer on, else 0 | [S:FISCHEL-1401-SH p.47] ROM |
| 46C0 | 1 | F5: the password is stored like a string variable | [S:FISCHEL-1401-SH p.49] |
| 46C1 | 7 | password characters (Gindhart: 46C1–46C8) | [S:FISCHEL-1401-SH p.49] [S:FISCHEL-1401-SH p.23] |
| 46D7 | 1 | PRINT=LPRINT flag: 8 = on, 0 = off (Saretz p.78); "any value ≥ 58" (Saretz p.47); `POKE 18135,58` / `,0` (Birkicht) | [S:FISCHEL-1401-SH p.78] [S:FISCHEL-1401-SH p.47] [S:FISCHEL-1401-SH p.40] ROM |
| 46D8 | 1 | WAIT interval flag: 2 = on, 6 = off | [S:FISCHEL-1401-SH p.78] ROM |
| 46D9 | 1 | password protection: 32–63 on, 0–31 off (bit 5); Gindhart reads 40 / 8 | [S:FISCHEL-1401-SH p.78] [S:FISCHEL-1401-SH p.23] ROM |
| 46DC | 2 | ROM address of the last executed statement (Saretz prints "18140 L / 18140 H") | [S:FISCHEL-1401-SH p.78] |
| 46E1 | 2 | **BASIC start pointer**; default 3800 (PC-1401), 2000 (PC-1402) | [S:FISCHEL-1401-SH p.51] [S:FISCHEL-1401-SH p.78] [ROM:pc1401/bas-1401.rom@8A7F] |
| 46E3 | 2 | **BASIC end pointer** (→ FF end marker) | [S:FISCHEL-1401-SH p.51] [S:FISCHEL-1401-SH p.79] ROM |
| 46E5 | 2 | WAIT duration | [S:FISCHEL-1401-SH p.51] ROM |
| 46EB | 2 | address of the last used fixed variable | [S:FISCHEL-1401-SH p.79] ROM |
| 46EE | 2 | address of the variable last read by INPUT | [S:FISCHEL-1401-SH p.79] ROM |
| 46F3 | 1 | FOR level: 6, 24, 42, 60, 78, 96 = 0…5 open loops | [S:FISCHEL-1401-SH p.79] ROM |
| 46F4 | 1 | GOSUB level: 104, 106, … 124 = 0…10 | [S:FISCHEL-1401-SH p.79] ROM |
| 46F9 | 1 | USING: digits before the point | [S:FISCHEL-1401-SH p.79] |
| 46FA | 1 | USING: digits after the point, +1 | [S:FISCHEL-1401-SH p.79] |
| 46FB | 1 | USING: string width | [S:FISCHEL-1401-SH p.79] |
| 46FC | 2 | **lowest variable address**: start of arrays and two-letter variables; 45D0 when there are none; MEM is computed from it | [S:FISCHEL-1401-SH p.51] [S:FISCHEL-1401-SH p.79] ROM |
| 46FE | 2 | start address of the BASIC program ("first statement") | [S:FISCHEL-1401-SH p.79] ROM |
| 4700 | 2 | cursor address after BREAK or error | [S:FISCHEL-1401-SH p.79] ROM |
| 4702 | 2 | address of the next statement after BREAK (for CONT) | [S:FISCHEL-1401-SH p.79] ROM |
| 4704 | 2 | address where an error occurred | [S:FISCHEL-1401-SH p.79] |
| 4706 | 5 × 18 | FOR stack, loops 1–5 at 4706, 4718, 472A, 473C, 474E; each: loop-variable address (2), end value (7, BCD as a fixed variable without byte 7), STEP (7), address after the FOR (2) | [S:FISCHEL-1401-SH p.79-80] |
| 4760 | 19 | USING format string (Saretz: "18 bytes", 18272–18290) | [S:FISCHEL-1401-SH p.80] |
| 47B0 | 80 | input/output buffer (Saretz 18352–18431; Gindhart 18351–18430) | [S:FISCHEL-1401-SH p.80] [S:FISCHEL-1401-SH p.24] [ROM:pc1401/cpu-1401.rom@026C] |
| 6068 | 20 | GOSUB return addresses 1–10 (in the display RAM) | [S:FISCHEL-1401-SH p.80] |

The FOR and GOSUB "levels" are the low bytes of stack pointers: 46F3 = 06 + 18·n points into 4706… (page 47), and
46F4 = 68 + 2·n into 6068… (page 60) (derived from the values above).

PC-1402: same system area; only the BASIC start differs (2000) [S:POCKETTOOLS-EN p.38] [ROM:pc1401/bas-1401.rom@8AD3].

## PC-1421 differences

| Address | Size | Meaning | Source |
|---|---|---|---|
| 4580 | 208 | fixed variables Z…A (moved down by 80 bytes) | [ROM:pc1421/cpu-1421.rom@0478] [S:SHARPER-CLUBZEITSCHRIFT-02-1986 p.30] |
| 4650 | 80 | ten 8-byte BCD registers of the financial functions (4650, 4658, … 4698) | [ROM:pc1421/bas-1421.rom@933D] |
| 46A0–47FF | | as PC-1401 (the ROM uses the same addresses: 46B8, 46D7–46D9, 46E1, 46E3, 46FC, 4700, 47B0 …) | [ROM:pc1421/bas-1421.rom@8AAE] |

Sharper's MEM-saving routine uses 46FC = 17792 (4580) for the "PC-1421/22" and 17872 (45D0) for the PC-1401/02
[S:SHARPER-CLUBZEITSCHRIFT-02-1986 p.30].

## PC-1403 / PC-1403H

Main list: Schulze [S:SCHULZE-1403-SPB p.205-210]. Hrast's handwritten "important addresses" [S:HRAST-1403-NOTES p.12]
and the compiled PC14XX notes [S:PC14XX-INTERNALS] agree where they overlap. Addresses below FB10 move with the RAM
size; FB10 and above are fixed (see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#ram-placement)).

### Small system RAM (RAM base + 00 … 2F)

| Address (8 KB / 32 KB) | Size | Meaning | Source |
|---|---|---|---|
| E000 / 8000 | 48 | copies of system variables; can be read but `POKE` there has no lasting effect; checked after power-on | [S:SCHULZE-1403-SPB p.204] |
| E006 / 8006 … | 42 | copy of FF00–FF29 | [S:PC14XX-INTERNALS] |
| E007 / 8007 | 2 | copy of the BASIC start pointer FF01 | [S:SCHULZE-1403-SPB p.206] |
| E009 / 8009 | 2 | copy of the BASIC end pointer FF03 | [S:SCHULZE-1403-SPB p.206] |
| E00B / 800B | 2 | copy of the MERGE pointer FF05 | [S:SCHULZE-1403-SPB p.207] |
| E00F / 800F | 8 | copy of the password FF09–FF10 | [S:SCHULZE-1403-SPB p.207] |
| E030 / 8030 | 1 | FF: start marker of the BASIC area | [S:LAUE-1403-SH p.18] [ROM:pc1403/extrom0a.bin@41DA] |

### Large system RAM (FB10–FFFF)

| Address | Size | Meaning | Source |
|---|---|---|---|
| FB10 | 208 | fixed variables Z…A | [S:SCHULZE-1403-SPB p.205] [S:LAUE-1403-SH p.17] ROM |
| FC00 | 2 | ROM version bytes written by `CALL &1FD0` (FC00 from bank 09, FC01 from bank 0B; 1 = 0223, 2 = 0229, 3 = 0233) | [S:SCHULZE-1403-SPB p.205] [ROM:pc1403/introm.bin@1FD0] |
| FC40 | 12 | result of the matrix determinant operation (unverified) | [S:PC14XX-INTERNALS] |
| FC50 | 176 | "probably for disk operations" (unverified) | [S:PC14XX-INTERNALS] |
| FD60 | 24 | display buffer: character codes of the 24 positions shown (Schulze: FD60–FD78) | [S:SCHULZE-1403-SPB p.205] [S:PC14XX-INTERNALS] ROM |
| FE06 | 5 × 18 | FOR stack, loops 1–5 at FE06, FE18, FE2A, FE3C, FE4E; each: loop-variable address − 1 (2), end value (7), STEP (7), address − 1 of the statement after the FOR (2) | [S:SCHULZE-1403-SPB p.205-206] [S:HRAST-1403-NOTES p.12] |
| FE60 | 78–80 | string buffer: strings, PRINT and USING format (Schulze FE60–FEAD, PC14XX FE60–FEAF) | [S:SCHULZE-1403-SPB p.206] [S:PC14XX-INTERNALS] |
| FEB0 | 80 | input/output buffer: every key typed; the interpreter reads direct commands from here | [S:SCHULZE-1403-SPB p.206] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/introm.bin@03A2] |
| FF01 | 2 | **BASIC start pointer** (→ FF marker); default RAM base + 30 (E030 / 8030) | [S:SCHULZE-1403-SPB p.206] [S:LAUE-1403-SH p.20] ROM |
| FF03 | 2 | **BASIC end pointer** (→ FF end marker) | [S:SCHULZE-1403-SPB p.206] [S:LAUE-1403-SH p.20] ROM |
| FF05 | 2 | MERGE pointer: start of the last merged program block | [S:SCHULZE-1403-SPB p.206-207] ROM |
| FF07 | 2 | **variable pointer**: start of the most recently created array or two-letter variable; FB10 when none | [S:SCHULZE-1403-SPB p.207] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom0a.bin@45BD] |
| FF09 | 8 | password: FF09 = F5, FF0A–FF10 up to 7 characters (00-terminated) | [S:SCHULZE-1403-SPB p.207] [S:LAUE-1403-SH p.26] |
| FF11 | 1 | flags; 128 = `MEMORY ALL CLEAR O.K.?` pending | [S:HRAST-1403-NOTES p.12] |
| FF12 | 1 | PRINT=LPRINT: 8 on, 0 off | [S:SCHULZE-1403-SPB p.207] [S:HRAST-1403-NOTES p.12] ROM |
| FF13 | 1 | WAIT interval: 2 off, 6 on (with arrays present 198 / 194); Hrast: bit value 4 = WAIT | [S:SCHULZE-1403-SPB p.207] [S:HRAST-1403-NOTES p.12] ROM |
| FF14 | 1 | password protection active when bit 5 (32) is set | [S:SCHULZE-1403-SPB p.208] [S:LAUE-1403-SH p.26-27] ROM |
| FF16 | 1 | mode: 0 BASIC, 64 TEXT, 128 Japanese printer mode (with 303C bit 0, codes A0–DF show katakana) | [S:SCHULZE-1403-SPB p.208] [S:HRAST-1403-NOTES p.12] ROM |
| FF1C | 2 | set to FB10 at cold start (meaning unknown) | [ROM:pc1403/extrom0a.bin@45B4] |
| FF1E | 1 | saved stack pointer R | [S:HRAST-1403-NOTES p.12] ROM |
| FF1F | 1 | RAM-size bits; converted to the RAM base F8/F0/E0/C0/80 | [ROM:pc1403/introm.bin@1173] |
| FF2C | 2 | RESTORE/READ pointer | [S:SCHULZE-1403-SPB p.208] ROM |
| FF2E | 2 | address − 1 of the last used fixed variable | [S:SCHULZE-1403-SPB p.208] [S:HRAST-1403-NOTES p.12] ROM |
| FF30 | 1 | type of that variable: 0 string, 136 numeric | [S:SCHULZE-1403-SPB p.208] |
| FF31 | 2 | address − 1 of the variable last read by INPUT or AREAD | [S:SCHULZE-1403-SPB p.208] [S:HRAST-1403-NOTES p.12] ROM |
| FF35 | 1 | FOR level: 6, 24, 42, 60, 78, 96 = 0…5 | [S:SCHULZE-1403-SPB p.209] [S:HRAST-1403-NOTES p.12] ROM |
| FF36 | 1 | GOSUB level: 172 = 1, 174 = 2, … 192 = 10 (Schulze) | [S:SCHULZE-1403-SPB p.209] ROM |
| FF3B | 1 | character code of the last DEF key used | [S:SCHULZE-1403-SPB p.209] |
| FF41 | 1 | USING: digits before the point | [S:SCHULZE-1403-SPB p.209] |
| FF42 | 1 | USING: digits after the point | [S:SCHULZE-1403-SPB p.209] |
| FF43 | 1 | USING: string width | [S:SCHULZE-1403-SPB p.209] |
| FF47 | 2 | WAIT interval | [S:SCHULZE-1403-SPB p.209] [S:PC14XX-INTERNALS] ROM |
| FF4F | 2 | cursor/display coordinates (Hrast's note is hard to read; unverified) | [S:HRAST-1403-NOTES p.12] ROM |
| FF52 | 1 | printer: 0 on, 15 off | [S:SCHULZE-1403-SPB p.209] [ROM:pc1403/extrom09.bin@4A21] |
| FF5E | 1 | key code stored by `CALL &14BF` / `CALL &149A` | [S:SCHULZE-1403-SPB p.209] [S:SCHULZE-1403-SPB p.214] ROM |
| FF69 | 2 | cursor position at ERROR | [S:SCHULZE-1403-SPB p.209] |
| FF6C | 2 | pointer to the end of the display string (secondary source) | [S:FFXX68-EXTROM09] ROM |
| FF71 | 2 | saved bank / registers during a banked call | [ROM:pc1403/introm.bin@1D9B] |
| FF8C | 3 | jump `JP 40xx` built by the CPU ROM to enter a bank | [ROM:pc1403/introm.bin@1E2A] |
| FF8F | 1 | bank number for the next banked call | [ROM:pc1403/introm.bin@1D4C] [ROM:pc1403/introm.bin@1DAD] |
| FF98 | 2 | start of the merged program block currently in use | [S:SCHULZE-1403-SPB p.209-210] ROM |
| FF9C | 1 | serial port: 128 open, 0 closed | [S:SCHULZE-1403-SPB p.210] ROM |
| FF9D | 1 | serial port: end-of-text code | [S:SCHULZE-1403-SPB p.210] |
| FF9E | 1 | serial port: baud rate, 1 = 300, 2 = 600, 4 = 1200 | [S:SCHULZE-1403-SPB p.210] |
| FF9F | 1 | serial port: CR/LF, BASIC code, stop bits, parity, word length | [S:SCHULZE-1403-SPB p.210] ROM |
| FFA0 | 2 | printer format: characters per line (CONSOLE) | [S:SCHULZE-1403-SPB p.210] ROM |
| FFAC | 20 | GOSUB return addresses 1–10 | [S:SCHULZE-1403-SPB p.210] |
| FFE8 | 8 | calculator memory M | [S:SCHULZE-1403-SPB p.210] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/introm.bin@040A] |
| FFF0 | 8 | last calculation | [S:HRAST-1403-NOTES p.12] |
| FFF8 | 8 | last value computed or assigned ("answer") | [S:SCHULZE-1403-SPB p.210] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/introm.bin@1218] |

- Schulze writes the 2-byte entries as e.g. "65285-65286 &FF04-&FF05" for the MERGE pointer and "&FE0E-&FE15" for the
  STEP value; his decimal figures (FF05–FF06, FE0F–FE15) are taken here [S:SCHULZE-1403-SPB p.205-206].
- The FOR level byte is the low byte of a pointer into the FOR stack (FE06 + 18·n), as on the PC-1401 (derived).
  For GOSUB the PC-1401 pattern (68 + 2·n, stack at 6068) would give AC + 2·n for a stack at FFAC, i.e. 172 = 0 levels;
  Schulze writes 172 = 1 (open question).
- Display memory, status bits and the bank-switch scratch at 3000–30BF are in
  [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#display-ram-and-scratch-3000-30bf).

### A program in RAM: what the ROM keeps (emulator)

In Calc-U-1403 (PC-1403H, cold boot, ENTER at `MEMORY ALL CLEAR O.K.?`) [EMU:c1403-program-pointers]:

| Event | System RAM afterwards |
|---|---|
| Cold boot, ENTER | FF01 = FF05 = 8030, FF03 = 8031, FF07 = FB10; FF09–FF10 00; FF14 = 00 |
| Lines typed in PRO mode | FF03 moves to the new end marker; FF05 stays at the start (8030); FF07 stays, also with an array present (`DIM B(5)` → FF07 = FAD9, kept when a line is added); FF14 = 08 from the first line on (bit 3, meaning unknown; `NEW` leaves it) |
| `NEW` | FF03 = start + 1; FF13 06 → 02 |
| Pointer copies at RAM base + 6 (8006 …) | written by the ROM when it stores a typed line and when it powers down (POWER OFF); a `POKE`-like write of FF03 alone is not copied while the machine waits for a key |
| Lines written into RAM by hand (FF marker, lines, FF marker), FF03 set, FF05 = start | `RUN` runs them; after POWER OFF and ON the program and FF03 are kept and the copy at 8009 matches |

So a loaded program needs FF01 (unchanged), FF03 and the two markers; FF05 = start is what typing leaves. What `CLOAD`
itself writes (FF05, FF07, the variables, the password) is not observed yet: the emulator has no tape
([Open-Questions.md](../Open-Questions.md#pc-1403-what-cload-writes-into-the-system-ram)).

`PASS "ABC"` in RUN mode with a program in memory writes FF09 = F5, FF0A–FF0C = 41 42 43, FF0D–FF10 = 00, and sets FF14
bit 5 (08 → 28); the copies at 800F … follow at once. With no program (after `NEW`) the same `PASS` changes nothing
[EMU:c1403-pass]. This matches the password layout above [S:SCHULZE-1403-SPB p.207-208] [S:LAUE-1403-SH p.26-27].

## Internal RAM 30–3F

No catalogued source documents how these ROMs use 30–3F; the CPU page only says "system, do not change"
([../CPU/SC61860-Programmers-Model.md](../CPU/SC61860-Programmers-Model.md)). ROM observations:

| Fact | Source |
|---|---|
| Both ROMs address every byte 30–3F with `LP`/`LIP` (linear-sweep count, approximate) | [ROM:pc1401/bas-1401.rom@8AA6] [ROM:pc1403/extrom0a.bin@43EA] |
| Cold start clears bits 3 and 4 of (32) (`ANIM E7`) on both machines; the PC-1401 also sets (38) = A0 | [ROM:pc1401/bas-1401.rom@8AA6] [ROM:pc1403/extrom0a.bin@43EA] |
| PC-1403 cold start computes the BASIC start (RAM base + 30) into (2A, 2B) | [ROM:pc1403/extrom0a.bin@41DA] |
| When BASIC `CALL`s machine code, X (04, 05) holds the interpreter's current position in the program | [S:SCHULZE-1403-SPB p.258] |
| The BCD operation registers 10–2F are the numeric work area (used by the PC-1403 maths entry points) | [S:FFXX68-EXTROM08] |

Mapping the individual bytes is ROM work for a later phase.
