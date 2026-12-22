# PC-1460 ROM

Summary: What the PC-1460's ROM contains, how it differs from the PC-1403's, its bugs, and tests for a real machine.
Scope: PC-1460 only. What it shares with the PC-1403 is in [../PC-140x/](../PC-140x/): memory map, system RAM, ROM routines, defects.
Sources: ROM:pc1460/*, ROM:pc1403/*, ROM:pc1360/*, PC-1460-OPERATION-MANUAL-EN, HW:2026-12-05 PC-1460, EMU (as marked)
Status: ROM-verified; column *Seen* says what was also observed in the emulator, nothing of it on a real PC-1460

The ROM is the PC-1403's with other bank numbers and a plotter part; only some 320 instructions are in neither the PC-1403 nor
the PC-1360. So the PC-1403 pages apply; every routine of the internal ROM has the same address. In bank 00 most code
lies higher than in bank 08 (DELETE: 78C6 against 77C6).

## Banks

| Bank | PC-1403 | Contents | Source |
|---|---|---|---|
| internal | same | arithmetic, display, far calls; 23 instructions differ (bank values and masks) | [ROM:pc1460/introm.bin@1D84] |
| 00 | 08 | expression evaluator, functions, line editor, tokenizer, statement loop; keyword tables at 44AE (101 names) and 48BF (30 names with prefix EF) | [ROM:pc1460/extrom00.bin@44AE] [ROM:pc1460/extrom00.bin@48BF] |
| 01 | 09 | PRINT, LPRINT, LIST, printer output; from 5E00 the plotter statements, taken over from the PC-1360 (its bank 3). The PC-1403 has nothing there | [ROM:pc1460/extrom01.bin@68C1] |
| 02 | 0A | cold start, tape, serial port, CE-140F, variables | [ROM:pc1460/extrom02.bin@4CD4] |
| 03 | 0B | CAL mode, matrix, DIM; same code | [ROM:pc1460/extrom03.bin@7987] |

ACK of the 11-pin port is 3C00 b7 as on the PC-1403 [ROM:pc1460/introm.bin@0A68]. The plotter part uses FD00–FDB5 as work area
and keeps the last figure for PAINT in FBF0–FBFF, behind the variable A [ROM:pc1460/extrom01.bin@7C7B].

## Statements the PC-1403 does not have

| Keywords | Token | Note | Source |
|---|---|---|---|
| `BASIC`, `TEXT` | EC, ED | program to text and back | [ROM:pc1460/extrom00.bin@6A53] [ROM:pc1460/extrom00.bin@6AD8] |
| `OPEN$`, `CONSOLE` | EE, BF | serial port; `CONSOLE 161` becomes 160 | [ROM:pc1460/extrom02.bin@4F31] [ROM:pc1460/extrom02.bin@50FB] |
| `OPEN`, `CLOSE`, `LOAD`, `SAVE`, `INPUT #1`, `PRINT #1` | as PC-1403 | without a file name or with #1 the serial port, else the CE-140F | [ROM:pc1460/extrom02.bin@6DE0] [ROM:pc1460/extrom02.bin@7222] [ROM:pc1460/extrom02.bin@5E82] [ROM:pc1460/extrom02.bin@6174] |
| `CONVERT` | EF B7 | rewrites the RAM card so that a PC-1350, 1450, 2500 or 1100 can run its programs, then switches off; ERROR 6 with 32 KB | [S:PC-1460-OPERATION-MANUAL-EN p.128] [ROM:pc1460/extrom02.bin@45DF] |
| `LLINE RLINE GLCURSOR LTEXT GRAPH LF CSIZE COLOR SORGN CROTATE CIRCLE PAINT` | EF C2–CD | go to a printer on the serial port; without one the statement is skipped, no error. `CSIZE` has no second argument | [ROM:pc1460/extrom01.bin@68C1] [ROM:pc1460/extrom01.bin@6EC8] |

`PRINT #1A` has no comma after the 1; `PRINT #1,A` is ERROR 1 [ROM:pc1460/extrom02.bin@513D].

## Defects

Bugs the PC-1403 (first table) or the PC-1360 version 5 (second) does not have. *Seen*: **EMU** = in Calc-U's PC-1403H model with this ROM,
its bank values changed to 08–0B and, for the plotter and LLIST, the serial output caught in RAM; **code** = read only.

| Trigger | Effect | Right | Address | Seen |
|---|---|---|---|---|
| `5 XOR 3 OR 3`; `7 XOR 1 AND 3`; `(5 XOR 3) OR 6` | 5; 5; 0. After XOR, OR and AND work as XOR until the end of the expression | 7; 2; 6 | 00:4DB0 [ROM:pc1460/extrom00.bin@4DB0] | EMU |
| `FACT (1/3*9)`, `FACT (2/3*3)` | ERROR 2: the argument is not rounded to 10 digits first. A result that is exact (`SQR 9`, `.7/.1`) is right | 6; 2 | 00:540D [ROM:pc1460/extrom00.bin@540D] | EMU |
| `HEX 10`, then `2/3` | 6.666666666E-01, only the first time | …667 | 00:5CCE [ROM:pc1460/extrom00.bin@5CCE] | EMU |
| `IF A=1 LF 2` (or another EF statement without THEN) | ERROR 1; with THEN right | runs | 00:5D2F [ROM:pc1460/extrom00.bin@5D2F] | EMU |
| `LLIST` to the serial port, a keyword with prefix EF at the line end | another keyword is printed: `LFILES` as `NEW` | right | 01:56A2 [ROM:pc1460/extrom01.bin@56A2] | EMU |
| port open, `CONSOLE 10`, `LFILES "X:"` | the width is not checked | ERROR 3 | 02:78BB [ROM:pc1460/extrom02.bin@78BB] | EMU |
| `PRINT #1A*` in code A | the first value is sent, then ERROR 1 | – (not reachable on the PC-1403) | 02:51DC [ROM:pc1460/extrom02.bin@51DC] | EMU |
| `INPUT #1 A,B,C`, the sender goes on without handshake after the line ends (`1` CR `3` CR `5` CR) | the last character before a line end that was held is read again: 1, 3, 3 (seen so on the PC-1450 in MAME). The byte taken from the 4-byte receive buffer is marked one place too low | – (not reachable on the PC-1403) | 02:5556 [ROM:pc1460/extrom02.bin@5556] | EMU (the buffer poked) |
| `PASS "A"`, then LOAD of a binary disk file, or serial LOAD in code B | the new program is protected by the old password | cleared | 02:6E22, 02:4CD4 [ROM:pc1460/extrom02.bin@6E22] [ROM:pc1460/extrom02.bin@4CD4] | code |
| `INPUT #2,B(1/0)` | no ERROR 2; the item goes into some element | ERROR 2 | 02:6CB5 [ROM:pc1460/extrom02.bin@6CB5] | code |

| Trigger (plotter) | Effect | PC-1360 | Address | Seen |
|---|---|---|---|---|
| an error in the last argument: `GLCURSOR (10,1/0)`, `(10,SQR -1)` | no error, goes to (10,0), (10,1) | ERROR 2 | 01:6FF0 [ROM:pc1460/extrom01.bin@6FF0] | EMU |
| `GLCURSOR (-65535.5,0)` | goes to (0,0) | ERROR 1 | 01:7E65 [ROM:pc1460/extrom01.bin@7E65] | EMU |
| `LLINE (0,0)-(100,10),,,B`, then `PAINT 3`; upright with `PAINT 4` | one line outside the rectangle: (100,-26)-(126,0) | not drawn | 01:7C37, 01:7CD1 [ROM:pc1460/extrom01.bin@7C37] | EMU |
| the printer reports a fault when it is looked for | ERROR 3 | ERROR 8 | 01:7097 [ROM:pc1460/extrom01.bin@7097] | code |

Of the PC-1403's own defects ([../PC-140x/PC-140x-ROM-Defects.md](../PC-140x/PC-140x-ROM-Defects.md)) these were repeated with the PC-1460's ROM,
with the same result: `HSN 0.0009`, `"A"+STR$ ("B"="C")`, `1.2.3`, `1E-100`, `B(HEX 10)`, `A(1,2)=5`, `DIM A$(3)*B(1)`, `DIM B(A(1))` after
`CLEAR`, `A(40)=1` after `AB=1`, `GOTO 0+20`, RENUM with `THEN LOAD` [EMU:c1460-patched].

## Tests for a real PC-1460

| Input | Expected |
|---|---|
| `5 XOR 3 OR 3` | 5 |
| `FACT (1/3*9)` | ERROR 2 |
| `HEX 10`, ENTER, `2/3`, ENTER, `2/3`, ENTER | 6.666666666E-01, then 6.666666667E-01 |
| `10 A=1` `20 IF A=1 LF 2` `30 PRINT "OK"`, RUN | ERROR 1 IN 20 |
| `OPEN`, `CONSOLE 10`, `LFILES "X:"`, no drive | ERROR 8 |
| With a CE-140F: a program saved with `SAVE "X:B"`; another in memory, `PASS "A"`, `LOAD "X:B"`, `LIST` in PRO mode | LIST refused until `PASS "A"` |
