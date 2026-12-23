# PC-1250 / PC-1251 / PC-1255 ROM

Summary: What the ROM of the PC-1250/1251/1255 contains, its hidden commands for a serial device, the limits of its BASIC, and its bugs with triggers.
Scope: PC-1250, PC-1250A, PC-1251, PC-1251H, PC-1255, Tandy PC-3: byte-identical ROMs, only the RAM differs. Memory cells: [PC-1250-Memory-Map.md](PC-1250-Memory-Map.md). Not the [PC-1245](PC-1245-ROM.md) and [PC-1252/1253](PC-1253-ROM.md), which have ROMs of their own.
Sources: ROM:pc1250/cpu-1250.rom, ROM:pc1250/bas-1250.rom, EMU (as marked)
Status: ROM-verified; column *Seen* says what was also observed in MAME; nothing was tried on a real machine

`C:` = CPU ROM, `B:` = BASIC ROM. *Seen*: **MAME** = in MAME's `pc1250` (December 2026); **MAME*** = the same with memory poked or the byte routines of tape, printer or device
patched, as MAME has none of them; **code** = read only. In the examples `E` stands for the exponent sign (EXP key), which is not the letter E.

## Contents

| Address | Content | Source |
|---|---|---|
| C:070C | one pseudo-division engine for log, power of ten, arc tangent and tangent | [ROM:pc1250/cpu-1250.rom@070C] |
| C:1205–1545 | expression evaluator | [ROM:pc1250/cpu-1250.rom@1205] |
| B:4030, 4064, 412A | keyword index by letter, by token (7D–DF), table of 87 keywords; b5 and b6 of the flag byte of the *next* record: allowed in a program, as a direct command | [ROM:pc1250/bas-1250.rom@412A] [ROM:pc1250/bas-1250.rom@658B] |
| B:4464–45DA | character generator, 5 bytes per glyph | [ROM:pc1250/bas-1250.rom@4464] |
| B:6B75–6EEA, 7E5B | commands for a serial device on the 11-pin port | [ROM:pc1250/bas-1250.rom@6B75] |
| B:6EFD–7AFC | tape, see [../Shared/Tape-Format.md](../Shared/Tape-Format.md) | [ROM:pc1250/bas-1250.rom@6EFD] |

## Facts

- FOR: 5 levels, GOSUB: 10 [ROM:pc1250/bas-1250.rom@5291]. `WAIT` counts 1/64 s [ROM:pc1250/bas-1250.rom@5C7D].
- The printer is looked for only at power-on and at CL; without one LPRINT and LLIST do nothing [ROM:pc1250/bas-1250.rom@7E21]. `LLIST 10,10` is ERROR 1: a single line cannot be listed on the printer [ROM:pc1250/bas-1250.rom@7BD4].
- `NEW` in PRO mode also removes a password [ROM:pc1250/bas-1250.rom@560D]. The blanks after REM are lost [ROM:pc1250/bas-1250.rom@60B8].
- An implied `*` is accepted only before a variable and π after a number or variable; `(3)π` is ERROR 1 [ROM:pc1250/cpu-1250.rom@1546].
- A module at 2000–3FFF begins with 50 51 52 53; 2004 = 0 keywords only, 1 keywords and a program, 2 a program only; 2005 its start; 2007 ≠ 0 its lines cannot be listed; 200A its
  reserve area; 200C a routine called at the start [ROM:pc1250/bas-1250.rom@6AD3] [ROM:pc1250/bas-1250.rom@4651].

## The serial device

`SETCOM baud,parity,bits,stop,device…` (see [PC-125x-126x-Machine-Overview.md](PC-125x-126x-Machine-Overview.md)) sends the input and output of BASIC to an unknown serial interface on the 11-pin
port. The computer calls it with SEL1 and SEL2 high, then keeps both low and sends a command byte, LSB first, with BUSY, DOUT, ACK, DIN as to a printer [ROM:pc1250/bas-1250.rom@7E5B]:

| Command | From | Command | From |
|---|---|---|---|
| 2B | COM$ | 77 | INSTAT |
| 2E | KEY ON, KEY OFF | 78, 79 | a key while INPUT waits, INKEY$ (device KI) |
| 70 | SETCOM: settings, devices, 0D | 7A, 7B | CLOAD, INPUT# (CI) |
| 71 | OUTSTAT | 7C | ROM |
| 72 | PRINT (DO) | 7E, 7F | a key, INKEY$ after KEY ON |
| 73, 74 | LPRINT, LLIST (PO) | 75, 76 | CSAVE, PRINT# (CO) |

No answer is ERROR 8. The CE-125 cannot be meant: it holds ACK low while SEL2 is low [S:CE-125-SERVICE-MANUAL p.9].

## Defects

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `9.999999999E99+9E89` | 1. instead of ERROR 2 | C:127A [ROM:pc1250/cpu-1250.rom@127A] | MAME |
| `PRINT 14^6`; `INT (14^6)`; `INT (1/3*3)`; `1/3*3=1` | 7529535.999; 7529535; 0; 0: comparisons and INT see the guard digits | C:0982, C:0C39 [ROM:pc1250/cpu-1250.rom@0982] [ROM:pc1250/cpu-1250.rom@0C39] | MAME |
| `DMS 0+2/3`; after `DMS 1+1/0` the next `2/3` | the last digit is cut, not rounded | C:0A3A [ROM:pc1250/cpu-1250.rom@0A3A] | MAME |
| `"A"+STR$ ("B"="C")`, `"B"+STR$ (LEN "AB")` | `AB`, `2A` instead of `A0`, `B2` | C:0C59, C:0EA0 [ROM:pc1250/cpu-1250.rom@0C59] [ROM:pc1250/cpu-1250.rom@0EA0] | MAME |
| `A(30)=7`, `0+A(0,0)` | 7 instead of ERROR 3 | C:14B6 [ROM:pc1250/cpu-1250.rom@14B6] | MAME |
| 15 pairs of brackets around `1+2*3` | ERROR 1 instead of ERROR 5 | C:1B53 [ROM:pc1250/cpu-1250.rom@1B53] | MAME |
| `"ABCDEFGP"` ENTER, `-5` ENTER | 5: after a string whose 8th character has b5 set and b0 clear in the machine's code (P, R, T, V, X, Z …) an operator key is lost | B:479B [ROM:pc1250/bas-1250.rom@479B] | MAME |
| PRO mode, a program line shown, SHIFT and a reserve key with `12+3` | shown as `12 +3` | B:49AA [ROM:pc1250/bas-1250.rom@49AA] | MAME |
| `10:PRINT 1` | the colon stays: ERROR 9 IN 10 | B:4F0B [ROM:pc1250/bas-1250.rom@4F0B] | MAME |
| `DIM C$(3)*B(1)` | wrong size: ERROR 3 on valid elements | B:51F0 [ROM:pc1250/bas-1250.rom@51F0] | MAME |
| `FOR I=1 TO 4 STEP 2` | the body runs with 1, 3 and 5: NEXT tests the limit before it adds the step | B:5559 [ROM:pc1250/bas-1250.rom@5559] | MAME |
| `PASS "AB"` set, then `PASS "ABX"` | unlocked: any text that begins with the password | B:5788 [ROM:pc1250/bas-1250.rom@5788] | MAME |
| `10 RESTORE:PRINT 1` | ERROR 1 | B:583B [ROM:pc1250/bas-1250.rom@583B] | MAME |
| `10 PRINT "ABC";USING LEFT$ ("###"+STR$ 5,3);1` | `  1`, the ABC is lost | B:5B17 [ROM:pc1250/bas-1250.rom@5B17] | MAME |
| `10 USING "##.##"`, `20 PRINT .001` | 0.0 instead of 0.00 | B:5F89 [ROM:pc1250/bas-1250.rom@5F89] | MAME |
| `CHAIN "X",2000` | the number of the last error instead of ERROR 4 | B:5CC1 [ROM:pc1250/bas-1250.rom@5CC1] | MAME* |
| `CHAIN "AB",10+10`; `CLOAD M "AB";49248+0*SIN 1`; `INPUT #"AB";A(2^1)` | the file is never found: the calculation destroys the name | B:7489, B:70D8, B:7855 [ROM:pc1250/bas-1250.rom@7489] [ROM:pc1250/bas-1250.rom@70D8] [ROM:pc1250/bas-1250.rom@7855] | MAME* |
| `PRINT #"AB";A(2^1)` | a broken name block: the file cannot be read back | B:7544 [ROM:pc1250/bas-1250.rom@7544] | MAME* |
| `CSAVE M 1000,1001+SIN 0` | ERROR 9 | B:6E63 [ROM:pc1250/bas-1250.rom@6E63] | MAME |
| `PRINT #B(*)` without DIM | ERROR 0 | B:76FB [ROM:pc1250/bas-1250.rom@76FB] | MAME |
| `PRINT #A(1+SIN 0)`, `INPUT #A(1+SIN 0)`; `PRINT #A(30)` beyond the extension; `INPUT #A(30)` with a wrong checksum | all arrays are lost, in the last two cases also A(27) up | B:7544, B:76AD [ROM:pc1250/bas-1250.rom@7544] [ROM:pc1250/bas-1250.rom@76AD] | MAME* |
| `INPUT #` into fewer than 6 free bytes | the end mark of the program is overwritten, no error; LIST then shows lines that do not exist | B:78FA [ROM:pc1250/bas-1250.rom@78FA] | MAME* |
| CLOAD into nearly full memory while variables exist | the first variable may begin with FF; A(27) up are looked for in an extension that is gone | B:72EF [ROM:pc1250/bas-1250.rom@72EF] | code |
| MERGE of a file with a password into a protected program | nothing is loaded, no message | B:71D7 [ROM:pc1250/bas-1250.rom@71D7] | MAME* |
| LLIST while the printer fails | hangs until BRK, no ERROR 8 | B:7B5A [ROM:pc1250/bas-1250.rom@7B5A] | MAME* |
| direct calculation with the print mark on, printer fails, result a string | no error | B:608A [ROM:pc1250/bas-1250.rom@608A] | MAME* |
| `10 LPRINT "X",USING "&&&&&&&&&&&&&&";"ABCDEFGHIJKLMNO"` | 79 characters are sent instead of 26 | B:6946 [ROM:pc1250/bas-1250.rom@6946] | MAME* |
| SETCOM …,PO without a device, `LPRINT 1` | no ERROR 8; with DO: ERROR 1 | B:7C34, B:56C2 [ROM:pc1250/bas-1250.rom@7C34] [ROM:pc1250/bas-1250.rom@56C2] | MAME* |
| `10 LPRINT INKEY$+"AB"`, device KI, which does not answer | AB appears on the display instead of the printer | B:7EF1 [ROM:pc1250/bas-1250.rom@7EF1] | MAME* |
| device DO, `10 USING "###"`, `20 PRINT 1/0` | after ERROR 2 the format is lost, the output stays switched to the device until CL | B:7C57 [ROM:pc1250/bas-1250.rom@7C57] | MAME* |
| `SETCOM 300*1^.5,,,,KI` | wrong settings: `^` uses the same cell | B:6B75 [ROM:pc1250/bas-1250.rom@6B75] | MAME |
