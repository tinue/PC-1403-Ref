# PC-1475 ROM

Summary: What the PC-1475's ROM contains, its double precision, matrix and statistics CALLs, and its bugs with triggers.
Scope: PC-1475. Memory: [PC-1475-Memory-Map.md](PC-1475-Memory-Map.md). What it shares with the PC-1360: [../PC-1350-1360/](../PC-1350-1360/).
Sources: ROM:pc1475/*
Status: ROM-verified; nothing here was tried on a real machine. Calc-U-1600 runs the ROM: there the file card in slot 2 gives `DSKF 3` = 58624 with 64 KB and 28160 with 32 KB. Column *Seen*: **run** = the ROM's routine run by itself on a small CPU core (file card: with a model of the card), **code** = read only

`B2:5462` = bank 2, address 5462. The ROM is the PC-1360's, bank for bank, with the PC-1403's CAL mode and matrices (banks 6 and 7); double precision, the RAM file card and the statistics are new.

## Facts

- A literal with more than 10 digits, or with `#` behind it, is double (20 digits). `#` after an exponent ends the expression: write `1D60`, not `1E60#` [ROM:pc1475/b2-1475.rom@5455].
- `PEEK` and `POKE` do not select a card bank, the PC-1360's do.
- `CONVERT` 1 = PC-1460/1425, 2 = PC-1360, 3 = PC-1450 [ROM:pc1475/b4-1475.rom@6F53].
- `SET MEM` from "2" to "B" or "D" and from these to "2" is ERROR 1: go through "1" [ROM:pc1475/b3-1475.rom@597A].
- RAM file card: `F:`, `DSKF 3`; random files hold at most 4095, 2047, 1023 or 511 records (32, 64, 128, 256 bytes); a record that was never written shows left-overs [ROM:pc1475/b6-1475.rom@4FDE].
- A matrix of 4 × 4 or more counts as singular only when a pivot is exactly 0; rounding can hide it [ROM:pc1475/b7-1475.rom@5297].
- `CALL &1F9C` (one variable) and `CALL &1FA0` (linear regression) compute statistics of `MD(,)`: columns in `X` and `Y`, counted from 0; error code in `E`: 1 calculation, 3 array missing, 5 bad column. `ST(0,0)`–`ST(0,16)` = n, Σx, Σx²,
  Σxy, Σy, Σy², mean x, sx, σx, mean y, sy, σy, r, a, b, c, d. Values with exponent 99 count as empty [ROM:pc1475/cpu-1475.rom@1F9C] [ROM:pc1475/b7-1475.rom@5A8F].

## Defects: calculation

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `MDF B(1,2)`, B with two dimensions | ERROR 1: the subscripts are counted as arguments of MDF; `X=B(1,2)`, `MDF X` works. The PC-1360 does the same | B2:58FA [ROM:pc1475/b2-1475.rom@58FA] | code |
| `DMS` in a longer expression | the end result is cut, not rounded; the mark survives into the next command | B2:64C9 [ROM:pc1475/b2-1475.rom@64C9] | run |
| `"A"+STR$ ("B"="C")` | `AB` instead of `A0` | B2:66C4 [ROM:pc1475/b2-1475.rom@66C4] | run |
| `HSN -.0005#`, also HTN, AHS, AHT between -1E-3 and 0 in double precision | the result is positive | B2:7DD4 [ROM:pc1475/b2-1475.rom@7DD4] | run |
| `HCS`, `HSN` below about -228; `HTN` below -228 and above 230.26; `AHS`, `AHC` from `1D50` on | ERROR 2 | B2:6A76, B2:7E7F, B2:7EDD [ROM:pc1475/b2-1475.rom@6A76] [ROM:pc1475/b2-1475.rom@7E7F] | run |
| `HTN`, `AHT`, `AHS` near 1E-2 | the last digits are wrong | B2:6A48 [ROM:pc1475/b2-1475.rom@6A48] | run |
| `INT (-1234567890123456789-.00001)` | ...789 instead of ...790: the last guard digit is dropped | B2:6DB3 [ROM:pc1475/b2-1475.rom@6DB3] | run |
| `USING "####.#"`, `MDF 9.96#` | 0 | B2:718A [ROM:pc1475/b2-1475.rom@718A] | run |
| `A=1/7`, then `(-128)^A`; `A=1/9`, then `(-512)^A` | ERROR 2 instead of -2; `(-128)^(1/7)` is right. The PC-1401, 1403, 1421 and 1360 fail with 1/7 in the emulator | B7:7446 [ROM:pc1475/b7-1475.rom@7446] | run |
| `RSET A$=""` | 256 bytes too many are written | B2:5266 [ROM:pc1475/b2-1475.rom@5266] | code |
| ENG, TAB 2, `999.999 =` | 10.00E 00 instead of 1.00E 03 | B6:5A9D [ROM:pc1475/b6-1475.rom@5A9D] | run |

## Defects: matrices and statistics

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| determinant that reaches 1E100 only by rounding, `CALL &1F74` | `E` = 0, `X` unchanged; same on the PC-1403 | B7:4477 [ROM:pc1475/b7-1475.rom@4477] | run |
| linear equations (`CALL &1F94`) with an overflow, BRK or OFF | `E` = 9 instead of 4; CAL mode shows ERROR | B7:4AF1 [ROM:pc1475/b7-1475.rom@4AF1] | run |
| matrix menu, `.` as first key of a number | refused: `.5` becomes 5 | B6:6050 [ROM:pc1475/b6-1475.rom@6050] | run |
| all y equal, `CALL &1FA0` | a = 0 and `E` = 0 instead of a = y | B7:5C11 [ROM:pc1475/b7-1475.rom@5C11] | run |
| x and y about 1E30, or about 1E-26, `CALL &1FA0` | r, a and b are 0 and `E` = 0: the product of the two sums of squares leaves the range of numbers; a and b in CAL mode are right | B7:5C11 [ROM:pc1475/b7-1475.rom@5C11] | run |
| `DIM MD(2,255)`, `CALL &1FA0` or `CALL &1F9C` | the first row is counted three times, the others not at all: 256 columns become 0 | B7:5C6B [ROM:pc1475/b7-1475.rom@5C6B] | run |
| inverse of a singular matrix of 4x4 or more | sometimes a meaningless matrix instead of error 3: only a pivot of exactly 0 is refused, not a rounding residue | B7:5297 [ROM:pc1475/b7-1475.rom@5297] | run |
| x = 1.234567 seven times | sx = 0.00002; with constant x a and b may appear instead of an error | B7:5D74 [ROM:pc1475/b7-1475.rom@5D74] | run |
| STAT mode with one variable, key C | a meaningless number or E | B6:78D6 [ROM:pc1475/b6-1475.rom@78D6] | run |
| rows inserted in the STAT data while A(27) exists, then `PRINT #"T";A*` | wrong data on the tape; `INPUT #` stores to a wrong address | B7:61FB [ROM:pc1475/b7-1475.rom@61FB] | run; tape: code |

## Defects: RAM file card

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| **a file is deleted** (`KILL`, or SAVE, COPY, OPEN over an old file) | FF FF is written into a data cluster (card byte 7DD8; 0DD8, 1DD8, 3DD8 on 4, 8, 16 KB): **another file is damaged** when it lies there | B5:7AA2 [ROM:pc1475/b5-1475.rom@7AA2] | run |
| SAVE or COPY over an old file on a full card | the old file is lost | B5:70EC, B6:4757 [ROM:pc1475/b5-1475.rom@70EC] [ROM:pc1475/b6-1475.rom@4757] | run |
| `MERGE "F:"` into an empty program; of a third file | ERROR 1; the end mark is lost | B5:6B8B, B5:6C36 [ROM:pc1475/b5-1475.rom@6C36] | run |
| `MERGE "F:Z"`, `LOAD "F:A"`, delete the last line | hangs | B5:6BB7 [ROM:pc1475/b5-1475.rom@6BB7] | run |
| `LOAD "F:…"` with `PASS` set | the protected program is replaced | B5:6B53 [ROM:pc1475/b5-1475.rom@6B53] | code |
| `FILES "F:*.DAT"` | counts files that it does not find | B5:7845 [ROM:pc1475/b5-1475.rom@7845] | run |
| `COPY "X:A" TO "B"` | goes to the card; without a card ERROR 8 | B5:5B8F, B6:4A61 [ROM:pc1475/b5-1475.rom@5B8F] [ROM:pc1475/b6-1475.rom@4A61] | run |
| `COPY` with `F:` and a memory card in slot 2 that is no file card | single 00 bytes may be written into it | B6:48BE [ROM:pc1475/b6-1475.rom@48BE] | run |
| `COPY "F:*.*" TO "F:*.BAK"` | copies its own copies, ends in ERROR 8 | B6:4757 [ROM:pc1475/b6-1475.rom@4757] | run |

## Defects: programs, tape, output

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| `CONVERT 3` with 64 KB | the program is converted although ERROR 6 comes | B4:79EC [ROM:pc1475/b4-1475.rom@79EC] | run |
| `CSAVE@`, or CLOAD of a PC-1350 file, with `GOTO 70000` | becomes `GOTO 4464` | B4:7281 [ROM:pc1475/b4-1475.rom@7281] | run |
| CLOAD of a 70/71 or 20/21 file in RESERVE mode | ERROR 9, and the BASIC program is deleted | B4:6086 [ROM:pc1475/b4-1475.rom@6086] | code |
| `PAINT` after a rectangle of `RLINE ,,,B` | far outside the rectangle; the PC-1360 is right | B3:7A0C [ROM:pc1475/b3-1475.rom@7A0C] | run |
| direct `LPRINT` with a double in the last field | prints, then ERROR 1: the end of the line copy is overwritten | B1:4F8A [ROM:pc1475/b1-1475.rom@4F8A] | code |
| the first `^` in a USING format | tests the wrong flag | B0:5852 [ROM:pc1475/b0-1475.rom@5852] | code |
| `10 PRINT "ABC";USING LEFT$ ("###"+STR$ 5,3);1` | wrong column | B1:4A82 [ROM:pc1475/b1-1475.rom@4A82] | code |
