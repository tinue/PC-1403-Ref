# PC-1245 ROM

Summary: What the ROM of the PC-1245 does differently from the PC-1250's, and its bugs with triggers.
Scope: PC-1245. What it shares with the PC-1250: [PC-1250-ROM.md](PC-1250-ROM.md). Memory cells: [PC-1250-Memory-Map.md](PC-1250-Memory-Map.md).
Sources: ROM:pc1245/cpu-1245.rom, ROM:pc1245/bas-1245.rom, EMU (as marked)
Status: ROM-verified; column *Seen* says what was also observed in MAME; nothing was tried on a real machine

`C:` = CPU ROM, `B:` = BASIC ROM. *Seen*: **MAME** = in MAME's `pc1245` (December 2026), **code** = read only.

## Facts

- 16 characters: columns 0-11 at F800-F83B, columns 12-15 at F87B down to F868 [ROM:pc1245/bas-1245.rom@69D9]. `PRINT a,b` uses two fields of 8; numbers there turn to E notation from 1E6, else from 1E10 [ROM:pc1245/bas-1245.rom@6885].
- The reserve keys have fixed keywords: SHIFT A is INPUT, B DIM, C GOSUB, D THEN and so on, 18 in all [ROM:pc1245/bas-1245.rom@49CB]. There is no reserve area; the program begins at C000. CSAVE in RSV mode saves
  48 bytes of ROM, CLOAD there has no effect [ROM:pc1245/bas-1245.rom@6DC7].
- SETCOM does not exist, so LPRINT, LLIST, PRINT, CSAVE, CLOAD, PRINT # and INPUT # cannot go to a serial device. KEY ON, COM$, INSTAT, OUTSTAT and ROM are there [ROM:pc1245/bas-1245.rom@6B96] [ROM:pc1245/bas-1245.rom@6C86].
- Unlike the PC-1250 the tape reader waits for a leader, 128 periods of about 3 to 4.9 kHz, and `*` appears when a file is found [ROM:pc1245/bas-1245.rom@72E5].
- `VAL` skips blanks inside an exponent [ROM:pc1245/cpu-1245.rom@0522].

## Defects

Gone against the PC-1250: PASS with a longer text, `RESTORE:`, USING with .001 (all tried in MAME); the LLIST hang, the lost arrays after PRINT # and INPUT # of A(n) (code). New ones:

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `A(1,2)=5`, then `B`; `DIM A(1,30)` | 5; the elements A(27)-A(30) are made. Both should be ERROR 1 | C:1A0E [ROM:pc1245/cpu-1245.rom@1A0E] | MAME |
| `DIM B(2,3)`, `B(1/3*3,2)=8` | sets B(0,2) instead of B(1,2): the first of two subscripts is not rounded | C:1A0E [ROM:pc1245/cpu-1245.rom@1A0E] | MAME |
| `10 PRINT "ABCDEFGHIJKL",5` | `ABCDEFGHIJKL  5.` instead of `ABCDEFGH      5.` | B:6885 [ROM:pc1245/bas-1245.rom@6885] | MAME |
| `B=5`, `PRINT #A(B)`, also INPUT # | ERROR 3; `A(5)` works | B:745A [ROM:pc1245/bas-1245.rom@745A] | MAME |
| `PRINT #A(20+20)` without A(27) up | no error, A(27)-A(40) are made | B:745A [ROM:pc1245/bas-1245.rom@745A] | MAME |

The code of these defects is the PC-1250's; for more triggers see its page:

| Defect | Address here | Seen |
|---|---|---|
| `14^6` 7529535.999, `INT (14^6)` 7529535, `1/3*3=1` 0 | C:0982, C:0CDE, C:0C39 [ROM:pc1245/cpu-1245.rom@0982] [ROM:pc1245/cpu-1245.rom@0CDE] [ROM:pc1245/cpu-1245.rom@0C39] | MAME |
| `DMS 0+2/3`: the last digit is cut | C:0A3A [ROM:pc1245/cpu-1245.rom@0A3A] | MAME |
| `"A"+STR$ ("B"="C")` AB, `"B"+STR$ (LEN "AB")` 2A | C:0C59, C:0EA0 [ROM:pc1245/cpu-1245.rom@0C59] [ROM:pc1245/cpu-1245.rom@0EA0] | MAME |
| `9.999999999E99+9E89` shows 1. | C:1276 [ROM:pc1245/cpu-1245.rom@1276] | code |
| `A(30)=7`, `0+A(0,0)` shows 7 | C:14B7 [ROM:pc1245/cpu-1245.rom@14B7] | MAME |
| `10:PRINT 1` keeps the colon: ERROR 9 | B:4E58 [ROM:pc1245/bas-1245.rom@4E58] | MAME |
| `DIM C$(3)*B(1)` makes a wrong size | B:5110 [ROM:pc1245/bas-1245.rom@5110] | MAME |
| FOR tests the limit before it adds the step | B:5479 [ROM:pc1245/bas-1245.rom@5479] | MAME |
| computed USING loses the text before it | B:59BA [ROM:pc1245/bas-1245.rom@59BA] | MAME |
| CHAIN to a line above 999: wrong error number; a calculated line destroys the name | B:5C03, B:739F [ROM:pc1245/bas-1245.rom@5C03] [ROM:pc1245/bas-1245.rom@739F] | code |
| `CSAVE M 1000,1001+SIN 0` ERROR 9 | B:6D2D [ROM:pc1245/bas-1245.rom@6D2D] | MAME |
| CLOAD M, PRINT #, INPUT # with a name and a calculated address or index | B:6FA2, B:745A, B:7765 [ROM:pc1245/bas-1245.rom@6FA2] [ROM:pc1245/bas-1245.rom@745A] [ROM:pc1245/bas-1245.rom@7765] | code |
| `PRINT #Z(*)` without DIM: ERROR 0 | B:745A [ROM:pc1245/bas-1245.rom@745A] | MAME |
| padding of `&` on the printer; printer error after a direct calculation is not shown | B:6926, B:6039 [ROM:pc1245/bas-1245.rom@6926] [ROM:pc1245/bas-1245.rom@6039] | code |
| INPUT # overwrites the end mark of the program | B:7765 [ROM:pc1245/bas-1245.rom@7765] | code |
