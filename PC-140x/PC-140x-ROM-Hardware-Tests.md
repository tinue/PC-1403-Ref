# PC-140x ROM hardware tests

Summary: Short tests with the expected result, read off the ROM listings and still to be run on real machines.
Scope: PC-1403, PC-1403H, PC-1401, PC-1402, PC-1421
Sources: ROM:pc1403/*, ROM:pc1401/*, ROM:pc1421/*, EMU (as marked)
Status: draft

Predictions from the code. **None of these has been run on a real machine.** Where Calc-U-1403 agrees, the code was read
correctly; the real machine then only confirms the ROM image and the emulator. A confirmed result goes into the topic
page as `[HW:date machine]`, and its row here is deleted. The bugs behind many of them:
[PC-140x-ROM-Defects.md](PC-140x-ROM-Defects.md).

"RUN:" = typed in RUN mode, then ENTER. "PRO:" = entered as program lines in PRO mode after `NEW`, then `RUN` in RUN mode.

## PC-1403 / PC-1403H: BASIC

Not tried in Calc-U either.

### Jumps and statements

| # | Input | ROM predicts | Refuted by | Source (bank 08) |
|---|---|---|---|---|
| 1 | PRO: `10 GOTO 30:END` / `20 END` / `30 PRINT "OK"` | ERROR 1 IN 10 | OK shown | JUMP_SET 7321 |
| 2 | PRO: `10 GOSUB 30` / `20 END` / `30 RETURN:END` | ERROR 1 IN 30 | clean end | JUMP_SET 7321 |
| 3 | PRO: `10 ON 3 GOTO 30,40:PRINT "S"` / `20 END` / `30 END` / `40 END` | S shown (continues after ON) | nothing shown | KW_ON 7298 |
| 4 | PRO: `10 RESTORE 30:READ A:PRINT A` / `20 DATA 1` / `30 DATA 2` / `40 DATA 3` | 2 | 3 | KW_RESTORE 740D |
| 5 | as 4, but `RESTORE 25` | ERROR 4 IN 10 | 2 | KW_RESTORE |
| 6 | PRO: `10 DATA 1:DATA 2` / `20 READ A,B` | ERROR 5 IN 20 | no error | KW_READ 7392 |
| 7 | PRO: `5 N=0` / `10 N=N+1:GOSUB 10`; after the error, RUN: `N` | ERROR 5 IN 10, N = 11 | N = 10 | KW_GOSUB, FF36 |
| 8 | PRO: `5 N=0` / `10 N=N+1:FOR I=1 TO 2:GOTO 10`; then `N` | ERROR 5 IN 10, N = 6 | endless loop | KW_FOR 70ED |
| 9 | PRO: `10 IF -1 PRINT "T"` / `20 PRINT "E"` | only E | T shown | KW_IF 7434 |
| 10 | `TRON`, PRO: `10 A=1:B=2:C=3` / `20 END`, RUN, count the ↓ presses | one stop for line 10 | three stops | 6744 |
| 11 | PRO: `10 GOTO 0+20` / `20 PRINT 1` | ERROR 4 IN 10 | 1 shown | GOTO_TARGET |
| 12 | PRO: `10 A`, RUN | ERROR 9 IN 10 | ERROR 1 or none | EXEC_STMT 682D |
| 13 | RUN: `LET A=1` (also `REM X`, `END`) | ERROR 1 | no error | permission bits |
| 14 | PRO: `10 LIST`, RUN | ERROR 1 IN 10 | a listing | permission bits |

### Line editor, DELETE, RENUM

| # | Input | ROM predicts | Refuted by | Source (bank 08) |
|---|---|---|---|---|
| 15 | PRO: `000010 A=1`, then LIST | stored as line 10 | ERROR 4 | KEY_ENTER 6BCC |
| 16 | PRO: `10 REMARK`, LIST | `10 REM ARK` | other text | TOKENIZE 6E1D |
| 17 | PRO: lines 10, 20, 30, then `RENUM ,30` | ERROR 9 | renumbered | KW_RENUM 7933 |
| 18 | PRO: `RENUM 70000` | ERROR 4 | ERROR 3 | 7978 |
| 19 | PRO: `RENUM 10,10,0` | ERROR 3 | renumbered | KW_RENUM |
| 20 | PRO: `10 GOTO 99`, then `RENUM` | ERROR 4 IN 10 | plain ERROR 4 | FF8B b2 |
| 21 | PRO: `10 IF A THEN LOAD "X"`, `RENUM` | ERROR 9 IN 10 | renumbered | RN_THEN 7CF5 |
| 22 | PRO: `10 GOTO 020` / `20 END` (LIST must show `020`), `RENUM`, LIST | line 10 `GOTO 20`, the line after it broken | clean `10 GOTO 20` / `20 END` | RENUM_REF |
| 23 | PRO: `DELETE` alone; `DELETE 15` with no line 15 | ERROR 1; ERROR 4 | other | KW_DELETE 77C6 |
| 24 | PRO: `10 DELETE 20`, RUN | ERROR 1 IN 10 | — | permission bits |

### Functions and expressions (RUN mode)

| # | Input | ROM predicts | Refuted by | Source (bank 08) |
|---|---|---|---|---|
| 25 | `AHS 0.0009` | 8.999998959E-04 (correct 8.999998785E-04) | 8.999998785E-04 | HYP_SMALL |
| 26 | `PRINT 5 XOR 3` | 6 | ERROR 1 | LOGIC_OP |
| 27 | `PRINT 1+4E-11=1` and `PRINT 1+6E-10=1` | 1 and 0 | 0, or 1 for the second | NUM_COMPARE |
| 28 | `PRINT 2^3^2` and `PRINT -2^2` | 512 and -4 | 64, 4 | OP_PRIORITY |
| 29 | `PRINT 3=<4` | ERROR 1 | 1 | EV_RELOP |
| 30 | `VAL "--5"` and `VAL "- 5"` | 5 and -5 | 0 or error | FN_VAL 4E1C |
| 31 | `CHR$ 256` | ERROR 9 | ERROR 3 | FN_CHRS 4D73 |
| 32 | `HEX -1` and `HEX 1E10` | FFFFFFFFFF and ERROR 2 | — | FN_HEX 52AD |
| 33 | `PRINT &1234567890` and `PRINT &12345678901` | 7.818749352E10 and ERROR 1 | — | EV_HEXCONST |
| 34 | `FACT 69` and `FACT 70` | 1.711224524E98 and ERROR 2 | — | FN_FACT 5330 |
| 35 | DEG: `SIN 9999999999`, `SIN 1E10` | -0.9876883406, ERROR 2 | — | trig 5641 |
| 36 | `TAN 90`, `TAN -270` | ERROR 2 | a value | TAN_DEG |
| 37 | `DMS 0.9999999999` | .5959999999 | .596 | DEG_TO_DMS 55EC |
| 38 | `DEG 10.7` (70 minutes accepted) | 11.16666667 | an error | DMS_TO_DEG 560E |
| 39 | `EXP 230.2585092`, `EXP 230.2585093` | about 9.999999006E99, ERROR 2 | — | FN_EXP 5715 |
| 40 | `TEN -99.99999999` | 0 | 1.0E-100 | FN_TEN 5719 |
| 41 | `USING "###"`, `A=MDF 2.7`, `USING`, `PRINT A` | 2.7 (no rounding without a point) | 3 | FN_MDF 5060 |
| 42 | `USING "##.##"`, `A=MDF 1E-11` | ERROR 2 | A = 0 | FN_MDF |
| 43 | `DIM B(20):B(10)=7:PRINT B(HEX 10)` | an error (array letter lost) | 0 (B(16), the correct result) | 5EB4 |
| 44 | `PEEK &4000`, `PEEK &4001`, `PEEK &4002` | 121, 84, 102 | other values | FN_PEEK 5141 |
| 45 | after switching OFF and ON: `RND .5` | 0.178029288 (seed from 180/π) | another value | B0A 4140, FN_RND |
| 46 | SML on; PRO: `10 A$=INKEY$:IF A$="" THEN 10` / `20 PRINT ASC A$`, press `a` | 65 | 97 | FN_INKEY 5FFF |
| 47 | `AB$="X"`, `PEEK &FF30`; `A$="X"`, `PEEK &FF30`; `A=1`, `PEEK &FF30` | 16; 0; 136 | — | FF30 |

### Strings that cross a page

PRO: `10 CLEAR:DIM A$(19)*24` / `20 FOR I=0 TO 19:A$(I)="ABCDEFGHIJKLMNOPQRSTUVWX":NEXT I` /
`30 FOR I=0 TO 19:PRINT A$(I):NEXT I`, RUN. Prediction: exactly one element, the one that crosses a 256-byte page, prints
cut off. If all 20 print in full, run it again with `*23` (the boundary may have fallen between two elements). All full in
both runs refutes it [ROM:pc1403/extrom08.bin@6B0B] [ROM:pc1403/extrom09.bin@52B2].

## PC-1403 / PC-1403H: matrices, PASS, CAL mode

All confirmed in Calc-U-1403 on 2026-12-13 [EMU:c1403-matrix].

| Input | Expected |
|---|---|
| `DIM X(0,0)`, `X(0,0)=1`, `X=10`, `CALL &1F60`, `X(0,0)` | 9 (n − X) |
| `DIM X(1,1)`, elements 1, 2, 3, 4, `CALL &1F74`, `X`, `E` | −2 and 0 (determinant) |
| `DIM X(1,2)`, then the matrix screen in CAL mode | X( 2, 3): the first subscript is the row |
| `DIM B(1,2)`, PEEK the entry | the bytes after the length are 02 01 08 |
| after `NEW`: `PASS "X"` | ERROR 1 |
| CAL: 3 × 4 = = ; 10 − 3 = = ; 2 + 3 × + 4 = | 36; 4; 9 |
| CAL: 50 × 20 % ; 2 + 3 % | 10; 166.6666667 |
| CAL: 10 SHIFT →DEC; 255 →HEX; 1E10 →HEX | 16; FF. with HEX shown; error |
| CAL: the 16th `(` | error |
| **Last, risky:** a program in memory, `PASS "AB";`, then `PASS "AB"` | ERROR 9. The program stays locked: only a memory reset (MEMORY ALL CLEAR) ends it, so save everything first |

## PC-1401 / PC-1402

Run in Calc-U-1403 on 2026-12-12, with the results given here.

| Input | Expected | Address |
|---|---|---|
| `A$="ABC"`, `B$="XY"`, `A$+STR$ LEN B$` | `2BCX` | 8774 |
| DEGREE: `POL(1,1E-6)`, then `Z` | 0 | 96F7 |
| CAL: 2 y^x 3 +/- =, then 8 SHIFT cube root | E | 97ED |
| `10 DIM B(1)` `20 B(1)=5` `30 DIM A$(3)*B(1)` `40 A$(3)="X"` | ERROR 3 IN 40 | BD6F |
| `10 READ A` `20 PRINT A` `30 "X"` `40 DATA 5` | ERROR 5 IN 10 | C184 |
| `PRINT "ABCDEFGHIJKLM",5` | the string cut to 8 characters | CA1D |
| RUN mode, a result, 79 characters typed, ↑ | the answer in the middle of the text | B4E2 |
| `CSAVE M "AB";2^14+0,&4010`, then `CLOAD M "AB"` | not found | 9D9A |
| CLOAD of a program of 120 bytes with block sum FF | waits until BRK | 9E0C |
| LLIST of 39 lines, BRK held | printing stops, the prompt comes about 2 s later | C58E |
| `HSN 0.0009` | as on the PC-1403H, 9.000001041E-04 (not tried in Calc-U) | 986D |

## PC-1421

No machine at hand; results of Calc-U on 2026-12-12 are in [PC-140x-ROM-Defects.md](PC-140x-ROM-Defects.md), column *Seen*. Tried
nowhere yet: IRR with all flows after CF0 empty (983B, 9A4F); the fault at 4690 b4 after CLOAD (B455); `A(*)` on tape after
ERASE (A133).
