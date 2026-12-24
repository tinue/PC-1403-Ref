# PC-1350 ROM

Summary: What the PC-1350's ROM contains, the memory at 8000 (program modules, extension ROM), and its bugs with triggers.
Scope: PC-1350, ROM version 1 (`ROM:pc1350/bas-1350.rom`); what version 0 does otherwise in its own section. The PC-2500 shares most of the code: [PC-2500-ROM.md](PC-2500-ROM.md). Memory map: [PC-1350-Memory-Map.md](PC-1350-Memory-Map.md); PC-1360: [PC-1360-ROM-Defects.md](PC-1360-ROM-Defects.md).
Sources: ROM:pc1350/*, ROM:pc1350v0/*, ROM:pc1360/*, ROM:pc1450/*, EMU (MAME pc1350 with these images)
Status: ROM-verified; most bugs also seen in MAME, none on a real PC-1350

The ROM shares its source with the PC-1450 (hardware, serial port, TEXT, tape), the PC-1260 (display rows) and the PC-1401 (evaluator); the graphics statements are the forerunner of the PC-1360's.

## Memory at 8000 behind the BASIC ROM

| Item | Fact | Source |
|---|---|---|
| program module | port F b0 = 1 maps it for data reads at 8000-FFFF; the BASIC ROM keeps executing | [ROM:pc1350/cpu-1350.rom@142B] |
| header | as a RAM block: 10 11 12 13 14 15 at 8000, the program from 8030 | [ROM:pc1350/bas-1350.rom@8884] |
| cells | 6F16 b0 locked, b1 writable; 6F18-6F19 program start, 6F1A-6F1B end | [ROM:pc1350/bas-1350.rom@8884] |
| extension ROM | selected with 77FF b7 (the bare PC-1350 has no latch there); 6F16 b4 found, b5 active; started with DEF ENTER; a CALL without a valid address goes to its entry 8011 | [ROM:pc1350/cpu-1350.rom@050B] [ROM:pc1350/cpu-1350.rom@1276] [ROM:pc1350/bas-1350.rom@C35D] |

## Defects

*Seen*: MAME = tried in MAME's pc1350; MAME* = with the serial receive and send routines patched or the module cells poked; code = read only.

### BASIC and calculations

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `1,POINT (0,0)` or `1,OPEN$` as a direct line | ERROR 1; alone both work | [ROM:pc1350/bas-1350.rom@B235] | MAME |
| `A(1,2)=5` without DIM A | sets A(2) = B instead of ERROR 3 | [ROM:pc1350/cpu-1350.rom@1A58] | MAME |
| 16 nested `(` | ERROR 1 instead of ERROR 5 | [ROM:pc1350/cpu-1350.rom@102B] | MAME |
| `PRINT "A"+STR$ ("B"="C")`; `STR$ ("A"="B")` | `AB` instead of `A0`; `AB0` instead of `0`: a comparison leaves its operands in the string buffer | [ROM:pc1350/bas-1350.rom@8AC0] | MAME |
| `10 PRINT "ABC";USING LEFT$ ("###"+STR$ 5,3);1` | `  1`: STR$ in a computed format spoils the column, the ABC is lost | [ROM:pc1350/bas-1350.rom@D414] | MAME |
| numbers typed wrongly: `1.2.3`, `1E-100`, `1E123`, `1E--2` | taken without an error as 1.23, 1, 1E23 and 100 | [ROM:pc1350/cpu-1350.rom@0EC2] | MAME |
| `DMS 0+2/3` | 6.666666666E-01 instead of ...667E-01: the end result is cut, not rounded; after `DMS 1+1/0` (ERROR 2) the next `2/3` is cut, too | [ROM:pc1350/bas-1350.rom@91D0] | MAME |
| first calculation after the memory was lost, such as `1/7` | may be cut: 1.428571428E-01, the second time ...429E-01. The start does not clear the mark that DMS sets | CPU 036F [ROM:pc1350/cpu-1350.rom@036F] | MAME |
| `A=1/7`, then `(-128)^A` | ERROR 2; `(-128)^(1/7)` = -2 is right. PC-1261 and PC-1450: same | [ROM:pc1350/bas-1350.rom@9163] | MAME |
| `RND 6` with the seed 0.217391304347 | 7 | [ROM:pc1350/bas-1350.rom@8F6D] | MAME |
| `VAL A$(0)` with 80 characters | the CR behind the string lands in the input buffer: LEFT recalls an empty line | [ROM:pc1350/bas-1350.rom@8D58] | MAME |
| `DIM A$(3)*B(1)` | creates A$(1): the length overwrites the subscript | [ROM:pc1350/bas-1350.rom@BF7E] | MAME |
| READ, then a line with only a label (`30 "A"`) | the line after it is skipped, DATA or not | [ROM:pc1350/bas-1350.rom@C402] | MAME |
| RESTORE "label" of another merged block | the next GOTO or GOSUB searches the wrong block | [ROM:pc1350/bas-1350.rom@C451] | MAME |
| `CSAVE M &4000,2^14+16` | ERROR 9: `^`, LOG, SIN … destroy the start address and the name | [ROM:pc1350/bas-1350.rom@96AD] | MAME |
| `PRINT# "D";A(I)` | ERROR 3; `A(2)` works | [ROM:pc1350/bas-1350.rom@A017] | MAME |
| LPRINT of a number without a printer | ERROR 8, where `LPRINT "A"` is skipped | [ROM:pc1350/bas-1350.rom@C781] | MAME |
| MEM$ after a new program line with `MEM "C"` | "B", and `MEM "B"` does nothing until `MEM "C"` is given again | [ROM:pc1350/bas-1350.rom@BB42] | MAME |
| TEXT with a line of one digit and 78 characters | the program is moved wrongly and TEXT does not end | [ROM:pc1350/bas-1350.rom@BB60] | MAME |
| CLOAD of an old-series program with variables in memory | the variables are overwritten and still taken for valid | [ROM:pc1350/bas-1350.rom@CDA3] | MAME |

### Display and graphics

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `PSET (10,LN 0)`, also PRESET, LINE, GCURSOR | no ERROR 2, the dot (10,0) is set; `PSET (10,1/0)` gives ERROR 1 | [ROM:pc1350/cpu-1350.rom@1E8B] | MAME |
| `LINE (10,8)-(30,24),X,B` | the corner given first is inverted twice and stays as it was | [ROM:pc1350/bas-1350.rom@EC12] | MAME |
| LINE with a pattern | the low byte draws dots 1-8, the high byte dots 9-16 (as on the PC-1360) | [ROM:pc1350/bas-1350.rom@EAAE] | MAME |
| an item that begins on the last place of the screen: 45 + 45 + 5 characters, then `;"X"` | the X is lost | [ROM:pc1350/bas-1350.rom@D786] | MAME |
| `PRINT USING "&&&&&&&&&&&&&"` with 14 characters after a `,` | the screen is blanked below and scrolls | [ROM:pc1350/bas-1350.rom@D985] | MAME |
| an ERROR 1 or 9 in PRINT, then an operator key or the up arrow | an empty input line | [ROM:pc1350/bas-1350.rom@D3E7] | MAME |
| PRINT with seven `,` | the last row in use is wrong for the next message | [ROM:pc1350/bas-1350.rom@D82A] | MAME |
| editing a program line that grows into a new row, cursor not on the first place | the program line below is overwritten on the screen | [ROM:pc1350/bas-1350.rom@D042] | MAME |
| TEXT mode, a long line | shown without its first characters although all of it fits | [ROM:pc1350/bas-1350.rom@D0A3] | MAME |
| INPUT at a CURSOR position, CLS key without an answer | everything below is blanked | [ROM:pc1350/bas-1350.rom@E3AF] | MAME |
| reserve key `SIN` at an INPUT in column 22, text without a blank to the left | the machine hangs, BRK included | [ROM:pc1350/bas-1350.rom@DF26] | MAME |

### Serial port, tape and modules

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| SAVE of a line whose text is longer than 256 characters (30 times RESTORE) | the number of the last error instead of ERROR 6 | [ROM:pc1350/bas-1350.rom@F404] | MAME* |
| `INPUT #1 A` while A$ is set and a variable was read before | ERROR 9; in a FOR loop an old string can overwrite the fourth loop | [ROM:pc1350/bas-1350.rom@FDE1] | MAME* |
| `INPUT #1` while the sender goes on after the line ends | the character before a held line end is read again | [ROM:pc1350/bas-1350.rom@FF22] | MAME* |
| LOAD of a program that grows past 6000 with `MEM "C"` | afterwards CLEAR puts the variables below the program end: ERROR 6 | [ROM:pc1350/bas-1350.rom@F76E] | MAME* |
| SAVE or LLIST with a module open | runs on behind the end of the program in RAM | [ROM:pc1350/bas-1350.rom@F5F3] [ROM:pc1350/bas-1350.rom@F7DD] | MAME* |
| up arrow or LIST in a locked module | the bytes behind the program end are shown as lines | [ROM:pc1350/bas-1350.rom@E208] | code |
| CSAVE: program that fills its last 120-byte block, with the block sum FF | CLOAD does not find the end and the program is lost | [ROM:pc1350/bas-1350.rom@97DA] | code |
| CLOAD M: error in the last block | not noticed | [ROM:pc1350/bas-1350.rom@9B12] | code |

## Version 0

`PEEK &FFF0` = 206. The CPU ROM is the same; most of the BASIC ROM lies elsewhere, so only its jump vectors 8006-8089 and the CPU ROM may be called by
programs for both versions. Eleven of the defects above were tried again in MAME and are in version 0, too (1,POINT; A(1,2)=5; STR$ of a comparison; computed USING; wrongly typed numbers; DMS; 1/7 after a memory loss; (-128)^A; DIM A$(3)*B(1); READ with a label line; PSET (10,LN 0)); the others were not. Addresses here are version 0 addresses.

**Binary serial transfer.** Version 0 accepts the code `B` in OPEN with 8 data bits, `OPEN "1200,N,8,1,B,C,&1A"` (version 1: ERROR 1) [ROM:pc1350v0/bas-1350.rom@FA08]. Without checksums:

| Statement | Bytes | Source |
|---|---|---|
| SAVE, LOAD | FF, length − 1 (high, low), the program | [ROM:pc1350v0/bas-1350.rom@F2A6] |
| SAVE, LOAD in RESERVE mode | FF, the 144 bytes 6F6F-6FFE | [ROM:pc1350v0/bas-1350.rom@F30D] |
| PRINT #1, INPUT #1: A-Z, A(n) | FE 00 00 00 00, 8 bytes per variable (last byte first), 0D | [ROM:pc1350v0/bas-1350.rom@F184] |
| arrays, two-letter variables | the 5 label bytes of the entry, then the data | [ROM:pc1350v0/bas-1350.rom@F22F] |

Defects that version 1 no longer has:

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `LEN (B$(0)+"25 characters")` with 58 characters in B$(0) | 83 instead of ERROR 5: the string runs into the input line | [ROM:pc1350v0/cpu-1350.rom@0E3F] | MAME |
| `"A"+STR$ LEN "XY"` | `2X` instead of `A2` | [ROM:pc1350v0/bas-1350.rom@8C4C] | MAME |
| `DIM B(5):PRINT #A(1)` | ERROR 3; afterwards A(n) no longer means A-Z | [ROM:pc1350v0/bas-1350.rom@9D39] | MAME |
| INPUT with a prompt, SHIFT + left | the cursor goes into the prompt | [ROM:pc1350v0/bas-1350.rom@E248] | MAME |
| INPUT at a CURSOR position, wrong answer, then CLS or a cursor key | the message stays; the answer comes back in column 0 | [ROM:pc1350v0/bas-1350.rom@DF6E] [ROM:pc1350v0/bas-1350.rom@E0B4] | MAME |
| BRK after CLS, or a cursor key after BRK, then typing | the line is drawn over the BREAK message | [ROM:pc1350v0/bas-1350.rom@CF14] [ROM:pc1350v0/bas-1350.rom@E0F5] | MAME |
| `CURSOR 0,0:PRINT "X"` with the RUN line in the last row, then an error or BRK | the ERROR or BREAK message is not visible | [ROM:pc1350v0/bas-1350.rom@CFA6] | MAME |
| string result of 73 and more characters | its last row is overwritten | [ROM:pc1350v0/bas-1350.rom@D99A] | MAME |
| CSAVE M with locked memory | not refused | [ROM:pc1350v0/bas-1350.rom@955A] | MAME* |
| automatic power-off, RAM card changed, power on | goes on with the old pointers | [ROM:pc1350v0/bas-1350.rom@86F9] | code |
| `CLOAD?` of a file whose last block is full, more lines in memory | no error | [ROM:pc1350v0/bas-1350.rom@98C8] | code |
| MERGE, then serial LOAD | the block pointers of the old program stay | [ROM:pc1350v0/bas-1350.rom@F3DA] | code |
| RESTORE n in RAM with a program module in | searches the module | [ROM:pc1350v0/bas-1350.rom@C226] | code |
| POKE, INPUT#, OPEN, CONSOLE in a program module | mostly ERROR 1 | [ROM:pc1350v0/bas-1350.rom@C168] [ROM:pc1350v0/bas-1350.rom@9F8B] [ROM:pc1350v0/bas-1350.rom@F945] [ROM:pc1350v0/bas-1350.rom@FA8F] | code |
| BREAK, single step or TRON in a program module | wrong line number | [ROM:pc1350v0/bas-1350.rom@A876] | code |
