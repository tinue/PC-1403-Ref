# PC-1350 / PC-2500 memory map

Summary: Memory map of the PC-1350 and PC-2500: LCD 7000, system RAM, ML system subroutines.
Scope: PC-1350 (both ROM versions); PC-2500 differences at the end. Not the PC-1360: see [PC-1360-Memory-Map.md](PC-1360-Memory-Map.md). Hardware overview: [PC-1350-1360-Machine-Overview.md](PC-1350-1360-Machine-Overview.md).
Sources: SHARP-1350-MLRM (memory-map appendix p.139–150, system subroutines p.151–169), SM-1350, SM-2500, SARETZ-1350-SPB-B, GYMFAN-SHARP-PC1350-PC1360-E, ROM:pc1350/cpu-1350.rom, ROM:pc1350/bas-1350.rom, ROM:pc2500/cpu-2500.bin, GH-SC61BOX
Status: cited from Sharp's machine-language manual and service manual; decoder, key port, pointer use and subroutine entry points spot-checked in the ROM; PC-2500 part partly from Saretz only.

## 64 KB map

The SC60220 gate array decodes A9–A15 (A8 is "don't care"), so every chip select covers at least 512 bytes
[S:SHARP-1350-MLRM p.188] [S:SM-1350 p.11].

| From | To | Use | Notes | Source |
|---|---|---|---|---|
| 0000 | 1FFF | CPU mask ROM (SC61860A13) | Gymfan: not readable through the X/Y pointer loads | [S:SM-1350 p.3] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 2000 | 5FFF | RAM card (gate-array "RAM card CE", A15..A13 = 001 or 010) | 16 KB card: 2000–5FFF; 8 KB card: 4000–5FFF with an image at 2000–3FFF | [S:SHARP-1350-MLRM p.188] [S:SM-1350 p.3] |
| 6000 | 67FF | internal RAM 1 (HM6116) | | [S:SHARP-1350-MLRM p.188] [S:SM-1350 p.3] |
| 6800 | 6FFF | internal RAM 2 (HM6116) | | [S:SHARP-1350-MLRM p.188] [S:SM-1350 p.3] |
| 7000 | 71FF | DISP1 (SC43537): 7000–70BF, image 7100–71BF | display columns 1–30 + system bytes | [S:SHARP-1350-MLRM p.141] [S:SM-1350 p.3] |
| 7200 | 73FF | DISP2: 7200–72BF, image 7300 | columns 31–60 | [S:SHARP-1350-MLRM p.141] [S:SM-1350 p.3] |
| 7400 | 75FF | DISP3: 7400–74BF, image 7500 | columns 61–90 | [S:SHARP-1350-MLRM p.142] [S:SM-1350 p.3] |
| 7600 | 77FF | DISP4: 7600–76BF, image 7700 | columns 91–120 | [S:SHARP-1350-MLRM p.142] [S:SM-1350 p.3] |
| 7800 | 79FF | DISP5: 7800–78BF, image 7900 | columns 121–150, status bytes | [S:SHARP-1350-MLRM p.143] [S:SM-1350 p.3] |
| 7A00 | 7DFF | not used | | [S:SM-1350 p.3] |
| 7E00 | 7FFF | key-strobe port (write) | any address in the block | [S:SHARP-1350-MLRM p.64] [S:SHARP-1350-MLRM p.188] |
| 8000 | FFFF | BASIC ROM, 32 KB | entry vectors from 8000 | [S:SM-1350 p.3] [ROM:pc1350/bas-1350.rom@802A] |

- The MLRM's decoder table prints RAM 2 CE with A11 = 0, the same as RAM 1; its address column (6800–6FFF) and the
  service-manual map show A11 = 1 [S:SHARP-1350-MLRM p.188] [S:SM-1350 p.3] (typo in the table).
- Images: the second 256 bytes of every display block mirror the first [S:GYMFAN-SHARP-PC1350-PC1360-E]; the service
  manual draws "DISP n image" at 7100, 7300, … [S:SM-1350 p.3]. Only xx00–xxBF exist in the driver (192 bytes,
  5 × 192 = 960 bytes; unverified for xxC0–xxFF).
- Code cannot run from 7000–7FFF [S:GYMFAN-SHARP-PC1350-PC1360-E].

## Internal RAM 6000–6FFF (no card, `MEM "C"`)

| From | To | Use | Source |
|---|---|---|---|
| 6000 | 602F | header and system pointers of the RAM block | [S:SHARP-1350-MLRM p.38] |
| 6030 | — | start of the BASIC program (byte FF before the first line) | [S:SHARP-1350-MLRM p.38] |
| … | 6C2F | program grows up; arrays and named variables grow down from 6C2F; free space between them | [S:SHARP-1350-MLRM p.38-39] |
| 6900 | — | Sharp's suggested start for machine code (must stay above the program end and below the variables) | [S:SHARP-1350-MLRM p.38] |
| 6C30 | 6CFF | fixed variables, 8 bytes each: Z 6C30, Y 6C38, X 6C40 … A 6CF8 (address = 6C30 + 8·(90 − ASC)); A–Z share the space with A$–Z$ | [S:SHARP-1350-MLRM p.139] [S:SHARP-1350-MLRM p.143] |
| 6D00 | 6DFF | SIO buffer; its first 96 bytes 6D00–6D5F are the display text buffer (line 1 6D00, line 2 6D18, line 3 6D30, line 4 6D48) | [S:SHARP-1350-MLRM p.139] [S:SHARP-1350-MLRM p.160] [S:SHARP-1350-MLRM p.166] |
| 6E06 | 6E5F | FOR-NEXT stack (5 entries of 18 bytes) | [S:SHARP-1350-MLRM p.40] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 6E60 | 6EAF | string buffer | [S:SHARP-1350-MLRM p.140] [S:SHARP-1350-MLRM p.154] |
| 6EB0 | 6EFF | input buffer | [S:SHARP-1350-MLRM p.140] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 6F00 | 6F6E | system memory (table below) | [S:SHARP-1350-MLRM p.140] |
| 6F6F | 6FFE | reserve (RESERVE-key) area, 144 bytes | [S:SHARP-1350-MLRM p.27] [S:SHARP-1350-MLRM p.140] |

- With a card and `MEM "B"`, card and internal RAM form one area: the BASIC program starts on the card and the fixed
  variables and system area stay at 6C30–6FFF [S:SM-1350 p.3] [S:GYMFAN-SHARP-PC1350-PC1360-E]. With `MEM "C"` and a
  card, program and variables both live on the card [S:SM-1350 p.4].
- Memory blocks are recognised by a header at 2000, 4000 and 6000: the BASIC ROM checks each block start and records
  the result in flag bits 02/04/08 [ROM:pc1350/bas-1350.rom@861E] [ROM:pc1350/bas-1350.rom@8789]. Gymfan names the
  flag byte 6F00 (bit 0 memory protect, bits 1–3 "RAM start 2000/4000/6000", bit 4 `MEM$="C"`)
  [S:GYMFAN-SHARP-PC1350-PC1360-E].

## System memory 6F00–6F6E

Names are Sharp's [S:SHARP-1350-MLRM p.145] [S:SHARP-1350-MLRM p.149-150]; all 16-bit values are low byte first.

| Address | Name | Meaning | Source |
|---|---|---|---|
| 6F01/6F02 | TEXT TOP | start of the BASIC program | [S:SHARP-1350-MLRM p.40] [S:SHARP-1350-MLRM p.149] [ROM:pc1350/cpu-1350.rom@1471] |
| 6F03/6F04 | TEXT END | end of the BASIC program | [S:SHARP-1350-MLRM p.149] |
| 6F05/6F06 | MERGE TEXT TOP | start of the last merged block | [S:SHARP-1350-MLRM p.149] |
| 6F07/6F08 | VARIABLE POINTER | start of the array/named-variable area | [S:SHARP-1350-MLRM p.40] [S:SHARP-1350-MLRM p.150] |
| 6F1C/6F1D | EXECUTIVE TEXT TOP | start of the program now running | [S:SHARP-1350-MLRM p.40] [S:SHARP-1350-MLRM p.149] |
| 6F22/6F23 | DATA POINTER | READ/DATA pointer | [S:SHARP-1350-MLRM p.150] |
| 6F2A | INPUT BUFFER POINTER | | [S:SHARP-1350-MLRM p.149] |
| 6F2B | FOR POINTER | top of the FOR-NEXT stack | [S:SHARP-1350-MLRM p.150] |
| 6F2C | GOSUB POINTER | top of the GOSUB stack | [S:SHARP-1350-MLRM p.150] |
| 6F2D | DATA STACK POINTER | | [S:SHARP-1350-MLRM p.149] |
| 6F2E | FUNCTION STACK POINTER | | [S:SHARP-1350-MLRM p.149] |
| 6F2F | STRING BUFFER POINTER | set to 60 before calling string routines | [S:SHARP-1350-MLRM p.150] [S:SHARP-1350-MLRM p.154] |
| 6F16 | — | b0 locked module at 8000, b1 writable module, b4 extension ROM found, b5 extension ROM active, b7 Japanese model (0: export model) | [ROM:pc1350/bas-1350.rom@8884] [ROM:pc1350/cpu-1350.rom@04F2] |
| 6F18–6F1B | — | start and end of the program in the module at 8000 | [ROM:pc1350/bas-1350.rom@8884] |
| 6F35 | — | pointer of the evaluator's byte stack 74B0–74BF | [ROM:pc1350/cpu-1350.rom@0C4E] |
| 6F36 | BLINK CHARACTER | code of the character under the blinking cursor | [S:SHARP-1350-MLRM p.149] [ROM:pc1350/bas-1350.rom@D57C] |
| 6F38 | INPUT BUFFER CURSOR POINTER | | [S:SHARP-1350-MLRM p.149] |
| 6F39 | USING F/F | decimal point or comma | [S:SHARP-1350-MLRM p.150] |
| 6F3A | USING M | integer digits | [S:SHARP-1350-MLRM p.150] |
| 6F3B | USING m | decimal digits | [S:SHARP-1350-MLRM p.150] |
| 6F3C | USING & | string width | [S:SHARP-1350-MLRM p.150] |
| 6F3F | — | saved stack pointer while a BASIC statement runs (Gymfan) | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 6F40–6F43 | GRAPHIC CURSOR POINTER X, Y | −32768…32767 each | [S:SHARP-1350-MLRM p.149] |
| 6F5C–6F5F | PREVIOUS ORIGIN POINTER X, Y | end point of the last LINE | [S:SHARP-1350-MLRM p.149] |

Gymfan adds 6F09–6F10 (password, first byte F5), 6F12–6F17 (mode flags), 6F18–6F1D (a second program block: the module's, see above),
6F59–6F5B (a `JP nm` built in RAM: constant 79 then a target address), 6F62 (LINE/PSET mode) and 6F63–6F6A (LINE
coordinates) [S:GYMFAN-SHARP-PC1350-PC1360-E]; these are not in the MLRM.

## Display RAM 7000–78BF

### Layout

Each of the five driver blocks holds 30 display columns of each of the 4 text lines (8 dots high). One byte is one
column of 8 dots, bit 0 at the top, bit 7 at the bottom [S:SHARP-1350-MLRM p.61] [S:SHARP-1350-MLRM p.144].

Block base `B = 7000 + 200·k` for columns `X = 30·k + 1 … 30·k + 30` (k = 0…4). Inside the block, column offset
`c = (X − 1) mod 30`:

| Line (y) | Bytes | Offset |
|---|---|---|
| 1 (top) | B+00 … B+1D | c |
| 3 | B+1E … B+3B | 1E + c |
| 2 | B+40 … B+5D | 40 + c |
| 4 (bottom) | B+5E … B+7B | 5E + c |

Source: [S:SHARP-1350-MLRM p.61] [S:SHARP-1350-MLRM p.141-143]. Example from the manual: dot column 2 of line 1 is
7001 [S:SHARP-1350-MLRM p.144]. Lines 1 and 3 share the first half of a block and lines 2 and 4 the second half,
so a straight 60-byte run walks line 1 then line 3.

### Status bytes and system use of the spare driver RAM

| Address | Use | Source |
|---|---|---|
| 783C | SYM1, status symbols on the left of the screen: b0 SHIFT, b1 DEF, b2 results to the printer, b3 RESERVE, b4 RUN, b5 PRO, b7 SML (b6 kana/"JAPAN" per Gymfan) | [S:SHARP-1350-MLRM p.144] [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1350/cpu-1350.rom@153B] |
| 787C | SYM2, not displayed: angle mode, b0 DEGREE, b1 RADIAN, b2 GRAD, b5 an ERROR message is shown | [S:SHARP-1350-MLRM p.144] |
| 7080–7087 | answer buffer (computation scratch) | [S:SHARP-1350-MLRM p.141] [S:SHARP-1350-MLRM p.143] |
| 7090–70A3 | GOSUB stack (10 return addresses) | [S:SHARP-1350-MLRM p.40] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 70A8–70AF | answer memory (last result) | [S:SHARP-1350-MLRM p.141] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 70B0–70B1 | AUTO POWER OFF COUNTER, FB00 up to 0000 in ticks of 512 ms (the MLRM gives three bytes, 70B0–70B2) | [S:SHARP-1350-MLRM p.146] [S:SHARP-1350-MLRM p.150] [ROM:pc1350/cpu-1350.rom@13B6] |
| 70B3/70B4 | WAIT COUNTER L/H | [S:SHARP-1350-MLRM p.146] [S:SHARP-1350-MLRM p.149] |
| 7280–72BF | manual display buffer (from 7280), random-number buffer (7298–729F; RND seed per Gymfan), USING display buffer (from 72A0) | [S:SHARP-1350-MLRM p.141] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 7480–7497 | print buffer (CE-126P) | [S:SHARP-1350-MLRM p.142] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 7498/7499 | PREVIOUS OLD ADDRESS (address of the previous line) | [S:SHARP-1350-MLRM p.146] [S:SHARP-1350-MLRM p.150] |
| 749A/749B | BREAK ADDRESS | [S:SHARP-1350-MLRM p.146] [S:SHARP-1350-MLRM p.150] |
| 749C/749D | ERROR ADDRESS | [S:SHARP-1350-MLRM p.146] [S:SHARP-1350-MLRM p.150] |
| 74A0–74BF | function stack | [S:SHARP-1350-MLRM p.142] |
| 7680–76BF | data stack (operand stack) | [S:SHARP-1350-MLRM p.142] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 7880/7881 | DISPLAY POINTER Y / X (where the next character is drawn, X 0–23, Y 0–3) | [S:SHARP-1350-MLRM p.147] [S:SHARP-1350-MLRM p.149] |
| 788B/788C | CURSOR POINTER X / Y (PRINT and CURSOR position) | [S:SHARP-1350-MLRM p.147] [S:SHARP-1350-MLRM p.149] |
| 788D/788E | BLINK CURSOR L/H (address of the blinking cursor in display RAM) | [S:SHARP-1350-MLRM p.147] |
| 788F | display control flags (b0 set before single-character output, b2 before line output) | [S:SHARP-1350-MLRM p.160-161] |
| 78B0 | SIO flags (b7 SIO open) | [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| 78B1 | EOT CODE | [S:SHARP-1350-MLRM p.147] [S:SHARP-1350-MLRM p.149] |
| 78B2 | BAUD RATE | [S:SHARP-1350-MLRM p.147] [S:SHARP-1350-MLRM p.149] |
| 78B3 | SIO CONDITION F/F | [S:SHARP-1350-MLRM p.147] [S:SHARP-1350-MLRM p.149] |
| 78B4 | CONSOLE VALUE | [S:SHARP-1350-MLRM p.147] [S:SHARP-1350-MLRM p.149] |

The display is switched on and off by bit 0 of the control port (internal RAM 5F, `OUTC`)
[S:SHARP-1350-MLRM p.62]; system routines 04AD (off) and 04B1 (on) do this [S:SHARP-1350-MLRM p.162]
[ROM:pc1350/cpu-1350.rom@04AD].

## CPU internal RAM used by BASIC

| Address | Name | Source |
|---|---|---|
| 10–17 | XREG (operation register X) | [S:SHARP-1350-MLRM p.148-149] |
| 18–1F | YREG | [S:SHARP-1350-MLRM p.148-149] |
| 20–27 | ZREG | [S:SHARP-1350-MLRM p.148-149] |
| 28–2F | WREG | [S:SHARP-1350-MLRM p.148-149] |
| 34 | ERL (error number) | [S:SHARP-1350-MLRM p.148] [S:SHARP-1350-MLRM p.150] |
| 38/39 | CURRENT TOP (start of the program containing the current line) | [S:SHARP-1350-MLRM p.148] [S:SHARP-1350-MLRM p.150] |
| 3A/3B | SEARCH ADDRESS L/H | [S:SHARP-1350-MLRM p.148] [S:SHARP-1350-MLRM p.150] |
| 3C/3D | SEARCH LINE L/H | [S:SHARP-1350-MLRM p.148] [S:SHARP-1350-MLRM p.150] |
| 3E/3F | CURRENT LINE L/H | [S:SHARP-1350-MLRM p.148] [S:SHARP-1350-MLRM p.150] |

Number format in the operation registers: [S:SHARP-1350-MLRM p.151]. Generic CPU register map:
[../CPU/SC61860-Programmers-Model.md](../CPU/SC61860-Programmers-Model.md).

## I/O

| Item | Address / port | Function | Source |
|---|---|---|---|
| Key strobe | write 7E00–7FFF | data bits 0–6 → KO1–KO7 (P-channel open drain); keys read on IA1–IA8 with `INA` | [S:SHARP-1350-MLRM p.63-64] [S:SM-1350 p.11] [ROM:pc1350/cpu-1350.rom@044E] |
| Key strobe bit 6 | 7E00 b6 | KO7, no keys: the "export bridge" (Gymfan) joins it with IA8 in the export model. The ROM reads it once at each start: without it 6F16 b7 := 1, the Japanese mode (katakana, ¥) | [S:GYMFAN-SHARP-PC1350-PC1360-E] [ROM:pc1350/cpu-1350.rom@04F2] [ROM:pc1350/bas-1350.rom@874F] |
| Port A (5C) | IA1–IA8 | key matrix (a second key group strobed by IA itself) | [S:SHARP-1350-MLRM p.63] |
| Port B (5D), F (5E) | IB, FO | serial port and printer lines | [../Shared/15-Pin-Serial.md](../Shared/15-Pin-Serial.md), [../Shared/11-Pin-Port.md](../Shared/11-Pin-Port.md) |
| Control port (5F) | `OUTC` | b0 display on; cassette XOUT control | [S:SHARP-1350-MLRM p.62] [S:SHARP-1350-MLRM p.124] |

`OUTF` must always write bit 0 of port F as 0 [S:SHARP-1350-MLRM p.72]: with 1 the module at 8000 replaces the BASIC ROM
for data reads ([PC-1350-ROM.md](PC-1350-ROM.md#memory-at-8000-behind-the-basic-rom)). There are no other gate-array registers: the
SC60220 has only the address decoder, the key latch and SIO buffers [S:SM-1350 p.11].

### Key matrix

From an emulator whose keyboard the real ROM scans correctly [S:GH-SC61BOX] (`sc61box/machine.py` 1049-1113); not
checked against the schematic. KOn = bit n of the strobe written to 7E00–7FFF; the second group is a key between IA
bit n (driven as output) and another IA line. Rows: the strobe; columns: the IA bit read.

| Strobe | IA b0 | IA b1 | IA b2 | IA b3 | IA b4 | IA b5 | IA b6 |
|---|---|---|---|---|---|---|---|
| KO bit 0 | ) | : | ; | , | KANA | DEF | SHIFT |
| KO bit 1 | ( | / | * | − | Z | A | Q |
| KO bit 2 | 9 | 6 | 3 | + | X | S | W |
| KO bit 3 | 8 | 5 | 2 | . | C | D | E |
| KO bit 4 | 7 | 4 | 1 | 0 | V | F | R |
| KO bit 5 | ↑ | ↓ | ← | → | B | G | T |
| IA b0 | | | INS | DEL | N | H | Y |
| IA b1 | | | | MODE | M | J | U |
| IA b2 | | | | CLS | SPC | K | I |
| IA b3 | | | | | ENTER | L | O |
| IA b4 | | | | | | = | P |

Both SHIFT keys are taken to be on the same line. ENTER on IA b3/b4 agrees with the MLRM. The emulator reads the
export jumper with KO bit 6 → IA b7 (set = export model: lower case, `\`), and the ROM keeps the result in 6F16 b7
[S:GH-SC61BOX] (`sc61box/machine.py` 1150), which fits Gymfan's "export bridge" on 7E00 b6 above.

## Machine-code area

User machine code goes in RAM between the end of the BASIC program and the start of the variables, e.g. from 6900
[S:SHARP-1350-MLRM p.38-39]. `CALL` jumps to it as a subroutine (ends with `RTN`) [S:SHARP-1350-MLRM p.47].
`CSAVE M`/`CLOAD M` save and load memory blocks [S:SHARP-1350-MLRM p.48-49]. The reserve area cannot be moved to the
card [S:SM-1350 p.3].

## System subroutines (MLRM appendix)

Version-1 entry addresses; version 0 differs for the BASIC-ROM routines (8000–FFFF) and is given in the manual in
brackets [S:SHARP-1350-MLRM p.151]. "ROM" column: an instruction starts at that address in the dump (✓), or the
address lies in a region pass 1 of the disassembly left as data (–).

| Entry | Function | ROM | Source |
|---|---|---|---|
| 8AB8 / 8ACF / 8AD9 / 8AE3 / 8AEC | Y+X, Y−X, Y·X, Y/X, Y^X → X | ✓ [ROM:pc1350/bas-1350.rom@8AB8] | [S:SHARP-1350-MLRM p.152] |
| 8B09 / 8AF3 / 8AFB / 8B02 | SQR, LN, LOG, EXP X → X | ✓ [ROM:pc1350/bas-1350.rom@8AF3] | [S:SHARP-1350-MLRM p.152] |
| 8B10 / 8B17 / 8B1E | SIN, COS, TAN | ✓ [ROM:pc1350/bas-1350.rom@8B10] | [S:SHARP-1350-MLRM p.152] |
| 8B25 / 8B2C / 8B33 | ASN, ACS, ATN | ✓ [ROM:pc1350/bas-1350.rom@8B25] | [S:SHARP-1350-MLRM p.152] |
| 8B41 / 8B48 | DEG, DMS | ✓ [ROM:pc1350/bas-1350.rom@8B41] | [S:SHARP-1350-MLRM p.152] |
| 8FF4 / 8FD0 / 8B56 / 8B4F | ABS, INT, SGN, RND | ✓ [ROM:pc1350/bas-1350.rom@8FF4] | [S:SHARP-1350-MLRM p.152] |
| 8C65 / 8BDB / 8C0B / 8C51 / 8B75 / 8B82 | numeric compare Y<>X, Y<X, Y>X, Y=X, Y<=X, Y>=X (result 1/0 in X) | ✓ [ROM:pc1350/bas-1350.rom@8C65] | [S:SHARP-1350-MLRM p.153] |
| 8C60 / 8B8A / 8B8C / 8C13 / 8B6E / 8B70 | string compare (same order) | ✓ [ROM:pc1350/bas-1350.rom@8C60] | [S:SHARP-1350-MLRM p.154] |
| 8CFC / 8C94 / 8D58 / 8C74 | STR$, CHR$, VAL, ASC | ✓ [ROM:pc1350/bas-1350.rom@8CFC] | [S:SHARP-1350-MLRM p.155-156] |
| 0436 | key scan | ✓ [ROM:pc1350/cpu-1350.rom@0436] | [S:SHARP-1350-MLRM p.156] |
| 162F / 163A | X → 16-bit binary (signed / unsigned) | ✓ [ROM:pc1350/cpu-1350.rom@162F] | [S:SHARP-1350-MLRM p.157] |
| 11B0 / 11B7 | 16-bit binary → X (direct / signed) | ✓ [ROM:pc1350/cpu-1350.rom@11B7] | [S:SHARP-1350-MLRM p.157] [S:GYMFAN-SHARP-PC1350-PC1360-E] |
| B8F4 / B8EB | program line search | ✓ [ROM:pc1350/bas-1350.rom@B8F4] | [S:SHARP-1350-MLRM p.158] |
| 1AED / 17F5 | variable address search (simple / array) | ✓ [ROM:pc1350/cpu-1350.rom@1AED] | [S:SHARP-1350-MLRM p.159] |
| D534 | display buffer 6D00–6D5F → screen | ✓ [ROM:pc1350/bas-1350.rom@D534] | [S:SHARP-1350-MLRM p.160] |
| E23C | scroll up | ✓ [ROM:pc1350/bas-1350.rom@E23C] | [S:SHARP-1350-MLRM p.160] |
| E983 | display one character (A) at 7880/7881 | ✓ [ROM:pc1350/bas-1350.rom@E983] | [S:SHARP-1350-MLRM p.161] |
| 1CEF | LCD RAM address for the position in 7880/7881 | ✓ [ROM:pc1350/cpu-1350.rom@1CEF] | [S:SHARP-1350-MLRM p.161] |
| 04AD / 04B1 | display off / on | ✓ [ROM:pc1350/cpu-1350.rom@04B1] | [S:SHARP-1350-MLRM p.162] |
| FC7B / FC97 | SIO open / close | – / ✓ [ROM:pc1350/bas-1350.rom@FC97] | [S:SHARP-1350-MLRM p.163] |
| 1E4B / 1E60 / 1E43 | CS monitor, CD monitor, get SIO condition (78B1–78B3 → 0D–0F) | –, –, ✓ [ROM:pc1350/cpu-1350.rom@1E43] | [S:SHARP-1350-MLRM p.163-164] |
| F316 / F22A / F1FA | SIO output byte / input byte / output end code | –, ✓ [ROM:pc1350/bas-1350.rom@F22A], – | [S:SHARP-1350-MLRM p.165] |
| F1B8 / F217 | number → ASCII; output SIO buffer 6D00 | – | [S:SHARP-1350-MLRM p.166] |
| A467 / 8054 | printer: prepare, print (CE-126P) | ✓ [ROM:pc1350/bas-1350.rom@A467] [ROM:pc1350/bas-1350.rom@8054] | [S:SHARP-1350-MLRM p.167] |
| 8048 / 804B | cassette remote on / off | ✓ [ROM:pc1350/bas-1350.rom@8048] | [S:SHARP-1350-MLRM p.168] |
| 9CF5 / 9D1D / CFA5 | tape header out / header in / save one character | – | [S:SHARP-1350-MLRM p.168-169] |
| 802A / 802D | ROM checksum tests (BASIC ROM / CPU ROM) | ✓ [ROM:pc1350/bas-1350.rom@802D] | [S:SM-1350 p.4] |

8000–805x in the BASIC ROM is a table of `JP` vectors (e.g. 802A, 802D, 8048, 804B, 8054)
[ROM:pc1350/bas-1350.rom@8048]. Gymfan lists many more CPU-ROM routines (FAC moves, error entries 10E4–1108, pointer
helpers) with PC-1360 equivalents [S:GYMFAN-SHARP-PC1350-PC1360-E].

## PC-2500 differences

The PC-2500 is a PC-1350 core with a second 32 KB ROM and a plotter; its RAM layout is not the PC-1350's.

| Item | PC-2500 | Source |
|---|---|---|
| ROM at 8000–FFFF | ROM1 = BASIC, ROM2 = business software. The latch 7100 (write only, copy 6D8D) selects what runs: b1–b3 = 000 ROM1, b1 alone ROM2, all three an extension ROM (not fitted). For data reads only, port F b0 = 1 maps ROM2, or with latch b3 a second module, at 8000 | [S:SM-2500 p.2] [ROM:pc2500/cpu-2500.bin@14A1] [ROM:pc2500/cpu-2500.bin@0620] [ROM:pc2500/cpu-2500.bin@0657] |
| RAM card | 8 KB card at 4000–5FFF with image at 2000; 16 KB at 2000–5FFF (as PC-1350) | [S:SM-2500 p.2] |
| Internal RAM | 4 KB 6000–6FFF | [S:SM-2500 p.2] |
| Fixed variables | 6C50–6D1F (Saretz) | [S:SARETZ-1350-SPB-B p.170] |
| Reserve area | 6D20–6D6F, 80 bytes, the last one FF | [S:SARETZ-1350-SPB-B p.170] [ROM:pc2500/cpu-2500.bin@16F0] |
| System RAM | 6D6F–6FFF; BASIC start pointer 6D91/6D92, end 6D93, array pointer 6D97 | [S:SARETZ-1350-SPB-B p.154] [S:SARETZ-1350-SPB-B p.170] [ROM:pc2500/cpu-2500.bin@1555] |
| Display | DISP1–5 at 7000, 7200, 7400, 7600, 7800 (7C bytes each + system bytes), as PC-1350 | [S:SARETZ-1350-SPB-B p.170-171] |
| Key ports | 7A00 b0–b3 = KO1–KO4, 7B00 b0–b3 = KO5–KO8, keys read on IA1–IA8. IA8 with KO5: print mode switch, KO6: SHIFT, KO7: export link, KO8: power switch at OFF. 7C00 is no key strobe: 01 at the start, 00 before power off | [S:SM-2500 p.2] [ROM:pc2500/cpu-2500.bin@045C] |
| Output latches | 7700: LEDs, b0 CAPS, b1 kana; 7300: tape remote, 01 on, 02 off, then 00; 7500: 02 written at the start, meaning open | [ROM:pc2500/cpu-2500.bin@147F] [ROM:pc2500/r1-2500.bin@A98D] [ROM:pc2500/r1-2500.bin@880D] |

- The PC-2500 CPU ROM never uses 6F01; it uses 6D91 instead [ROM:pc2500/cpu-2500.bin@0A05].
- The service-manual RAM map labels the second half of each display block "ACK 1" … "ACK 6" [S:SM-2500 p.2]; the
  meaning is unknown.

## Conflicts and open points

- MLRM, internal: BLINK CHARACTER at 6F35 (system-memory grid) or 6F36 (address table); BLINK CURSOR H at 788E (grid) or 788C (table). The ROM settles both: 6F36 and
  788D–788E; 6F35 is a stack pointer. "EXCLUSIVE TEXT TOP" (grid) and "EXECUTIVE TEXT TOP" (table) are the same cell [S:SHARP-1350-MLRM p.145] [S:SHARP-1350-MLRM p.147-150].
- PC-2500 auto power off: 655 s in the ROM [ROM:pc2500/cpu-2500.bin@1279]; the service manual gives 14.5 minutes.
