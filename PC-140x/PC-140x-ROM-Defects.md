# PC-140x ROM defects

Summary: Bugs in the ROMs of the PC-1401/1402, PC-1403/1403H and PC-1421: trigger, effect, address, and how each was confirmed.
Scope: PC-1401, PC-1402 (the same two ROMs), PC-1403, PC-1403H (the same five), PC-1421
Sources: ROM:pc1401/*, ROM:pc1403/*, ROM:pc1421/*, EMU (as marked), HW (as marked)
Status: ROM-verified; column *Seen* says what was also observed

The bugs were found by reading the code. *Seen*: **HW** = on a real machine, **EMU** = in Calc-U-1403 (December 2026), which
runs the original ROM, **code** = read only. `?` = probable. The tests still to be run on real machines are in
[PC-140x-ROM-Hardware-Tests.md](PC-140x-ROM-Hardware-Tests.md). Addresses of the PC-1403 are `bank:address`, IN = internal ROM;
the others are in the BASIC ROM at 8000–FFFF. The PC-1460 has most of the PC-1403's and some of its own:
[../PC-14x5-1475/PC-1460-ROM.md](../PC-14x5-1475/PC-1460-ROM.md#defects).

## Calculation and functions

| Machines | Trigger | Effect | Address | Seen |
|---|---|---|---|---|
| PC-1403 | HSN, AHS with a magnitude below 1E-3 | the series divides by 7 where 6 is needed (`ORIM 60` turns the 3 into 7): off by x³/42. `HSN 0.0009` = 9.000001041E-04, correct 9.000001215E-04 | 08:5546; PC-1401 986D the same [ROM:pc1403/extrom08.bin@5546] [ROM:pc1401/bas-1401.rom@986D] | HW (PC-1403H) [HW:2026-12-01 PC-1403H] |
| PC-1401, PC-1421 | `A$+STR$ LEN B$` with `A$="ABC"`, `B$="XY"` | `2BCX` instead of `ABC2`. LEN marks the whole string buffer as free, and the next string overwrites the one in front. So also `"N="+STR$ LEN A$` = `3=A`, `A$+CHR$ (64+LEN B$)` = `BBCX`, `LEFT$(A$,LEN A$-LEN B$)` = `X`; one LEN as the count of LEFT$ is right | 8774, PC-1421 87C4 [ROM:pc1401/bas-1401.rom@8774] [ROM:pc1421/bas-1421.rom@87C4] | EMU; the PC-1403 is right |
| PC-1401, PC-1403, PC-1421 | the same strings: `A$+STR$ (B$="XY")` | `ABCX` instead of `ABC1`; `"A"+STR$ ("B"="C")` = `AB`. A comparison of strings leaves its operands in the string buffer, and the next string is put behind them | 843B; IN:10C9; PC-1421 848A [ROM:pc1401/bas-1401.rom@843B] [ROM:pc1403/introm.bin@10C9] [ROM:pc1421/bas-1421.rom@848A] | EMU |
| PC-1401, PC-1403, PC-1421 | DMS in a longer expression: `DMS 0+2/3` | 6.666666666E-01 instead of ...667E-01: DMS lets the end result of the whole expression be cut instead of rounded. PC-1401 and PC-1421: after `DMS 1+1/0` (ERROR 2) the next `2/3` is cut, too (PC-1403H, PC-1360: not). PC-1350, PC-1360, PC-1450: same | 9901; 08:55EC; PC-1421 AEC2 [ROM:pc1401/bas-1401.rom@9901] [ROM:pc1403/extrom08.bin@55EC] [ROM:pc1421/bas-1421.rom@AEC2] | EMU |
| PC-1401, PC-1403, PC-1421 | `HCS x`, `HSN x` with x below about -227.95, such as `HCS -229` | ERROR 2 instead of 1.420385925E 99; `HCS 229` is right: e^x becomes 0 and 1/e^x fails. PC-1450: same | 987E; 08:5573; PC-1421 AE3F [ROM:pc1401/bas-1401.rom@987E] [ROM:pc1403/extrom08.bin@5573] [ROM:pc1421/bas-1421.rom@AE3F] | EMU |
| PC-1401, PC-1403, PC-1421 | `RND n` when the random number lies within 5E-11 of 1 | n + 1: `RND 6` = 7. INT rounds to 10 digits first | 9447; 08:50F5; PC-1421 AA07 [ROM:pc1401/bas-1401.rom@9447] [ROM:pc1403/extrom08.bin@50F5] [ROM:pc1421/bas-1421.rom@AA07] | EMU (random number 0.217391304347 poked) |
| PC-1401, PC-1403, PC-1421 | odd root with the exponent in a variable: `A=1/7`, then `(-128)^A` | ERROR 2; `(-128)^(1/7)` = -2 is right, and so are 1/5 and 1/9 in a variable (tried with base -1 on the PC-1401 and PC-1403H). The variable keeps 10 digits, and 1/x is then not near enough to 7. PC-1360: same [EMU]; PC-1475: 1/7 and 1/9 | 978D; 08:548A; PC-1421 AD53 [ROM:pc1401/bas-1401.rom@978D] [ROM:pc1403/extrom08.bin@548A] [ROM:pc1421/bas-1421.rom@AD53] | EMU |
| PC-1401, PC-1421 | an operator when 16 are waiting: `1+` and 15 parentheses around `1+2` | ERROR 1 instead of ERROR 5: the operator is lost | IN:11D0; PC-1421 11BD [ROM:pc1401/cpu-1401.rom@11D0] [ROM:pc1421/cpu-1421.rom@11BD] | EMU; the PC-1403 gives ERROR 5 |
| PC-1421 | `A=2/3`, then `IF A=2/3`; `D=SQR 2`, then `IF D=SQR 2` | false: the calculated side keeps more digits than the variable, and the comparison tests the difference for exactly 0. Two stored values compare correctly | 8686 [ROM:pc1421/bas-1421.rom@8686] | EMU; the PC-1401 and PC-1403 give true |
| PC-1421 | whole powers and roots: `3^2`, `4^2`, `125 ROT 3`, `CUR 343` | slightly too small, though the display shows 9, 16, 5, 7: `3^2-9` = -9.E-11. So `IF 3^2=9` is false, `B(3^2)` is `B(8)`, `B(125 ROT 3)` is `B(4)`. 305 of the whole powers of 2–99 (exponents 2–6, below 1E9) compare unequal to the product; `INT (X^Y+.5)` is right for all of them. FN_POWER rounds its result with SNAP_X_12 only if digits 9–10 are 99 and digits 11–12 are 95 or more; `3^2` ends in 99 91, `4^2` in 99 94. CUR not traced | ADAB, CPU ROM 1C29 [ROM:pc1421/bas-1421.rom@ADAB] [ROM:pc1421/cpu-1421.rom@1C29] | EMU; the PC-1401 and PC-1403 give 9 |
| PC-1401 | `INT (14^6)`; `A=14^6`, then `IF A=7529536` | 7529535; false. Only 1 of the same powers compares unequal to the product. `INT (14^6+.5)` is right | not traced | EMU; the PC-1403 and PC-1421 give 7529536 |
| PC-1401 | DEGREE, `POL(1,1E-6)` or 1E-5 | angle Z = 0 instead of 5.7E-05 | 96F7 [ROM:pc1401/bas-1401.rom@96F7] | EMU; the PC-1403 is right |
| PC-1421 | the same | 1E-6: Z = 0; 1E-5: 5.124690313E-04 instead of 5.729577951E-04 | ACBB [ROM:pc1421/bas-1421.rom@ACBB] | EMU |
| PC-1401 | CAL mode: 2 y^x 3 +/- =, then 8 SHIFT cube root | E; C-CE before the 8 avoids it. Not on the PC-1421, whose CAL mode has no cube root | 97ED [ROM:pc1401/bas-1401.rom@97ED] | EMU; the PC-1403 gives 2 |
| PC-1403 | number with two points or repeated E: `1.2.3`, `1E-100` | read as 1.23 and 1; further E's and a second `-` in the exponent are skipped | IN:0C49 [ROM:pc1403/introm.bin@0C49] | EMU (PC-1403H) |
| PC-1403 | one subscript in HEX form: `B(HEX 10)` | the letter of the array is lost: ERROR 3 | 08:5EB4 [ROM:pc1403/extrom08.bin@5EB4] | EMU (PC-1403H) |
| PC-1403 | multiplication M:N × BA with a product of 8000 or more | false overflow; the array code never gets there, the matrix code copies the fault harmlessly | IN:17D8 [ROM:pc1403/introm.bin@17D8] | code |
| PC-1403, PC-1475 | determinant that reaches 1E100 only by the last rounding: `DIM X(1,1)`, `X=0`, `X(0,0)=1.250000002E49`, `X(1,1)=7.999999987E50`, `CALL &1F74` | `E` = 0 and `X` unchanged instead of `E` = 4: E is written before the rounding. With ...E51 E is 4 | 0B:5D74 [ROM:pc1403/extrom0b.bin@5D74] | EMU (PC-1403H) |
| PC-1421 | `USING "####"`, then `MDF 1.6*10`; `USING "###.##"`, then `MDF 1E-11` | 16, with mask `"####."` 20; ERROR 2 | A4D1 [ROM:pc1421/bas-1421.rom@A4D1] | EMU |

## BASIC statements and the line editor

| Machines | Trigger | Effect | Address | Seen |
|---|---|---|---|---|
| PC-1401, PC-1403, PC-1421 | an array in the length of a DIM: `DIM A$(3)*B(1)` | the string array gets wrong bounds: ERROR 3 on a valid element | BD6F; 0B:799F [ROM:pc1401/bas-1401.rom@BD6F] [ROM:pc1403/extrom0b.bin@799F] | EMU (1401, 1403H) |
| PC-1401, PC-1403, PC-1421 | `A(1,2)=5` with A not dimensioned | no error, stores into A(2) | 1A64; IN:19E2; PC-1421 1B1F [ROM:pc1401/cpu-1401.rom@1A64] [ROM:pc1403/introm.bin@19E2] [ROM:pc1421/cpu-1421.rom@1B1F] | EMU |
| PC-1401, PC-1403, PC-1421 | `CLEAR`, then `DIM B(A(1))` | ERROR 3; right once A(1) has been used | not traced | EMU |
| PC-1401, PC-1403, PC-1421 | `A(30)=1`, `AB=1`, `A(40)=1` | ERROR 3: the extension A(27)… grows only while it is the first variable | not traced | EMU |
| PC-1403 | `10 AB$="ABCDEFGHIJKLM"`, `20 PRINT USING "&&&&&&&&&&&&";AB$,"X"` | the X is missing: the blanks behind a string cut to its column are counted from the uncut length and run to column 79. Also `PRINT USING "&&";1,"ABCDEFGHIJKLMNOPQRST"`. Same code in the PC-1460 and PC-1425; PC-1450 the same with a cut to 8 | 09:5074 [ROM:pc1403/extrom09.bin@5074] | EMU (PC-1403H) |
| PC-1403 | `PRINT USING B$(0);A$(0)` with 30 katakana (`CHR$ 177`) and 60 times `&` | the padding counts characters, a katakana takes two bytes: blanks over FF00–FF09, the program is lost. Same code in the PC-1460, PC-1425 and PC-1450 | 09:5083 [ROM:pc1403/extrom09.bin@5083] | EMU (PC-1403H); not with 20 characters |
| PC-1401, PC-1421 | READ in a program in which a line that is only a label stands before the DATA | ERROR 5, or the next DATA line is read | C184 [ROM:pc1401/bas-1401.rom@C184] | EMU; the PC-1403 is right |
| PC-1401, PC-1421 | `10 PRINT "ABC";USING LEFT$ ("###"+STR$ 5,3);1` | `  1`, the ABC is lost: STR$ in a computed format spoils the column of the PRINT line | C6B0, PC-1421 DF0B [ROM:pc1401/bas-1401.rom@C6B0] [ROM:pc1421/bas-1421.rom@DF0B] | EMU; the PC-1403H is right |
| PC-1401, PC-1421 | `PRINT "13 characters",5` | the string is cut to 8 characters; 12 are shown whole | CA1D [ROM:pc1401/bas-1401.rom@CA1D] | EMU; the PC-1403 shows 12 |
| PC-1401, PC-1421 | a result shown, 79 characters typed, then ↑ (last answer) | the answer lands inside the typed text and overwrites the CR at 47FF | B4E2 [ROM:pc1401/bas-1401.rom@B4E2] | EMU (1401) |
| PC-1403 | DELETE when the bytes after the range (FF mark included) are a multiple of 256 | 256 bytes too many are moved, the program end FF03 is 256 too high | 08:78C0 [ROM:pc1403/extrom08.bin@78C0] | EMU (PC-1403H) |
| PC-1403 | RENUM with a target that has leading zeros (`GOTO 020`) | wrong line length; the program is damaged | 08:7D6D [ROM:pc1403/extrom08.bin@7D6D] | code |
| PC-1403 | RENUM of a program with `THEN LOAD` | ERROR 9 | 08:7CF5 [ROM:pc1403/extrom08.bin@7CF5] | EMU (PC-1403H) |
| PC-1403 | `GOTO 0+20`, `GOTO 70000-60000` | ERROR 4: the literal is rejected before the operator after it is seen | 08:735B [ROM:pc1403/extrom08.bin@735B] | EMU (PC-1403H, `0+20`) |
| PC-1403 | PRINT of a string that crosses a 256-byte page | shown cut off: the text expander stops at any page crossing | 08:6B0B, 09:52B2 [ROM:pc1403/extrom08.bin@6B0B] [ROM:pc1403/extrom09.bin@52B2] | code |
| PC-1421 | `AB$="X"`, `DIM AB$(2)`, `ERASE AB$` | the simple variable is emptied, the array stays. Number arrays are right | A3AB [ROM:pc1421/bas-1421.rom@A3AB] | EMU |
| PC-1421 | `ERASE` of an array created before the extension A(27)… | the pointer 46BE keeps its old value; `A(*)` on tape then uses a wrong address (that part: code) | A133 [ROM:pc1421/bas-1421.rom@A133] | EMU |
| PC-1421 | cash flows exist, a new program line forces the variables out, then `CFI(1)=77` | the value goes into the fixed variable Z: 4690 b4 is not cleared. CLEAR and RUN end it. The same after a CLOAD that forces the variables out (B455) | D277 [ROM:pc1421/bas-1421.rom@D277] | EMU |
| PC-1421 | `FOR CFI(2)=…` with `COMP NPV` or `COMP IRR` in the loop | ERROR 5 at NEXT | D637 [ROM:pc1421/bas-1421.rom@D637] | EMU |
| PC-1421 | `INPUT NI(n)` answered out of range (ERROR 3), then a cursor key and a letter | the letter is stored at 4708, outside the input buffer | C9FB [ROM:pc1421/bas-1421.rom@C9FB] | EMU |
| PC-1421 | `BGNON`, then a program started by a DEF key | BGN is switched off | EDA2 [ROM:pc1421/bas-1421.rom@EDA2] | EMU |

## Financial functions of the PC-1421 (CAL mode)

| Trigger | Effect | Address | Seen |
|---|---|---|---|
| after AMRT showed the balance: CST, then a digit | the PRO mark lights, key 1 gives 5 | 8A4B [ROM:pc1421/bas-1421.rom@8A4B] | EMU |
| 100 CST, CAL, SHIFT CA, CAL, CAL, SHIFT CA, RCL CST | 100: CA did not clear it; directly after 100 CST it does | 8CC4 [ROM:pc1421/bas-1421.rom@8CC4] | EMU |
| ACC again with only P2 changed (1 P1/P2, 3 P1/P2, ACC, ACC, 2 P1/P2, ACC) | runs on and on; BRK ends it | 91CC [ROM:pc1421/bas-1421.rom@91CC] | EMU (busy after 60 s) |
| `5 + RM`, SHIFT IRR, = | the value shown before IRR replaces the pending 5 | 9258 [ROM:pc1421/bas-1421.rom@9258] | EMU |
| 5 n, −100 PV, 5 PMT, 0 FV, COMP i | E: rates far below zero are not found (here −33.528 %); with 15 PMT it finds −8.88 % | 97A6, 97B8 [ROM:pc1421/bas-1421.rom@97A6] | EMU |
| IRR when all flows after CF0 are zero | CF0 is not loaded, flow 1 is taken for it | 983B, 9A4F [ROM:pc1421/bas-1421.rom@983B] | code |
| `1.011985 DAYS I 3.011985` ended by + instead of = | 59 instead of 60: the operator typed last picks the day count; DAYS II ended by SHIFT 0 gives 60 instead of 59 | A6EB [ROM:pc1421/bas-1421.rom@A6EB] | EMU |

## Tape

| Machines | Trigger | Effect | Address | Seen |
|---|---|---|---|---|
| PC-1401, PC-1403, PC-1421 | CSAVE M with a calculated address: `CSAVE M "AB";2^14+0,&4010` | `CLOAD M` does not find the file, with or without a name: the F5 marker of the name is lost. `+SIN 0` and `+LOG 1` the same, `+SQR 0` and plain numbers not | 9D9A, B384; 0A:574C [ROM:pc1401/bas-1401.rom@9D9A] [ROM:pc1403/extrom0a.bin@574C] [ROM:pc1421/bas-1421.rom@B384] | EMU |
| PC-1401, PC-1403, PC-1421 | PRINT # or INPUT # with a name and a calculated index: `PRINT #"AB";A(2^1)`, `INPUT #"AB";A(2^1)` | the name is lost: the file gets a broken name block, INPUT # looks for a wrong name. ^, LOG, SIN … work in the registers that hold it; `A(2)` is right. PC-1260, PC-1350, PC-1360, PC-1425, PC-1450, PC-1460, PC-1475, PC-2500: same code | A378, A502; 0A:6191, 0A:5EA6; PC-1421 B961, BAF7 [ROM:pc1401/bas-1401.rom@A378] [ROM:pc1403/extrom0a.bin@6191] [ROM:pc1421/bas-1421.rom@B961] | EMU (name bytes read in RAM; PC-1421 only PRINT #) |
| PC-1401, PC-1403, PC-1421 | CLOAD of a program of exactly 120 bytes whose block sum is FF | waits until BRK, the program is lost; `CLOAD?` gives ERROR 8 | 9E0C, B3F6 [ROM:pc1401/bas-1401.rom@9E0C] [ROM:pc1421/bas-1421.rom@B3F6] | EMU |
| PC-1401 | CLOAD whose end mark falls exactly on the lowest variable | the variables stay and the first one loses its name byte. One byte either way is correct | A094 [ROM:pc1401/bas-1401.rom@A094] | EMU; the PC-1403 drops the variables |
| PC-1401, PC-1421 | `INPUT# "D";Z*` creating A(27)… with 112–118 bytes free where 119 are needed | no ERROR 6; the header overwrites the end mark and up to 6 bytes of the program | A6BA, BCBC [ROM:pc1401/bas-1401.rom@A6BA] [ROM:pc1421/bas-1421.rom@BCBC] | EMU; the PC-1403 gives ERROR 6 |
| PC-1401, PC-1403 | `INPUT# "D";Z*` with more items on the tape than room, BRK while they load | item data becomes the first variable entry; other arrays are lost | A71A; 0A:60D0 [ROM:pc1401/bas-1401.rom@A71A] [ROM:pc1403/extrom0a.bin@60D0] | EMU |
| PC-1401 | CLOAD of an old-series program (ID 20) while arrays exist | the program grows into the variables | D098 [ROM:pc1401/bas-1401.rom@D098] | EMU; the PC-1403 drops the variables |
| PC-1401, PC-1403, PC-1421 | `PRINT# "D";A(I)` | ERROR 3; a plain number as the index is right, as is `A(2+3)` on the PC-1403H | 0A:62B2 [ROM:pc1403/extrom0a.bin@62B2] | EMU |
| all | CLOAD of a file with a password | the checksum of the password block is read, never compared | 9E44; 0A:5841 [ROM:pc1401/bas-1401.rom@9E44] [ROM:pc1403/extrom0a.bin@5841] | code |
| PC-1401, PC-1403 | a PC-1211 file | stops with the number of an earlier error | A606; 0A:5FAB [ROM:pc1401/bas-1401.rom@A606] [ROM:pc1403/extrom0a.bin@5FAB] | code |

The PC-1421 contains the same code for CLOAD, INPUT#, DIM, READ, PRINT and the last answer; READ, PRINT and the 120-byte
CLOAD were repeated there, the others not.

## Printer, serial port, disk

| Machines | Trigger | Effect | Address | Seen |
|---|---|---|---|---|
| PC-1401, PC-1421 | BRK during LLIST | printing stops, but the loop runs over the remaining lines: the prompt comes about 2 s late | C58E, DDE9 [ROM:pc1401/bas-1401.rom@C58E] [ROM:pc1421/bas-1421.rom@DDE9] | EMU |
| PC-1403 | CE-126P stops answering while a byte is sent | waits without time-out and without BRK | 09:4A34 [ROM:pc1403/extrom09.bin@4A34] | code |
| PC-1403 | the general device select (codes 00, 10) fails | no error: FF12 b0 is set first, so the ERROR 8 exit at 6377 is never reached. The printer's select does report ERROR 8 (09:4AE0) | 0A:6377 [ROM:pc1403/extrom0a.bin@6377] [ROM:pc1403/extrom09.bin@4AE0] | code |
| PC-1403 | LPRINT with `&` padding to a serial printer, line limit 5F | blanks run into FF00–FF0E; the padding is computed from the length before the text was cut | 09:5081, 09:5074 [ROM:pc1403/extrom09.bin@5081] | code |
| PC-1403 | LOAD of an ASCII file that starts with CR or 1A | waits for the end of a frame that never comes | 0A:6F34 [ROM:pc1403/extrom0a.bin@6F34] | code |
| PC-1403 | CHAIN of a disk program after the old one has executed READ | FF12 b1 is set where the tape CHAIN sets FF13 b1 (the search for DATA), so the first READ may not search: ERROR 1 unless RESTORE came first | 0A:70BC; tape 0A:59FA [ROM:pc1403/extrom0a.bin@70BC] [ROM:pc1403/extrom0a.bin@59FA] | code |
| PC-1403 | SAVE: the drive does not answer the second select | the carry is not tested, the data goes out anyway | 0A:76E9 [ROM:pc1403/extrom0a.bin@76E9] | code |

## System

| Machines | Trigger | Effect | Address | Seen |
|---|---|---|---|---|
| PC-1403 | more than 7 nested far calls | an 8th frame ends on the flag byte FF8B, a 9th overwrites the jump at FF8C; nothing checks the depth | IN:1D84 [ROM:pc1403/introm.bin@1D84] | code |
| PC-1401 | cold start | 3FE1–3FFF (or 3FF9–3FFF) and 47F9–47FF are not cleared | 8A3F, 8A6E [ROM:pc1401/bas-1401.rom@8A3F] | code |

## Suspected and refuted

- A string result that crosses a page in LPRINT (PC-1401 CEC4, PC-1421 E78B) or in a comparison (PC-1403): every string
  result lies in the string buffer (4760–47AF, FE60–FEAF), which crosses none [ROM:pc1401/bas-1401.rom@CEC4]. LPRINT tested
  in Calc-U with up to 80 characters.
- The text comparison at 09:4651 of the PC-1403: `DY` loads DP, so it is right [ROM:pc1403/extrom09.bin@4651].

## Odd, but not wrong

- PC-1421, DAYS II counts 365.25 days a year (2.281900 to 3.011900 gives 2); days are not checked against the month
  [ROM:pc1421/bas-1421.rom@A6EB].
- PC-1421: `1-.9999999999` gives 1E-10 and `1/3*3-1` gives -1E-11; the PC-1401 rounds both to 0
  [ROM:pc1421/cpu-1421.rom@0731].
- PC-1421, RUN mode: results follow the last USING mask (`USING "###.##"`: 10/3 = 3.33, 12345 = ERROR 7).
- PC-1401: `INPUT# "D";A(27)*` without an existing extension is ERROR 3; start at `Z*` or lower. The PC-1403H creates it.
