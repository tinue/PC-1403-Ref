# PC-2500 ROM

Summary: What the PC-2500's three ROMs contain, how they work together, the business software's machine code, and the bugs with triggers.
Scope: PC-2500 (the only version known). Memory map: [PC-1350-Memory-Map.md](PC-1350-Memory-Map.md), section PC-2500 differences. The shared code and its bugs: [PC-1350-ROM.md](PC-1350-ROM.md).
Sources: ROM:pc2500/*, ROM:pc1350/*, SM-2500
Status: ROM-verified; no emulator runs the PC-2500, nothing was tried on a real one

ROM1 is the PC-1350's BASIC ROM with another keyboard, another RAM layout and the plotter; ROM2 is the business software. The checksums the ROM computes itself equal the service manual [ROM:pc2500/r1-2500.bin@8D3A].

## How the ROMs work together

| Item | Fact | Source |
|---|---|---|
| form of ROM2 | a locked PC-1350 module: header 10-15 at 8000, a BASIC program of 678 lines 8030-CFFF, machine code D000-FFFF with vectors D000-D065 | [ROM:pc2500/r2-2500.bin@8000] [ROM:pc2500/r2-2500.bin@D000] |
| execution | latch 7100: b1-b3 = 000 ROM1, 001 ROM2, 111 extension ROM. ROM1 calls ROM2 through 0657, ROM2 calls ROM1 through 0620 | [ROM:pc2500/cpu-2500.bin@0620] [ROM:pc2500/cpu-2500.bin@0657] |
| data | port F b0 = 1 maps ROM2 (or module B, 6D8D b3) for reads | [ROM:pc2500/cpu-2500.bin@157C] |
| where the commands are | ROM2: LPRINT, LLIST, SAVE, LOAD, INPUT #1, PRINT #1, the conversion of old tapes, the plotter; ROM1: everything else | [ROM:pc2500/r2-2500.bin@D000] |
| CALL 0 to CALL 12 | routines for ROM2's program; `PEEK` and `POKE` 0-9 mean system cells while it runs (6D80 b7) | [ROM:pc2500/r1-2500.bin@C990] [ROM:pc2500/r1-2500.bin@C9EC] |
| variables | one list for the user and ROM2's program, told apart by the second name byte; RUN and CLEAR of the one keep the arrays of the other | [ROM:pc2500/r1-2500.bin@BF20] |
| labels | GOTO, GOSUB, RUN and DEF with a label look in ROM2's program first, then in RAM; line numbers do not | [ROM:pc2500/r1-2500.bin@C4EC] |
| plotter | a serial line inside: 1200 baud, inverted, FO b2 data, FO b1 wake-up, IB b7 busy, IB b6 = 0 battery low; ERROR 8 after about 130 s of busy | [ROM:pc2500/r2-2500.bin@D187] |

## Defects of the shared code

All bugs of [PC-1350-ROM.md](PC-1350-ROM.md) are here, too, with these exceptions:

| PC-1350 | PC-2500 | Address |
|---|---|---|
| `9E99>-9E99` gives ERROR 2 | 1 | [ROM:pc2500/r1-2500.bin@90E5] |
| `LINE (10,8)-(30,24),X,B`: the first corner stays as it was | right | [ROM:pc2500/r1-2500.bin@EE8A] |
| CLOAD of an old-series program overwrites the variables | they stay, ERROR 6 without room | [ROM:pc2500/r2-2500.bin@E2E3] |
| MEM$ and `MEM "C"` drop the variables | they stay | [ROM:pc2500/r1-2500.bin@C45C] |

## Defects of the PC-2500

By reading the code; *run* = the single routine was run in a small emulator.

### BASIC

| Trigger | Effect | Address |
|---|---|---|
| program `10 X=1/0`, `20 PRINT "ON"`, `30 END`; LIST (or LLIST), then in RUN mode `GOTO 10` | ON instead of ERROR 2: LIST marks the program as one in a module, most errors are skipped and BRK is ignored until RUN, a program end or a new line | [ROM:pc2500/r1-2500.bin@CDB1] [ROM:pc2500/r2-2500.bin@DA3F] |
| LLIST with module B open | lists lines of the business program or garbage | [ROM:pc2500/r2-2500.bin@D9EB] |
| CSAVE M in RESERVE mode | the file gets the mark of a reserve file with a password; CLOAD M never finds it | [ROM:pc2500/r1-2500.bin@A263] |
| LPRINT to the serial port, 7-bit words, a character 80-FF at the end of a full line | it is sent twice | [ROM:pc2500/r2-2500.bin@DD6A] |
| arrow left or right after an error in an INPUT placed with CURSOR | what is printed below is blanked, the message may stay | [ROM:pc2500/r1-2500.bin@E6DF] |
| `INPUT #"T";A(27)*` of strings from an old-series machine | they stay in the old character code | [ROM:pc2500/r2-2500.bin@E414] |
| a program that fills a module | no ERROR 6, the ROM writes on behind the memory | [ROM:pc2500/r1-2500.bin@BABF] |

### Business software

| Trigger | Effect | Address |
|---|---|---|
| a text of 23 characters in a cell, cursor on the last one, INS | 256 bytes at 6A97 move up by one: names, formulas and cells at the top of the memory are damaged (run) | [ROM:pc2500/r2-2500.bin@EDC7] |
| the same with DEL | 256 bytes at 6B98 move down by one: work cells of the program and the user's variables R-Z (run) | [ROM:pc2500/r2-2500.bin@EDED] |
| DEF + a letter or SPACE where a text is typed | a P appears; at the INPUTs of the program (title) perhaps a crash | [ROM:pc2500/r1-2500.bin@EC50] |
| formulas `T=P/Q:U=P+Q` with Q = 0 | T shows `*****`, U is not computed | [ROM:pc2500/r1-2500.bin@F666] |
| BUSINESS FORMAT with 0 decimals, `B=A*2`, A = 1.4 | 2 instead of 3: formulas compute with the number as displayed | [ROM:pc2500/r1-2500.bin@FA71] |
| a value that makes a formula fail while totals are shown | the old total and average stay on the display | [ROM:pc2500/r2-2500.bin@FA79] |
| DEL on the only row of a table with a total row | the text in the first column of the total row is lost | [ROM:pc2500/r2-2500.bin@FCC6] |
| graph, column selection from the 10th column on | the `:` mark is refused or two columns carry it | [ROM:pc2500/r2-2500.bin@F2EA] [ROM:pc2500/r2-2500.bin@F3DB] [ROM:pc2500/r2-2500.bin@F268] |
| LOAD a file, PRINT TABLE without showing it | totals rounded with the format of the table shown last | [ROM:pc2500/r2-2500.bin@F800] |
| formula editor: 78 characters, CA, then more | the 78th character is overwritten (run) | [ROM:pc2500/r2-2500.bin@EFCE] |
| BRK while `** SORTING **` is shown | the rows stay partly sorted, no message; none is lost | [ROM:pc2500/r2-2500.bin@F59C] |

## Hardware tests

| Test | Expected |
|---|---|
| a program without PASS, then RESET without a key held | program gone = the port lines driven at the start do not read back as 1 [ROM:pc2500/r1-2500.bin@FFC4]; the service manual does not say |
| the first line of the table *BASIC* | ON |
| a text of 23 letters in a cell, INS | garbage in the table or an error: save the file first |
