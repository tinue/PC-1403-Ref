# PC-1245 / PC-1250 / PC-1251 / PC-1255 memory map

Summary: Memory map of the PC-1245/1250/1251/1255: ROM, RAM, display F800, system RAM, ML area.
Scope: the old series — PC-1245, PC-1250, PC-1250A, PC-1251, PC-1251H, PC-1255, Tandy PC-3; the PC-1252/1253 share the layout of system RAM and display but have ROMs of their own, see [PC-1253-ROM.md](PC-1253-ROM.md). Not PC-1260/1261/1262: see [PC-1260-Memory-Map.md](PC-1260-Memory-Map.md). Model differences: [PC-125x-126x-Machine-Overview.md](PC-125x-126x-Machine-Overview.md).
Sources: SM-1250, PCN-ISSUE-24, PCN-ISSUE-26, PCN-ISSUE-40, PCN-ISSUE-42, ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I, PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP, TRS-80-PC-3-OWNERS-MANUAL, POCKETTOOLS-EN, POCKEMUL-PC-1251-ROM-INSTRUCTION-DETAIL-FR, YAGSHI-POCKETCOM-JP, ROM:pc1250/cpu-1250.rom, ROM:pc1250/bas-1250.rom, ROM:pc1245/bas-1245.rom, GH-SC61BOX
Status: cited; RAM probing, BASIC start pointer, display clear and cold-start values ROM-verified; mirror images rest on PCN only.

## 64 KB map

The CPU outputs A0–A14 and makes the chip enables itself: FO5 = BASIC ROM, FO3 = "basic RAM", FO4 = "expansion
RAM" (PC-1251), BO8 = LCD driver [S:SM-1250 p.7] [S:SM-1250 p.11].

| From | To | Use | Notes | Source |
|---|---|---|---|---|
| 0000 | 1FFF | CPU mask ROM (SC61860A02) | not readable with PEEK | [S:SM-1250 p.5] [S:PCN-ISSUE-26 p.2] |
| 2000 | 200B | optional module header, tested by the BASIC ROM | if 2000–2003 = 50 51 52 53, the ROM reads 2004–2006 (flag + address), 2007–2009 (flag + address) and 200A–200B; nothing in the sources names such a module (unverified) | [ROM:pc1250/bas-1250.rom@6A51] [ROM:pc1250/bas-1250.rom@687D] [ROM:pc1250/bas-1250.rom@4B5A] [ROM:pc1250/bas-1250.rom@4656] |
| 2000 | 3FFF | nothing known | | [S:PCN-ISSUE-26 p.2] |
| 4000 | 7FFF | BASIC ROM, 16 KB (LH532916) | layout below | [S:SM-1250 p.4] [S:PCN-ISSUE-26 p.2-3] |
| 8000 | 9FFF | not used | PCN-24 reports RAM images here, see notes | [S:PCN-ISSUE-26 p.2] |
| A000 | B7FF | RAM on 10 KB machines (PC-1251H, PC-1255) | | [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.2-3] [ROM:pc1250/bas-1250.rom@4604] |
| B800 | BFFF | RAM on PC-1251, PC-1250A and the 10 KB machines (FO4 chip on the PC-1251) | | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.17-18] [S:SM-1250 p.11] |
| C000 | C7FF | RAM on every model (FO3 chip): BASIC area top, variables, system RAM | layout below | [S:PCN-ISSUE-26 p.2-3] [S:SM-1250 p.11] |
| C800 | CFFF | not used (PC-1250) | | [S:PCN-ISSUE-26 p.2] |
| D000 | DFFF | image of C000–CFFF "where memory exists" | | [S:PCN-ISSUE-26 p.2] |
| E000 | EFFF | image of F000–FFFF | | [S:PCN-ISSUE-26 p.2] |
| F000 | F7FF | not used | | [S:PCN-ISSUE-26 p.2] |
| F800 | F8BF | SC43536 RAM (3 × 64 bytes): LCD image, status bits, system RAM | layout below | [S:SM-1250 p.8] [S:PCN-ISSUE-26 p.2-3] |
| F8C0 | F8FF | reads FF | | [S:PCN-ISSUE-26 p.2] |
| FA00 | FFFF | images of F800–F8FF in each page (FA00, FB00 … FF00) | PCN lists no image at F900 | [S:PCN-ISSUE-26 p.2] |

Notes:

- PEEK on an address with nothing behind it returns the high byte of the address ("the page is echoed"); `PEEK 0`
  gives 00 [S:PCN-ISSUE-24 p.2].
- PCN issue 24 (an early report) saw user RAM at 8000–87FF repeated every 2 KB up to C000 and, on a PC-1251, more
  RAM at C000 imaged at D000 [S:PCN-ISSUE-24 p.2]. Issue 26 gives the map above with RAM at C000–C7FF and 8000–BFFF
  unused on the PC-1250 [S:PCN-ISSUE-26 p.2]. The cold-start probe needs both: B800 must not be RAM on the PC-1250
  (issue 26), and on the PC-1251 its 2 KB must appear again at B000 (issue 24), or the probe would go on downwards; see
  *RAM placement*.
- With the SC43536's 8-bit address latch (ϕAL), its 256-byte page repeating through F800–FFFF is plausible; how
  F900 and E000–EFFF behave has not been checked against hardware (unverified).

## BASIC ROM (4000–7FFF)

PCN's ROM map, spot-checked against the dump [S:PCN-ISSUE-26 p.3]:

| From | To | Content | Check |
|---|---|---|---|
| 4000 | 4020 | `JP` table (11 entries) | 79 7F 21 … [ROM:pc1250/bas-1250.rom@4000] |
| 4021 | 402F | messages BREAK, IN, ERROR (old character code) | [ROM:pc1250/bas-1250.rom@4021] |
| 4030 | 4063 | keyword addresses by initial letter | |
| 4064 | 4129 | keyword addresses by token | |
| 412A | 43DF | keyword table: length/type byte, name, token, handler high/low | [ROM:pc1250/bas-1250.rom@412A] |
| 43E0 | 4414 | codes for shifted keys | |
| 4415 | 4468 | key row/column → code table | |
| 4469 | 44E5 | 5×7 character patterns of codes 11–1F and 30–39 (glyph of code c at 4414 + 5c for 11–1F, 43C4 + 5c from 30) | [ROM:pc1250/bas-1250.rom@4469] [S:GH-SC61BOX] (`doc/norom.md`, GLYPH 1FBC) |
| 44E6 | 4503 | `JP` table, 10 entries; 44E9 (`JP 45DE`) is the cold-start entry the CPU ROM jumps to; codes 3A–3F would fall here and have no glyphs | [ROM:pc1250/cpu-1250.rom@000F] [ROM:pc1250/bas-1250.rom@44E6] |
| 4504 | 45DA | 5×7 character patterns of codes 40–6A, 5 bytes per character (4504 = digit 0) | [ROM:pc1250/bas-1250.rom@4504] [ROM:pc1250/bas-1250.rom@45DB] |
| 45DB | 7FFE | code (a `JP` at 45DB) | |
| 7FFF | 7FFF | BASIC ROM version byte: F0 in the PC-1250/1251/1255 dump, 01 in the PC-1245 (and PC-1253) dump; 00 and 03 are other PC-1250/1251/1255 revisions. Some entries move with it (PRINTBUF 56C4 in F0, 567C in 00, 5673 in 03) | [ROM:pc1250/bas-1250.rom@7FFF] [ROM:pc1245/bas-1245.rom@7FFF] [S:GH-SC61BOX] (`sc61box/romsyms.py` 236-257) |

PCN's table put a `JP` table at 446C–4503 and the font at 4504–45DA; the dump has character patterns in 4469–44E5
and the `JP` table only at 44E6–4503 [ROM:pc1250/bas-1250.rom@4469].

Token list: [../Shared/data/tokens-pc125x.csv](../Shared/data/tokens-pc125x.csv) and
[../Shared/BASIC-Program-Format.md](../Shared/BASIC-Program-Format.md#old-tokens).

## RAM placement

At cold start (CPU ROM 0000 → 44E9 → 45DE) the BASIC ROM writes the pattern 50…57 to internal RAM 30–37, swaps four
bytes with B800 and back, and compares. If B800 is not RAM, the base is C000. Else it goes down to B000, A000 and 8000
(steps of 08, 10, 20 in the high byte): it writes 50…53 to the block found so far and 54…57 to the next lower one. When
the first is still intact, the lower block is taken for more RAM; when it has changed, the lower block is an image and the
search ends. That the lower block is RAM at all is never tested, so the scheme rests on the images: MAME has none and
shows MEM 5534 on the pc1251 instead of 3486
[ROM:pc1250/bas-1250.rom@4604] [ROM:pc1250/bas-1250.rom@462E] [ROM:pc1250/bas-1250.rom@46B7]
[ROM:pc1250/bas-1250.rom@471C]. The BASIC start pointer C6E1/C6E2 is then set to base + 30 (PC-1250 ROM) or
base + 00 (PC-1245 ROM, which has no reserve area); if the stored pointer already equals that value the program is
kept [ROM:pc1250/bas-1250.rom@46A8] [ROM:pc1250/bas-1250.rom@4664] [ROM:pc1250/bas-1250.rom@4671]
[ROM:pc1245/bas-1245.rom@46A8]. C6C4/C6C5 receives base − 1, the byte before the reserve area [ROM:pc1250/bas-1250.rom@46AE]; on the PC-1245 it is 49CA, before the fixed reserve keys in ROM [ROM:pc1245/bas-1245.rom@49CB].

| Region | PC-1245 | PC-1250, PC-3 | PC-1251, PC-1250A | PC-1251H, PC-1255 | Source |
|---|---|---|---|---|---|
| RAM | C000–C7FF | C000–C7FF | B800–C7FF | A000–C7FF | [S:PCN-ISSUE-26 p.2] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.17] [ROM:pc1250/bas-1250.rom@4604] |
| reserve (RSV) area, 48 bytes | — | C000–C02F | B800–B82F | A000–A02F | [S:PCN-ISSUE-26 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.18] |
| start marker FF (= C6E1/C6E2) | C000 | C030 | B830 | A030 | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.21] [S:PCN-ISSUE-26 p.3] [S:POCKETTOOLS-EN p.38] |
| program + arrays | C001–C5CF (1486) | C031–C5CF (1438) | B831–C5CF (3486) | A031–C5CF (9630) | [S:PC-1245-OPERATION-MANUAL-EN p.159] [S:TRS-80-PC-3-OWNERS-MANUAL p.175] [S:PC-1251-OPERATION-MANUAL-EN p.175] [S:PC-1251H-PC-1252H-TECHNICAL-MANUAL-JP p.3] |
| fixed variables Z…A | C5D0–C69F | same | same | same | [S:PCN-ISSUE-26 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.18] |
| system RAM | C6A0–C7FF | same | same | same | [S:PCN-ISSUE-26 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.18] |

- Laue's PC-1245 pointer is C000 (00 C0) and his PC-1251 pointer B830 [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.21].
  PocketTools gives B830 as the default machine-code load address for "1245–1255" [S:POCKETTOOLS-EN p.38]; that is
  right only for the 4 KB models.
- The PC-1255's RAM range is inferred: 10 KB below C800 is A000, one of the bases the probe tests
  [ROM:pc1250/bas-1250.rom@462E] [S:SHARPPOCKETCOMPUTERS-PC-124X-126X-TABLE] (unverified on hardware).
- The program grows up from the marker; simple variables beyond Z (A(27) …) and DIM arrays grow down from C5CF, each
  array with a 6-byte header (name, type, length, dimensions, element size) [S:PCN-ISSUE-26 p.3].
- Program bytes (line number E0+hundreds, BCD, 00 line end, FF end): [../Shared/BASIC-Program-Format.md](../Shared/BASIC-Program-Format.md#old-series-pc-1245125012511255).

## Fixed variables (C5D0–C69F)

Eight bytes per letter, Z first: address = C5D0 + (90 − ASC letter) × 8, so Z = C5D0, Y = C5D8, A = C698
[S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.18] [S:PCN-ISSUE-26 p.3]. A first byte F5 marks a string
(up to 7 characters, 00-terminated) [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.24-25] [S:PCN-ISSUE-26 p.2].
Number format: [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.22-23].

## System RAM (C6A0–C7FF)

Pointers are stored low byte first [S:PCN-ISSUE-26 p.3].

| Address | Use | Source |
|---|---|---|
| C6A0–C70F | pointers and flags of the interpreter | [S:PCN-ISSUE-26 p.3] |
| C6C4–C6C5 | start of the reserve area − 1: set at cold start to (RAM base − 1), or from the module header at 200A | [ROM:pc1250/bas-1250.rom@4656] [ROM:pc1250/bas-1250.rom@46AE] |
| C6D9 | flags; bit 5 (20) = password set | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.26] |
| C6E1–C6E2 | start of BASIC (address of the FF marker) | [S:PCN-ISSUE-26 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.21] [ROM:pc1250/bas-1250.rom@4664] |
| C6E3–C6E4 | end of BASIC | [S:PCN-ISSUE-26 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.21] |
| C6E5–C6E6 | WAIT value | [S:PCN-ISSUE-26 p.3] |
| C6F8–C6FA | USING format | [S:PCN-ISSUE-26 p.3] |
| C6FC–C6FD | start of variables (lowest array) | [S:PCN-ISSUE-26 p.3] |
| C710–C75F | FOR/NEXT stack (80 bytes = 5 levels × 16, inference) | [S:PCN-ISSUE-26 p.3] |
| C760–C7AF | 80-byte string work buffer | [S:PCN-ISSUE-26 p.3] |
| C7B0–C7FF | 80-byte input buffer; cleared to 00 by the ROM | [S:PCN-ISSUE-26 p.3] [ROM:pc1250/bas-1250.rom@688E] [ROM:pc1250/cpu-1250.rom@11F9] |

There is no pointer to the start of a MERGEd program [S:PCN-ISSUE-26 p.3]. NEW resets only the end pointer; Laue
shows how to undo it with POKEs into C6E3/C6E4 [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.21].

## Display RAM and system RAM in the LCD driver (F800–F8BF)

The SC43536 holds 3 × 64 bytes (00–3F, 40–7F, 80–BF) and drives segments S1–S62; the CPU drives backplates H1–H7 for
digits 1–12 and H8–H14 for digits 13–24 [S:SM-1250 p.8].

| From | To | Use | Source |
|---|---|---|---|
| F800 | F83B | LCD columns 1–60 = characters 1–12, 5 bytes each, left to right | [S:PCN-ISSUE-42 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.28-29] |
| F83C | F83F | status symbols and mode bits (F83C b1 = auto print; DEG = F83C b2+b3, GRAD = F83C b2 + F83D b2, RAD = F83D b2; RUN/PRO/RSV = F83E b0–b2) | [S:PCN-ISSUE-26 p.3] |
| F840 | F87B | LCD columns 120 … 61 = characters 24 … 13, **reversed**: column 61 is F87B, column 120 is F840 | [S:PCN-ISSUE-42 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.29] |
| F87C | F87F | unknown | [S:PCN-ISSUE-26 p.3] |
| F880 | F8A7 | subroutine return-address stack (40 bytes = 10 GOSUB levels × 4, inference) | [S:PCN-ISSUE-26 p.3] |
| F8A8 | F8AF | password | [S:PCN-ISSUE-26 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.26] |
| F8B0 | F8B7 | current random number; seeded at cold start | [S:PCN-ISSUE-26 p.3] [ROM:pc1250/bas-1250.rom@469A] |
| F8B8 | F8BF | settings; F8BA–F8BB = auto-power-off count-down | [S:PCN-ISSUE-26 p.3] |

- Byte format: one byte per dot column, bit 0 = top row, bit 6 = bottom row, bit 7 unused; a set bit is a dark dot
  [S:PCN-ISSUE-42 p.3] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.28].
- Cold start writes F83C = 0C, F83D = 00, F83E = 02 [ROM:pc1250/bas-1250.rom@467B]; the CPU ROM's test path clears
  F800–F8BF [ROM:pc1250/cpu-1250.rom@004B].
- The interpreter uses the columns of the first character (PC-1251 also the last) as scratch during calculations;
  the display is normally switched off then [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.29]
  [S:YAGSHI-POCKETCOM-JP].
- Display on/off is bit 0 of the control port: `CALL &11E0` switches the display on, 11E5 off (both via 1FB1:
  `LIP 5F`, `EXAM`, `OUTC`) [ROM:pc1250/cpu-1250.rom@11E0] [ROM:pc1250/cpu-1250.rom@1FB1]
  [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.28]. Example: `WAIT 0:PRINT ""`, `CALL &11E0`, then POKE
  patterns into F800… [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.28].
- PC-1245 (16 characters): the ROM clears F800–F83B and F868–F87B, i.e. characters 1–12 and, reversed, 13–16
  [ROM:pc1245/bas-1245.rom@737A] (inference from the clear ranges). Laue's dot count for the PC-1245 is 560 = 16 × 35
  [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.28].
- LCD symbols on the glass: BUSY, P, DEF, DE, G, RAD, SHIFT, E [S:SM-1250 p.11]. Bit positions on the PC-1251, as
  an emulator that runs the real ROM maps them [S:GH-SC61BOX] (`sc61box/machine.py` 105-117); they agree with the
  cold-start values above and with PCN's angle and mode bits:

  | Byte | b0 | b1 | b2 | b3 |
  |---|---|---|---|---|
  | F83C | DEF | P | G | DE |
  | F83D | BUSY | SHIFT | RAD | E |
  | F83E | PRO | RUN | RSV | |

  The PC-1245 uses the F83C/F83D subset; it has no mode symbols (positions other than DEG estimated by the source).

## Keyboard matrix (PC-1251)

Keys are read on port IA; the strobe is either an IB bit or an IA bit (the IA-strobed keys pair two IA lines).
From an emulator whose keyboard the real ROM scans correctly [S:GH-SC61BOX] (`sc61box/machine.py` 48-101); not checked
against a schematic.

| Strobe | IA b0 | IA b1 | IA b2 | IA b3 | IA b4 | IA b5 | IA b6 | IA b7 |
|---|---|---|---|---|---|---|---|---|
| IB b0 | − | CL | * | / | ↓ | E | D | C |
| IB b1 | + | 9 | 3 | 6 | SHIFT | W | S | X |
| IB b2 | . | 8 | 2 | 5 | DEF | Q | A | Z |
| IA b0 | | 7 | 1 | 4 | ↑ | R | F | V |
| IA b1 | | | = | P | ← | T | G | B |
| IA b2 | | | | O | → | Y | H | N |
| IA b3 | | | | | | U | J | M |
| IA b4 | | | | | | I | K | SPC |
| IA b5 | | | | | | | L | ENTER |
| IA b6 | | | | | | | | 0 |

The key scan 1F44 returns the machine's own character code, not a key number; codes from the same source: ENTER 00,
CL 02, SHIFT 09, DEF 0A, ↑ 0C, ↓ 0D, → 0E, ← 0F, SPC 11.

## Power-off mark (PC-1251)

The ROM leaves a mark in internal RAM 30–37: 50 51 … 57 when the power switch turns it off
[ROM:pc1250/bas-1250.rom@4A54], A0 A1 … A7 at the auto power off [ROM:pc1250/cpu-1250.rom@1EA3]. At power-on it keeps
the program only if one of the two is there, otherwise it cold-starts and clears memory [ROM:pc1250/bas-1250.rom@45E9].

## CPU-ROM routines useful from machine code

| Address | Function | Source |
|---|---|---|
| 11E0 | display on (A = 01 → control port) | [ROM:pc1250/cpu-1250.rom@11E0] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.28] |
| 11E5 | display off (A = 00 → control port) | [ROM:pc1250/cpu-1250.rom@11E5] |
| 11E9 | X = BA | [ROM:pc1250/cpu-1250.rom@11E9] |
| 11F1 | X = BA − 1 | [ROM:pc1250/cpu-1250.rom@11F1] |
| 11F5 | Y = BA − 1 | [ROM:pc1250/cpu-1250.rom@11F5] |
| 1172 / 1177 | X = Y / Y = X | [ROM:pc1250/cpu-1250.rom@1172] [ROM:pc1250/cpu-1250.rom@1177] |
| 1F44 | key scan ("KSCAN"); starts by testing ON/BRK; returns the key code in the internal code | [S:PCN-ISSUE-42 p.3] [ROM:pc1250/cpu-1250.rom@1F44] |
| 1FB1 | write A to the control port (5F) and `OUTC` | [ROM:pc1250/cpu-1250.rom@1FB1] |
| 1705 | raise error 1 | [ROM:pc1250/cpu-1250.rom@1705] |

More CPU-ROM entries, the same on the PC-1250/1251/1255 (every BASIC version) and the PC-1245, from an emulator that
called each in the real ROM [S:GH-SC61BOX] (`sc61box/romsyms.py` 1-140; contracts in `doc/norom.md`). On these models the
operation registers are **X = internal RAM 20–27, Y = 28–2F** (8-byte BASIC numbers). Arithmetic returns with carry = 1
and internal RAM 14 (error number) = 2 on an error. Routines marked J need J = 1 (true after a BASIC `CALL`).

| Group | Entries |
|---|---|
| Y op X → X | FADD 0B50, FSUB **0B67** (calling 0B69 gives wrong results for negative numbers), FMUL 0B76, FDIV 0B7F, FPOW 0B88 |
| X → X | FSQR 0B8F, FSIN 0B96, FCOS 0B9C, FTAN 0BA2, FASN 0BAF, FACS 0BB5, FATN 0BBB, FEXP 0BC1, FLN 0BC7, FLOG 0BCD, FABS 0B26, FSGN 0B2B, FINT 0CDE, FROUND 0D01, FDMS 0A3A; BASIC ROM: FDEG 44E6, FRND 4018 |
| compare Y with X → X = 1 or 0 | FEQ 0C9F, FNE 0CCC, FLT 0CAD, FGT 0CA9, FLE 0CB9, FGE 0CDA |
| strings (descriptor D0/address/length in 24–27 and 2C–2F) | SEQ 0BE0 (J), SNE 0BD7 (J), SLT 0C54, SGT 0C56, SLE 0C46, SGE 0C3D; ASC 0F6A, VAL 0F1C, CHR$ 0F8C (J), STR$ 0EBE |
| integers | signed 16-bit → X 0D42, unsigned 0D3B; 10E0 only range-checks X, then 1737 (J) puts X into 28/29 as 16 bits |
| keys, display, time | key scan 1F44 (J), key wait 1D17 / 1D23 / 1D0D (J), display on 11E0 (11ED does not switch it on), off 11E5, waits 2 / 4 / 6 ms 1113 / 110F / 110B, glyph of a character 1FBC (J) |

## Machine code: where it can live and how to CALL it

`CALL address` jumps to machine code; a final `RTN` returns to BASIC. `POKE a,b,c,…` writes consecutive bytes; `PEEK`
reads; `CSAVE M` / `CLOAD M` save and load memory ranges. None of these is in the PC-1250/1251 manuals
[S:PCN-ISSUE-26 p.2] [S:PCN-ISSUE-24 p.2]. Places used in the sources:

| Place | How | Source |
|---|---|---|
| top of the program area, below Z | Laue puts tone routines at C58F–C5CF; BASIC must then stay below C58E (MEM > 64). `POKE &C58F,n:CALL &C590` | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.32] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.37] |
| above a moved BASIC start | raise C6E1/C6E2, then NEW; the bytes below the new start are free | [S:POCKETTOOLS-EN p.38] |
| unused fixed variables | a PCN monitor uses C5D0–C67F (variables Z … E) as scratch and keeps code in C21D–C407 and C560–C5CF on a PC-1250 | [S:PCN-ISSUE-40 p.3] |
| inside a BASIC line | the `ROM` command example stores `10 CALL &B841` followed by the code bytes in one line on a PC-1251 | [S:POCKEMUL-PC-1251-ROM-INSTRUCTION-DETAIL-FR] |

- PCN's display test calls a routine placed at C320 on a PC-1250 [S:PCN-ISSUE-42 p.3].
- Keep away from F800–F8BF (display, stacks, password) and C6A0–C7FF (system RAM).
- CPU instruction set and internal RAM: [../CPU/SC61860-Programmers-Model.md](../CPU/SC61860-Programmers-Model.md),
  [../CPU/SC61860-Instruction-Set.md](../CPU/SC61860-Instruction-Set.md).

## Conflicts and unknowns

- RAM images: PCN-24 (RAM at 8000–87FF, 2 KB images up to C000) vs PCN-26 (C000–C7FF only) [S:PCN-ISSUE-24 p.2]
  [S:PCN-ISSUE-26 p.2].
- The module header at 2000–200B: no document names the device (unverified).
- F87C–F87F: meaning unknown.
- PC-1255 base A000: inferred from the probe and the RAM size.
