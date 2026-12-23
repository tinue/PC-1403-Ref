# PC-1450 (EL-5520) ROM

Summary: What the PC-1450's ROM contains, which finished ROMs it shares code with, its start-up, its bugs, and tests for a real machine.
Scope: PC-1450 (= EL-5520) only. Shared behaviour is in [../PC-140x/](../PC-140x/); the memory map is in [PC-1475-Memory-Map.md](PC-1475-Memory-Map.md#pc-1450-el-5520).
Sources: ROM:pc1450/*, ROM:pc1401/*, ROM:pc1403/*, ROM:pc1350/*, EMU (as marked)
Status: ROM-verified; bugs run with this ROM in MAME, nothing on a real PC-1450. *Seen* says where

The ROM is a PC-1401 (CAL mode, statistics, 16 characters) with the PC-1403's additions (several programs, serial port, katakana, SML; no matrices) on the PC-1350's hardware.

## Statements the PC-1401 does not have

`BASIC`, `TEXT`, `CHAIN`, `MERGE`, `OPEN`, `CLOSE`, `CONSOLE`, `LOAD`, `SAVE`, `OPEN$`, `INPUT #1`, `PRINT #1` (#1 = serial port). There is no code for a disk drive or a plotter.
[ROM:pc1450/bas-1450.rom@8658]

## RAM card and RESET

| Case | What the ROM does | Source |
|---|---|---|
| RAM base | the first signature 10 11 12 13 14 15 at 5800, 5000, 4000 or 2000; base+06–2F is a copy of 5F00–5F29, the program starts at base+30 | [ROM:pc1450/bas-1450.rom@991D] |
| RESET alone | ALL RESET; a program locked with `PASS "w";` stays | [ROM:pc1450/bas-1450.rom@98E0] |
| RESET with a key held | nothing is checked or cleared; BRK counts as a key | [ROM:pc1450/bas-1450.rom@9913] |
| card last used in a PC-1350 | the program stays, the variables go: the PC-1350 writes 42H to the cell (5F1E here) where the PC-1450 writes 43H | [ROM:pc1450/bas-1450.rom@9A05] [ROM:pc1350/bas-1350.rom@86AD] |

## Status cells

| Cell | Bits | Source |
|---|---|---|
| 703C | b0 kana, b1 small kana, b2 SML, b3 STAT | [ROM:pc1450/bas-1450.rom@981E] |
| 703D | b0 BUSY, b1 DEF, b2 SHIFT, b3 HYP, b4 PRO, b5 RUN, b6 CAL | [ROM:pc1450/cpu-1450.rom@0ADB] |
| 707C | b0 E, b1 M, b2 ( ), b3 RAD, b4 G, b5 DE, b6 PRINT | [ROM:pc1450/bas-1450.rom@BD2B] |
| 5F16 | b6 TEXT mode, b7 Japanese mode (no link FO1–IA8) | [ROM:pc1450/bas-1450.rom@CAD8] |

## Defects

*Seen*: MAME = this ROM in MAME's pc1450 (keys and serial bytes handed over by the test tool); a machine = the same code on it in Calc-U.

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `HSN 0.0009` | off by x³/42: the series divides by 7 instead of 6 | A7FC [ROM:pc1450/bas-1450.rom@A7FC] | MAME, PC-1403H |
| `DMS 0+2/3` | 6.666666666E-01 instead of ...667E-01: the end result is cut, not rounded; after `DMS 1+1/0` (ERROR 2) the next `2/3` is cut, too | A8B0 [ROM:pc1450/bas-1450.rom@A8B0] | MAME, PC-1403H |
| `HCS -229` | ERROR 2 instead of 1.420385925E 99 | A82D [ROM:pc1450/bas-1450.rom@A82D] | MAME, PC-1403H |
| `POL (1,1E-6)` | angle 0 | A6A8 [ROM:pc1450/bas-1450.rom@A6A8] | MAME, PC-1401 |
| `B(HEX 10)` | the array letter is lost: ERROR 3 | 9062 [ROM:pc1450/bas-1450.rom@9062] | MAME, PC-1403H |
| `"A"+STR$ ("B"="C")` | a string comparison leaves its operands in the string buffer | 91FC [ROM:pc1450/bas-1450.rom@91FC] | MAME, PC-1401, PC-1403H |
| `PRINT USING "&&&&&&&&&&";AB$,"X"` with 13 characters | the X is missing: the padding is counted from the uncut length | DF7D [ROM:pc1450/bas-1450.rom@DF7D] | MAME, PC-1403H, cut to 12 |
| serial `LPRINT USING "&&&&&&&&&&&&";AB$,"X"` (12 times `&`, 13 characters) | blanks run into 5F00–5F0F, the program is lost | DF8A [ROM:pc1450/bas-1450.rom@DF8A] | MAME |
| `PRINT USING B$(0);A$(0)` with 30 katakana, 60 times `&` | blanks over 5F00–5F09, the program is lost | DF91 [ROM:pc1450/bas-1450.rom@DF91] | MAME, PC-1403H |
| `INPUT #1 A,B,C`, the sender goes on without handshake after the line ends (`1` CR `3` CR `5` CR) | the last character before a line end that was held is read again: 1, 3, 3 | FC8C [ROM:pc1450/bas-1450.rom@FC8C] | MAME, PC-1460 |
| `A$="X"`, `C=D`, `INPUT #1 A` | ERROR 9: a flag of the last variable read is not cleared (`ANID` where the PC-1403 has `ANIM`) | F9CD [ROM:pc1450/bas-1450.rom@F9CD] | MAME |
| SAVE in code A of a line whose text is longer than 256 characters (26 times RESTORE) | the number of the last error instead of ERROR 6; the end code is not sent | EE1B [ROM:pc1450/bas-1450.rom@EE1B] | MAME |
| serial LOAD in code B with a length above 10000H − program start | no ERROR 6, the data go over the system RAM; SAVE never sends such a length | EADC [ROM:pc1450/bas-1450.rom@EADC] | MAME |
| `1234+` SIN `5+` SIN typed in RUN mode | the line scrolls two columns too early: `34+SIN 5+SIN _` | E46A [ROM:pc1450/bas-1450.rom@E46A] | MAME |

Not here: the PC-1401's LEN, CHR$ kana, CUR, READ label and LLIST BRK bugs (from the code).

## Tests for a real machine

| Test | Expected from the ROM |
|---|---|
| `10 AB$="ABCDEFGHIJKLM"`, `20 PRINT USING "&&&&&&&&&&";AB$,"X"`, RUN | `ABCDEFGH` without the X |
| `HSN 0.0009` | 9.000001041E-04 (correct 9.000001215E-04) |
| without a card: `PEEK &5800` … `PEEK &5805` | 16, 17, 18, 19, 20, 21 |
| `1234+`, SIN key, `5+`, SIN key | `34+SIN 5+SIN _` (correct `1234+SIN 5+SIN _`) |
