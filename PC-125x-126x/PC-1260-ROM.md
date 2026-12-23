# PC-1260 / PC-1261 / PC-1262 ROM

Summary: What the ROM of the PC-1260/1261/1262 contains, how it differs from the PC-1401's, its bugs, and tests for a real machine.
Scope: PC-1260, PC-1261, PC-1262 with the "new" BASIC ROM, in the version of a real PC-1261 (see *Two versions*). Memory cells: [PC-1260-Memory-Map.md](PC-1260-Memory-Map.md).
Sources: ROM:pc1260/cpu-1260.rom, ROM:pc1260/bas-1260.rom, ROM:pc1401/*, SM-1260, PC-1260-MANUAL-EN, EMU (as marked)
Status: ROM-verified; column *Seen* says what was also observed in MAME; the ROM itself is validated on a real PC-1261, the defects are not yet tried there

The firmware is a close relative of the PC-1401's, without CAL mode and with a two-line display, HELP, easy simulation programs, MERGE
and CHAIN. `B:` = BASIC ROM, `C:` = CPU ROM. *Seen*: **MAME** = in MAME's `pc1261` (December 2026), mostly with 6C7E017D, whose code there is the same, **poked** = the same after
setting memory by hand, **code** = read only. MAME has no printer and no tape here.

## Contents

| Address | Content | Source |
|---|---|---|
| C:09B8–0EFF | expression evaluator, an older copy: in part dead, the BASIC ROM has its own at B:854A | [ROM:pc1260/cpu-1260.rom@09B8] [ROM:pc1260/bas-1260.rom@854A] |
| C:18DA | reads the slide switch: 01 RESERVE, 02 PRO, 04 OFF, 08 RUN | [ROM:pc1260/cpu-1260.rom@18DA] |
| C:191A | tests a strap between IB3 and IB4; without it the machine has katakana (203C b7) | [ROM:pc1260/cpu-1260.rom@191A] |
| B:8045 | character generator, 5 bytes per glyph, right column first: 20–7A, A0–DF katakana, F0–FD symbols. Other codes and 60 are blank | [ROM:pc1260/bas-1260.rom@8045] |
| B:A35D, A391, A43B | keyword index by letter, by token (91–E5), table of 80 keywords | [ROM:pc1260/bas-1260.rom@A35D] [ROM:pc1260/bas-1260.rom@A43B] |
| B:D984–E5A8 | easy simulation programs, with an evaluator of their own (DF14) | [ROM:pc1260/bas-1260.rom@DF14] |
| B:E5A9–EB06 | HELP | [ROM:pc1260/bas-1260.rom@E5D7] |
| B:F7B0–F86C | ten patches: pieces of code reached by JP from the main code | [ROM:pc1260/bas-1260.rom@F7B0] |

## Facts

- `WAIT` counts 4373 cycles = 17.1 ms (1/58.5 s) at 768 kHz [ROM:pc1260/bas-1260.rom@D6A9]; the manual says 1/59 s.
- FOR: 5 levels, GOSUB: 10 [ROM:pc1260/bas-1260.rom@BE2D] [ROM:pc1260/bas-1260.rom@C008].
- PRINT takes up to four items split by `,` (columns 0, 12, 24, 36); a `,` at the end is ERROR 1 [ROM:pc1260/bas-1260.rom@C8F6].
- After MERGE several programs are in memory. Lines are entered and deleted in the last one; `RUN`, `GOTO n` and `LIST n` typed in use the
  last one, a label is searched in the program in use first, then in all [ROM:pc1260/bas-1260.rom@B94A] [ROM:pc1260/bas-1260.rom@D6C6].
- `MEM#` = free bytes of the area for simulation programs; `EQU# n` makes it (n + 1) × 128 bytes [ROM:pc1260/cpu-1260.rom@0ADA]
  [ROM:pc1260/bas-1260.rom@C624].
- In a simulation program a letter is its own variable, at most ten names of up to 7 characters. Strings, `&` hex, `<`, `>`, `=`,
  RND, AND, OR, NOT and MEM are ERROR 1. A result keeps its value for the next calculation: `#A=A+B` adds up
  [ROM:pc1260/bas-1260.rom@DF14] [ROM:pc1260/bas-1260.rom@DEF5].
- An old-series tape is converted line by line; lines in a wrong order stay so [ROM:pc1260/bas-1260.rom@D748].

## Two versions of the "new" BASIC ROM

| CRC-32 | Where | Difference |
|---|---|---|
| 709E4CE8 | a real PC-1261, serial 47049109: validated by `romsum`, the block that differs dumped [HW:2026-12-22 PC-1261] | **the ROM of the listing** |
| 6C7E017D | PockEmul and MAME; not validated on a real machine | only the routine at B:D4AA–D5A0, which chooses the part of the text shown while an INPUT waits |

Both have the same internal ROM. `romsum` (block D4: 1966 or E4E0) tells them apart. The citations `[ROM:pc1260/…]` name the files of
6C7E017D; outside D4AA–D5A0 the bytes are the same in both. 6C7E017D is probably the later one: its routine is 4 bytes shorter, filled up, and
cuts katakana right. Neither is the "old" ROM of the books.

## Defects of this ROM

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `DMS 0+2/3` | 6.666666666E-01 instead of ...667E-01: DMS lets the result of the whole expression be cut, not rounded; after `DMS 1+1/0` (ERROR 2) the next `2/3` is cut, too | B:90E9 [ROM:pc1260/bas-1260.rom@90E9] | MAME |
| `EQU# n` with a program of exactly 256, 512 … bytes in memory | no ERROR 1: the program is erased without a message. Only the low byte of the length is tested | B:C685 [ROM:pc1260/bas-1260.rom@C685] | MAME |
| `EQU#` alone, ten times | each call leaves 2 bytes on the CPU stack: after nine ENTER fails, then every line is ERROR 1 | B:C667 [ROM:pc1260/bas-1260.rom@C667] | MAME |
| `EQU#` alone when the BASIC start was moved by a number that is no multiple of 128 | never ends, BRK and CL do nothing | B:C641 [ROM:pc1260/bas-1260.rom@C641] | poked |
| a program halted in the second GOSUB level, `#` (heading list) in RUN mode, `CONT` | a return address is overwritten: RETURN runs the text of the simulation program as BASIC, or ERROR 9 | B:DFD5 [ROM:pc1260/bas-1260.rom@DFD5] | MAME |
| an empty string as a PRINT item: `10 PRINT A$,5`; `10 PRINT "",5` | the 5 is not shown; ERROR 6 | B:8CB3 [ROM:pc1260/bas-1260.rom@8CB3] | MAME |
| `1,MEM#`, `A=1,MEM#` | ERROR 1; `MEM#` alone and `1,MEM` are right | B:B534 [ROM:pc1260/bas-1260.rom@B534] | MAME |
| `10 LPRINT` without a printer | ERROR 8, while `LPRINT "A"` is skipped | B:C786 [ROM:pc1260/bas-1260.rom@C786] | MAME |
| the PRINT mark is on and the printer does not answer | the DEF mark is cleared instead of PRINT (bit of the PC-1401); the next direct calculation clears it | B:CC0D [ROM:pc1260/bas-1260.rom@CC0D] | poked |
| ↑ while `INPUT "NM=";A$` waits | the prompt text is lost, `?` stays | B:ACB6 [ROM:pc1260/bas-1260.rom@ACB6] | MAME |
| `10 CURSOR 20:INPUT A$:PRINT A$` | the `_` of the INPUT stays behind the text | B:CF55 [ROM:pc1260/bas-1260.rom@CF55] | MAME |
| an INPUT that starts in line 2, a reserve key with a keyword at the end of the line, ← | the keyword is not shown, the cursor blinks in line 1 | B:D52B; 6C7E017D: D526 [ROM:pc1260/bas-1260.rom@D526] | MAME |
| an INPUT that starts in line 2, text that begins with a keyword from a reserve key: `5 WAIT 0`, `10 PRINT "123456789012345678901234567890";`, `20 INPUT A$`, SIN key, A … P | N, O and P are not shown, with Q the text moves on. Only in 6C7E017D | 6C7E017D: D4DE [ROM:pc1260/bas-1260.rom@D4DE] | MAME, both ROMs |
| `W`, HELP | π and `^` stand one column too far right | B:E7A7 [ROM:pc1260/bas-1260.rom@E7A7] | MAME |
| simulation program with ten names and one more equation: `#Y=A+B+C+D+E+F+G+H:Z=1:Y=2` | ERROR 3, though no new name is used | B:DDD7 [ROM:pc1260/bas-1260.rom@DDD7] | MAME |
| an error in a simulation: `#A=B:C=A*2:D=1/(C-4)`, B = 2 | ERROR 2 stands under A, not under D | B:DB9F [ROM:pc1260/bas-1260.rom@DB9F] | MAME |
| after MERGE: `CLOAD` or `CHAIN` with a wrong argument | the first program becomes the one edited and run | B:9695, B:963C [ROM:pc1260/bas-1260.rom@9695] [ROM:pc1260/bas-1260.rom@963C] | poked |
| after MERGE: `RESTORE "label"` with the label in another program | later jumps backwards land in that program | B:C26D [ROM:pc1260/bas-1260.rom@C26D] | poked |
| after MERGE: CLOAD of reserve keys in RESERVE mode | programs may be joined with a stale pointer | B:984B [ROM:pc1260/bas-1260.rom@984B] | the last part poked |
| CLOAD of an old-series program while arrays exist | the arrays are lost, B(0) gives ERROR 3 until RUN or CLEAR | B:D748 [ROM:pc1260/bas-1260.rom@D748] | poked |

With katakana (203C b7 set; MAME runs so; `PEEK &203C` in RUN mode tells: 136 = yes, 8 = no; a PC-1261 showed 8 [HW:2026-12-22 PC-1261]):

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `CHR$ 177+"A"` | the second byte of the character is overwritten | B:8A9F [ROM:pc1260/bas-1260.rom@8A9F] | MAME |
| 79 characters in B$(0), `LEN (B$(0)+CHR$ 177)`, CL, 5, ← | the cursor leaves the input line; keys go into the string buffer | B:AFDE [ROM:pc1260/bas-1260.rom@AFDE] | MAME |
| → on a katakana character at the end of the buffer, entry of a simulation | the next keys are stored at 6700 | B:E46D [ROM:pc1260/bas-1260.rom@E46D] | poked |
| `INPUT A$` in line 2, a katakana first, then a reserve key with a keyword and 12 letters | the katakana turns into a keyword (`RANDOM` for code C0). Only in 709E4CE8 | B:D4FB | MAME |
| PASS with a katakana character in the seventh place | the same word is ERROR 9, its first six characters unlock | B:C437 [ROM:pc1260/bas-1260.rom@C437] | MAME |

## Defects shared with the PC-1401

From [../PC-140x/PC-140x-ROM-Defects.md](../PC-140x/PC-140x-ROM-Defects.md), repeated with this ROM in MAME, same result: `"B"+STR$ (LEN "AB")` = `2A`,
`"A"+STR$ ("B"="C")` = `AB`, `1+` and 15 parentheses = ERROR 1, `RND 6` = 7, `1.2.3`, `1E-100`, `A(1,2)=5`, `DIM A$(3)*B(1)`, `DIM C(B(1))` after CLEAR, `A(40)=1` after
`AB=1`, READ past a line that is only a label, `PRINT "ABC";USING LEFT$ ("###"+STR$ 5,3);1` = `  1`. The same code, not repeated: CSAVE M with a calculated address, CLOAD of 120 bytes, INPUT# into
A(27)…. Not here: the late prompt after BRK in LLIST (code). `PRINT "13 characters",5` shows 12 characters here.

## Tests for a real machine

None has been run. PC-1261; the first ones erase or upset the program in memory.

| # | Input | Expected |
|---|---|---|
| 1 | PRO: `10REM` and 59 × `A`, the same for 20, 30, 40; `EQU#1`; `LIST` | no error, the program is gone; with 60 × `A` in line 40 ERROR 1 |
| 2 | `EQU#` ENTER, twelve times, then `1+1` | from about the tenth on ENTER fails, then ERROR 1. OFF and ON again, else ALL RESET |
| 3 | PRO: `10 GOSUB 100` `20 PRINT "END"` `30 END` `100 GOSUB 200` `110 RETURN` `200 STOP` `220 RETURN` `#A=B*C`; RUN: `RUN`, `#`, CL, `CONT` | END is not shown; without `#` it is |
| 4 | PRO: `10 PRINT A$,5`, `CLEAR`, `RUN` | nothing shown |
| 5 | `1,MEM#` | ERROR 1 |
| 6 | PRO: `10 INPUT "NM=";A$`, RUN, ↑ | `?` |
| 7 | PRO: `10 LPRINT`, RUN, no printer | ERROR 8 IN 10 |
| 8 | `W`, HELP | second line: √ in column 1, π in 10, `^` in 18 |
| 9 | recorder: `CLOAD "A"`, `MERGE "B"`, `CLOAD 5`, LIST | ERROR 1, then LIST shows A |
| 10 | recorder: `CLOAD "A"`, `MERGE "B"`, RESERVE mode, CLOAD of a reserve file, LIST | both programs unchanged, or damaged |
| 11 | recorder: two merged programs, the first with `10 "A":GOTO 30` `20 PRINT "ONE"` `25 END` `30 RESTORE "B"` `40 GOTO 20`, the second with `10 "B"` `20 PRINT "TWO"` `25 END`; `RUN "A"` | TWO |
| 12 | CE-126P: `10 LPRINT CHR$ 251;CHR$ 252;CHR$ 250;CHR$ 253` | π √ frame wave, or `] [ ' ~`: the ROM sends 5D 5B 27 7E [ROM:pc1260/bas-1260.rom@A2F1] |
| 13 | CE-126P: `10 LPRINT "X",USING "&&&&&&&&&&&&";"ABCDEFGHIJKLM"` | one line, then three empty ones |
| 14 | reserve key A = `SIN`; PRO: `5 WAIT 0`, `10 PRINT "123456789012345678901234567890";`, `20 INPUT A$`; RUN: `RUN`, SHIFT A, A … N | line 2: ROM 709E4CE8 `567890ABCDEFGHIJKLMN`, ROM 6C7E017D `567890SIN ABCDEFGHIJKLM` and the N missing |
