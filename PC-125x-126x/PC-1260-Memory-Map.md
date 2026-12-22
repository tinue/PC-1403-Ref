# PC-1260 / PC-1261 / PC-1262 memory map

Summary: Memory map of the PC-1260/1261/1262: display 2000/2800, system RAM, ML area.
Scope: PC-1260, PC-1261, PC-1262 (not the old series PC-1245/1250/1251/1255: see [PC-1250-Memory-Map.md](PC-1250-Memory-Map.md)). Model differences and chips: [PC-125x-126x-Machine-Overview.md](PC-125x-126x-Machine-Overview.md). ROM addresses are for the "new" BASIC ROM, the one in `roms/pc1260`.
Sources: SM-1260, SM-1262, STANGE-1260-MLH, PCN-ISSUE-39, ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I, PC-1260-MANUAL-EN, POCKETTOOLS-EN, ROM:pc1260/cpu-1260.rom, ROM:pc1260/bas-1260.rom
Status: cited; RAM probe and clear, BASIC start, display layout, status-bit initialisation and the listed CPU-ROM routines ROM-verified; images outside RAM and most system-RAM cells rest on PCN/Stange only.

## 64 KB map

The CPU decodes its chip enables with a PLA: FO5 = ROM (A15 = 1), FO4 = RAM (A15–A14 = 01), FO3 = DISPLAY1
(A15–A13 = 001, A11 = 0), BO8 = DISPLAY2 (A15–A13 = 001, A11 = 1); A12 is ignored [S:SM-1260 p.5] [S:SM-1262 p.5].

| From | To | Use | Notes | Source |
|---|---|---|---|---|
| 0000 | 1FFF | CPU mask ROM (SC61860A11) | not readable with PEEK; same in old and new version | [S:SM-1260 p.5] [S:STANGE-1260-MLH p.12] [S:STANGE-1260-MLH p.86] |
| 2000 | 20BF | DISPLAY1 RAM (SC43536, 3 × 64 bytes) | layout below | [S:SM-1260 p.5] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.38] |
| 20C0 | 27FF | DISPLAY1 decode range, no RAM ("No memory" in PCN) | | [S:SM-1260 p.5] [S:PCN-ISSUE-39 p.4] |
| 2800 | 28BF | DISPLAY2 RAM | layout below | [S:SM-1260 p.5] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.38] |
| 28C0 | 2FFF | DISPLAY2 decode range, no RAM | | [S:SM-1260 p.5] [S:PCN-ISSUE-39 p.4] |
| 3000 | 30BF | image of DISPLAY1 ("DISP1 image") | PCN: "No memory" 28C0–3FFF | [S:SM-1260 p.5] [S:PCN-ISSUE-39 p.4] |
| 3800 | 38BF | image of DISPLAY2 ("DISP2 image") | | [S:SM-1260 p.5] |
| 4000 | 67FF | RAM (FO4) | per model below | [S:SM-1260 p.5] [S:SM-1262 p.5] |
| 6800 | 7FFF | "Unused" in both maps | images on 1260/1262, see below | [S:SM-1260 p.5] [S:SM-1262 p.5] |
| 8000 | FFFF | BASIC ROM, 32 KB (FO5) | readable with PEEK | [S:SM-1260 p.5] [S:STANGE-1260-MLH p.12] |

### RAM chips per model

| Model | Chip(s) | Selected by | Occupies | Images (from the decoder logic) | Source |
|---|---|---|---|---|---|
| PC-1260 | RAM1, RAM2 = HM6116 (2 KB each) | TC40H000: FO4 with A13 = 0 → RAM1, A13 = 1 → RAM2 | RAM1 5800–5FFF, RAM2 6000–67FF | RAM1 also at 4000, 4800, 5000; RAM2 at 6800, 7000, 7800 (inference) | [S:SM-1260 p.2] [S:SM-1260 p.5-6] |
| PC-1261 (P-COS board) | five 2 KB chips | TC40H138: FO4 enables, A11–A13 select Y0–Y4 | 4000, 4800, 5000, 5800, 6000 (2 KB each) | Y5–Y7 (6800–7FFF) unconnected | [S:SM-1260 p.2] [S:SM-1260 p.5-6] |
| PC-1261 (flat board) | µPD4364 (8 KB) + HM6116/TC5517 (2 KB) | TC40H000 on A13 | 4000–5FFF, 6000–67FF | 2 KB chip at 6800, 7000, 7800 (inference) | [S:SM-1260 p.7] |
| PC-1262 | HM6264LF15 (8 KB) + LH5116Z5 (2 KB) | TC40H000 on A13 | RAM1 4000–5FFF, RAM2 6000–67FF | 2 KB chip at 6800, 7000, 7800 (inference) | [S:SM-1262 p.2] [S:SM-1262 p.5] |

### RAM placement

At cold start (CPU ROM 0000 → 8003 → 8D2F) the BASIC ROM stores two marker bytes each at 4000, 4800, 5000, 5800 and
6000, reads all five back and takes the lowest block whose bytes survived; images of a smaller chip overwrite each
other's markers, so the probe finds 5800 on a PC-1260 and 4000 on a PC-1261 [ROM:pc1260/cpu-1260.rom@000F]
[ROM:pc1260/bas-1260.rom@8E20] [ROM:pc1260/bas-1260.rom@8E54]. It then clears from that base to 67FF
[ROM:pc1260/bas-1260.rom@8D5F] [ROM:pc1260/bas-1260.rom@8D8D], stores the base at 6621/6622 and base + 80 at
66E1/66E2 [ROM:pc1260/bas-1260.rom@8D9C].

| Region | PC-1260 | PC-1261, PC-1262 | Source |
|---|---|---|---|
| Easy Simulation (ESP) area, 128 bytes; `EQU# n` adds n × 80 | 5800–587F | 4000–407F | [S:STANGE-1260-MLH p.80] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.39] |
| BASIC start marker FF (= 66E1/66E2, with EQU# 0) | 5880 | 4080 | [S:STANGE-1260-MLH p.56] [S:PCN-ISSUE-39 p.4] [ROM:pc1260/bas-1260.rom@8DA4] |
| program and arrays (arrays grow down from 64FF) | 5881–64FF (3198 bytes) | 4081–64FF (9342 bytes) | [S:STANGE-1260-MLH p.56] [S:STANGE-1260-MLH p.80] [S:PC-1260-MANUAL-EN p.204] |
| fixed variables Z…A | 6500–65CF | same | [S:STANGE-1260-MLH p.80] |
| reserve (RSV) area, 48 bytes | 65D0–65FF | same | [S:STANGE-1260-MLH p.80] [S:PCN-ISSUE-39 p.4] |
| system RAM | 6600–67FF | same | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.39] [S:PCN-ISSUE-39 p.4-5] |

- Fixed variables: eight bytes each, Z = 6500 … A = 65C8, address = 6500 + (90 − ASC letter) × 8; first byte F5 =
  string of up to 7 characters [S:STANGE-1260-MLH p.80] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.39].
- The PC-1261 user area is 9342 bytes in the manuals and 9842 in the PC-1260/61 service manual
  [S:PC-1260-MANUAL-EN p.204] [S:SM-1260 p.1]; 64FF − 4081 = 9342.
- Program bytes (binary line number, length byte, 0D, FF end): [../Shared/BASIC-Program-Format.md](../Shared/BASIC-Program-Format.md#new-series-pc-1260--pc-1460).

## Display RAM (2000–20BF, 2800–28BF)

Each SC43536 holds 3 × 64 bytes; 00–3B and 40–7B are dot columns, the rest is status bits and system RAM
[S:SM-1260 p.5] [S:PCN-ISSUE-39 p.4]. The BASIC display routine (`CALL &800F` → D1D4) copies the 48-character
display buffer 6650–667F to the LCD in four blocks of 12 characters, 5 bytes per character in ascending address
order [ROM:pc1260/bas-1260.rom@D1D4] [ROM:pc1260/bas-1260.rom@D205] [S:STANGE-1260-MLH p.77]:

| LCD RAM | Screen position | Buffer | Source |
|---|---|---|---|
| 2000–203B | line 1, characters 1–12 | 6650–665B | [ROM:pc1260/bas-1260.rom@D1D6] [S:PCN-ISSUE-39 p.4] |
| 2800–283B | line 1, characters 13–24 | 665C–6667 | [ROM:pc1260/bas-1260.rom@D1DD] [S:PCN-ISSUE-39 p.4] |
| 2040–207B | line 2, characters 1–12 | 6668–6673 | [ROM:pc1260/bas-1260.rom@D1E4] [S:PCN-ISSUE-39 p.4] |
| 2840–287B | line 2, characters 13–24 | 6674–667F | [ROM:pc1260/bas-1260.rom@D1EB] [S:PCN-ISSUE-39 p.4] |

- Byte format as on the PC-1251 (one byte per column, bit 0 top, bit 6 bottom): Laue's PC-1251 pattern POKEs work
  unchanged at 2000 [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.47]. Unlike the old series, the right half
  is not reversed (the routine increments Y for both chips) [ROM:pc1260/bas-1260.rom@D20B].
- Stange numbers the blocks in address order ("1.–12." at 2000, "13.–24." at 2040, "25.–36." at 2800, "37.–48." at
  2840) [S:STANGE-1260-MLH p.80]; that is display-RAM order, not screen order.
- The interpreter does not use the visible LCD columns for calculation [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.47].
- Cold start clears 2000–20BF and 2800–28BF and sets 207C bit 0 (DEG) [ROM:pc1260/bas-1260.rom@8DAF]
  [ROM:pc1260/bas-1260.rom@8DBB].

| Address | Use | Source |
|---|---|---|
| 203C | mode: 01 RESERVE, 02 PRO, 08 RUN; 80 = machine with katakana | [S:PCN-ISSUE-39 p.4] [ROM:pc1260/cpu-1260.rom@191A] |
| 203D | 01 BUSY, 02 PRINT, 08 katakana, 10 SML, 20 SHIFT, 40 DEF | [S:PCN-ISSUE-39 p.4] [S:STANGE-1260-MLH p.80] |
| 203E–203F | low bytes of the starts − 1 of the last two rows of the text shown; while an INPUT waits 203E = greatest cursor position so far. PCN: not used | [ROM:pc1260/bas-1260.rom@D349] [ROM:pc1260/bas-1260.rom@D4AA] [S:PCN-ISSUE-39 p.4] |
| 207C | 01 DEG, 02 RAD, 04 GRAD, 20 ERROR, 40 bar mark between ERROR and MEMORY SAFE GUARD | [S:PCN-ISSUE-39 p.4] [S:STANGE-1260-MLH p.80] |
| 207E–207F | state of the easy simulation programs (207E: 20 heading list, 40 results shown, 80 values being entered) | [ROM:pc1260/cpu-1260.rom@19C2] |
| 2080–20BF | pending-operand stack, 8 floating-point registers; CPU ROM 0238 points X at 207F | [S:PCN-ISSUE-39 p.4] [ROM:pc1260/cpu-1260.rom@0238] |
| 283C–283D | not used | [S:PCN-ISSUE-39 p.4] |
| 283E–283F | pointer to the reserve area; cold start writes 65CF (low byte first) | [S:PCN-ISSUE-39 p.4] [ROM:pc1260/bas-1260.rom@8DC0] |
| 2880–288F | pending-operation stack, 16 codes | [S:PCN-ISSUE-39 p.4] |
| 2890–28B7 | arithmetic workspace | [S:PCN-ISSUE-39 p.4] |
| 28B8–28BF | current random number (the CPU ROM addresses 28B8 at 058E) | [S:PCN-ISSUE-39 p.4] [ROM:pc1260/cpu-1260.rom@058E] |

## System RAM (6600–67FF)

Pointers are low byte first; Stange writes them high/low (e.g. "&66E2/1") [S:PCN-ISSUE-39 p.4] [S:STANGE-1260-MLH p.81].
From PCN's PC-1261 map unless marked:

| Address | Use | Source |
|---|---|---|
| 660D–660F | width in bytes of PRINT columns 1–3 | [ROM:pc1260/bas-1260.rom@8CB3] |
| 6611–6617 | HELP: flags (6611, 6612), texts of the two display lines | [ROM:pc1260/cpu-1260.rom@1BEB] [ROM:pc1260/cpu-1260.rom@1BF6] |
| 6618 | horizontal cursor position | [S:PCN-ISSUE-39 p.4] |
| 6619–661A | start of the MERGEd (editable) program | [S:PCN-ISSUE-39 p.4] |
| 661B–661C | start of the program being executed | [S:PCN-ISSUE-39 p.4] |
| 6621–6622 | start of the ESP area (= RAM base, set at cold start) | [S:PCN-ISSUE-39 p.4] [ROM:pc1260/bas-1260.rom@8D9C] |
| 6623–6624 | end of the ESP area | [S:PCN-ISSUE-39 p.4] |
| 6625–6626 | last entry into the ESP program | [S:PCN-ISSUE-39 p.4] |
| 6627–6628 | BCD idle-time counter | [S:PCN-ISSUE-39 p.4] |
| 662B | bit 4 = display flash flag | [S:PCN-ISSUE-39 p.4] |
| 662C | code of the last key | [S:PCN-ISSUE-39 p.4] |
| 662D | user-defined-key label sought | [S:PCN-ISSUE-39 p.4] |
| 6635–6636 | pointer to INPUT or assignment statement; loaded into X on return from `CALL` | [S:PCN-ISSUE-39 p.4] [S:STANGE-1260-MLH p.67] |
| 6639–663A | pointer into BASIC | [S:PCN-ISSUE-39 p.4] |
| 6640–6647 | stored password | [S:PCN-ISSUE-39 p.4] |
| 6648–664F | floating-point accumulator / string pointer | [S:PCN-ISSUE-39 p.4] |
| 6650–667F | display buffer: 6650–6667 line 1, 6668–667F line 2 | [S:STANGE-1260-MLH p.77] [S:STANGE-1260-MLH p.81] [ROM:pc1260/cpu-1260.rom@1BCD] [ROM:pc1260/cpu-1260.rom@1BD6] |
| 6680–6681 | auto-power-off count-down | [S:PCN-ISSUE-39 p.4] |
| 6683–6696 | GOSUB stack (10 return addresses); the heading list of the simulation programs uses 6685–6686 and 668E too | [S:PCN-ISSUE-39 p.4] [ROM:pc1260/bas-1260.rom@DFD5] |
| 6697–66AF | number formatted for display or print | [S:PCN-ISSUE-39 p.4] |
| 66B8–66CF | print buffer (24 characters) | [S:STANGE-1260-MLH p.81] [S:PCN-ISSUE-39 p.4] |
| 66D7 | flags: 08 = PRINT=LPRINT | [S:PCN-ISSUE-39 p.4] |
| 66D8 | flags: 04 = WAIT | [S:PCN-ISSUE-39 p.4] |
| 66D9 | flags: 20 = password protected | [S:PCN-ISSUE-39 p.4] |
| 66E1–66E2 | start of BASIC (FF marker) | [S:STANGE-1260-MLH p.56] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.43] [ROM:pc1260/bas-1260.rom@8DA4] |
| 66E3–66E4 | end of BASIC | [S:STANGE-1260-MLH p.56] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.43] |
| 66E5–66E6 | WAIT time | [S:PCN-ISSUE-39 p.4] |
| 66DA | flags of the input line: 01 result shown, 02 error shown, 04 program line, 08 text of a reserve key, 20 typed line, 40 line of a simulation program | [ROM:pc1260/bas-1260.rom@B550] [ROM:pc1260/bas-1260.rom@D2AC] |
| 66E8 | code of the flashing character | [S:PCN-ISSUE-39 p.4] |
| 66E9 | cursor location; bit 7 selects DISPLAY2 (2800) | [S:PCN-ISSUE-39 p.4] [ROM:pc1260/cpu-1260.rom@108D] |
| 66EA | input-buffer pointer, low byte | [S:PCN-ISSUE-39 p.4] |
| 66EB–66ED | variable used in an assignment | [S:PCN-ISSUE-39 p.4] |
| 66EE–66EF | variable used in INPUT | [S:PCN-ISSUE-39 p.5] |
| 66F3 / 66F4 / 66F5 / 66F6 / 66F7 | low bytes of the FOR/NEXT, GOSUB, operand-stack, operation-stack and string-buffer pointers | [S:PCN-ISSUE-39 p.5] |
| 66F8–66FB | USING settings | [S:PCN-ISSUE-39 p.5] |
| 66FC–66FD | start of variables/arrays | [S:STANGE-1260-MLH p.56] [S:PCN-ISSUE-39 p.5] |
| 66FE–66FF | DATA pointer | [S:PCN-ISSUE-39 p.5] |
| 6700–6701 | end of the statement just executed | [S:PCN-ISSUE-39 p.5] |
| 6702–6703 | BASIC position at a halt | [S:PCN-ISSUE-39 p.5] |
| 6706–675F | FOR/NEXT stack, 5 × 18 bytes | [S:PCN-ISSUE-39 p.5] |
| 6706–67AF | while a simulation program runs: widths (6706) and up to ten records of name, flags and value (6710) | [ROM:pc1260/bas-1260.rom@DDD7] |
| 6760–67AF | string buffer, 80 bytes | [S:PCN-ISSUE-39 p.5] |
| 67B0–67FF | input buffer, 80 bytes; CPU ROM 022A points X at 67AF | [S:STANGE-1260-MLH p.81] [S:PCN-ISSUE-39 p.5] [ROM:pc1260/cpu-1260.rom@022A] |

Several cells sit at the same low 12 bits as on the PC-1250 (C6E1 ↔ 66E1, C6E3 ↔ 66E3, C6E5 ↔ 66E5, C6FC ↔ 66FC,
C6D9 ↔ 66D9, C7B0 ↔ 67B0) [S:PCN-ISSUE-26 p.3] [S:PCN-ISSUE-39 p.4-5]; the FOR/NEXT stack does not (C710, 5 × 16 vs
6706, 5 × 18).

## BASIC ROM (8000–FFFF), new version

From PCN's PC-1261 map [S:PCN-ISSUE-39 p.5]; PCN's machine had the old ROM (keyword table at A255), so only entries
re-checked against the dump carry a ROM citation.

| From | To | Content | Check |
|---|---|---|---|
| 8000 | 8044 | 23 `JP` vectors; positions fixed in both versions, targets differ | [S:STANGE-1260-MLH p.86] [ROM:pc1260/bas-1260.rom@8000] |
| 8045 | 820B | display character patterns | [S:PCN-ISSUE-39 p.5] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.49] |
| 820C | 84FD | katakana codes, BREAK IN / ERROR texts, key-code tables (normal, katakana, SHIFT, SML, DEF) | [S:PCN-ISSUE-39 p.5] |
| A43C | A6B4 | keyword table (name, token, address, type code) — new version; old version A254–A4CF | [S:STANGE-1260-MLH p.84-85] [ROM:pc1260/bas-1260.rom@A43C] |

Vectors used from machine code: 800F display (→ D1D4 new, CF0F old), 8021 print internal RAM 10–27 on the CE-126P
[S:STANGE-1260-MLH p.81-82] [S:STANGE-1260-MLH p.86]. Token codes: [../Shared/data/tokens-new.csv](../Shared/data/tokens-new.csv).

## CPU-ROM routines (identical in both versions)

From Stange's list [S:STANGE-1260-MLH p.81-82] [S:STANGE-1260-MLH p.77]; "verified" means the code at the address
does what the list says.

| Address | Function | Check |
|---|---|---|
| 0222 | Y = BA | [ROM:pc1260/cpu-1260.rom@0222] |
| 0225 | X = BA | [ROM:pc1260/cpu-1260.rom@0225] |
| 022E | X = BA − 1 (sets DP via `DX`) | [ROM:pc1260/cpu-1260.rom@022E] |
| 0242 | Y = BA − 1 | [ROM:pc1260/cpu-1260.rom@0242] |
| 0437 | display off (A = 00 → control port) | [ROM:pc1260/cpu-1260.rom@0437] |
| 043B | display on (A = 01 → control port) | [ROM:pc1260/cpu-1260.rom@043B] |
| 03C1 | is a key down now? no key: A = FF | [S:STANGE-1260-MLH p.70] [S:STANGE-1260-MLH p.81] |
| 1138 | wait for a key (incl. SHIFT/SML); switches the display on; powers off after about 11 minutes | [S:STANGE-1260-MLH p.71] [ROM:pc1260/cpu-1260.rom@1138] |
| 107D | display routine (calls 800F): 6650–667F → LCD | [ROM:pc1260/cpu-1260.rom@107D] |
| 106D | put the prompt on the display | [S:STANGE-1260-MLH p.82] |
| 0F65 | exchange X with internal RAM 38/39 | [S:STANGE-1260-MLH p.81] |
| 133B / 134E | X = (38,39) / (38,39) = X | [ROM:pc1260/cpu-1260.rom@134E] |
| 1344 / 1349 | Y = X / X = Y | [ROM:pc1260/cpu-1260.rom@1344] [ROM:pc1260/cpu-1260.rom@1349] |
| 1353 | DP = 203D | [ROM:pc1260/cpu-1260.rom@1353] |
| 1B2F | fill 6650–667F with 60 (Stange calls it "space"; see below) | [ROM:pc1260/cpu-1260.rom@1B2F] [S:STANGE-1260-MLH p.77] [S:STANGE-1260-MLH p.81] |
| 1BB0 | fill internal RAM 10–27 with 60 | [ROM:pc1260/cpu-1260.rom@1BB0] [S:STANGE-1260-MLH p.81] |
| 1BCD / 1BD6 | fill line 1 (6650–6667) / line 2 (6668–667F) with 20 | [ROM:pc1260/cpu-1260.rom@1BCD] [ROM:pc1260/cpu-1260.rom@1BD6] |
| 1B92 | print internal RAM 10–27 (via 8021) and clear the print buffer | [ROM:pc1260/cpu-1260.rom@1B92] [S:STANGE-1260-MLH p.82] |
| 1B90 | print 66B8–66CF and clear it | [ROM:pc1260/cpu-1260.rom@1B90] [S:STANGE-1260-MLH p.82] |

Stange also lists which registers and internal-RAM cells each routine changes [S:STANGE-1260-MLH p.81-82].

## Machine code: where it can live and how to CALL it

`CALL address` runs machine code until its final `RTN`; `POKE a,b,c,…`, `PEEK`, `CSAVE M "name";start,end` and
`CLOAD M "name";start` complete the set [S:STANGE-1260-MLH p.47-48]. None is in the PC-1261 manual
[S:PCN-ISSUE-39 p.4]. When a program started from the keyboard runs, R = 56 and the stack holds the return chain
C1A9, B3AE, AA1E (old ROM: BF53, B1A1, A82C) [S:STANGE-1260-MLH p.67]; in the dump a 3-byte `CALL` ends just
before C1A9 [ROM:pc1260/bas-1260.rom@C1A6].

| Place | How | Source |
|---|---|---|
| ESP area (5800–587F / 4000–407F, more with `EQU#`) | Laue's choice: BASIC cannot grow into it; e.g. `POKE &407F,n:CALL &4000` on a PC-1261; ESP programs are then lost | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.49-50] |
| between the program end (66E3/66E4) and the arrays (66FC/66FD, growing down from 64FF) | read the pointers with PEEK first | [S:STANGE-1260-MLH p.56] |
| reserve area 65D0–65FF | Laue loads a 6-byte display-on routine there and calls `CALL &65D0` | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.47] |
| above a moved BASIC start | raise 66E1/66E2, then NEW | [S:POCKETTOOLS-EN p.38] |

Stange's breakpoint monitor on a PC-1260 uses 5DF8–5E5F for the register display and 5E60–5ECC for its code,
leaving 5ED0–64FF for the program under test [S:STANGE-1260-MLH p.62].

## Conflicts and unknowns

- 3000–30BF and 3800–38BF: images in Sharp's map and PLA [S:SM-1260 p.5]; "No memory" in PCN [S:PCN-ISSUE-39 p.4].
- PC-1261 user area 9342 vs 9842 (see above).
- Images of the 2 KB chips at 6800–7FFF (PC-1260, PC-1262, PC-1261 flat board) are inferred from the decoder truth
  tables, not observed.
- Stange's 1B2F/1BB0 fill byte 60 vs 20 for 1BCD/1BD6: both show as a blank; the character generator has an empty glyph
  at 60 [ROM:pc1260/bas-1260.rom@8045].
