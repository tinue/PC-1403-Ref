# Writing BASIC for the PC-1401/1402/1403(H): a self-contained guide

Summary: How to write BASIC for the PC-1401/1402/1403(H): dialect, limits, errors, pitfalls (self-contained prompt document).
Scope: BASIC of the PC-1401 (old and new ROM), PC-1402, EL-5500II, PC-1403, PC-1403H, EL-5500III. The PC-1421 (= EL-5510) shares the dialect but adds financial functions that are not covered here. This page is meant to be pasted into an AI chat on its own; it repeats what it needs from the other PC-140x pages.
Sources: OM-1401-EN, OM-1403-EN, EL-5500II-PC-1401-INSTRUCTION-MANUAL-EN-OCR, EL-5500III-OPERATION-MANUAL-EN, FISCHEL-1401-SH, SCHULZE-1403-SPB, LAUE-1403-SH, PC14XX-INTERNALS, CT-1987-10, ROM:pc1401/bas-1401.rom, ROM:pc1401/cpu-1401.rom, ROM:pc1403/introm.bin, ROM:pc1403/extrom08.bin, ROM:pc1403/extrom09.bin
Status: cited (keyword sets ROM-verified against the keyword tables; the PC-1403 disk words ROM-verified; the PC-1403 abbreviation rule ROM- and emulator-verified; how the PC-1403 stores a typed line emulator-verified; behaviour from the operation manuals and period books, not run on a machine; the PC-1403 corrections cited `ROM:pc1403/extrom08.bin` are read from the reviewed bank-08 disassembly and not yet tested on hardware).

PDF page numbers are cited. The PC-1401 manual's printed page = PDF − 4, the PC-1403 manual's printed page = PDF − 6
(both read off the page footers, e.g. [S:OM-1401-EN p.180] [S:OM-1403-EN p.199]).

## The machines in ten lines

| Item | PC-1401 / EL-5500II | PC-1402 | PC-1403 / EL-5500III | PC-1403H | Source |
|---|---|---|---|---|---|
| Display | 16 characters, 5×7 dots, one line | = 1401 | 24 characters | = 1403 | [S:OM-1401-EN p.196] [S:OM-1403-EN p.217] |
| MEM after reset (program/data area) | 3534 bytes | 9678 bytes | 6878 bytes | 31454 bytes (reported for a PC-1403 rebuilt with 32 KB) | [S:OM-1401-EN p.166] [S:OM-1403-EN p.217] [S:CT-1987-10 p.1] |
| Fixed variables A–Z / A$–Z$ | 208 bytes, outside the program area | same | same | same | [S:OM-1401-EN p.196] [S:OM-1403-EN p.217] |
| Numeric precision | 10-digit mantissa + 2-digit exponent | same | same | same | [S:OM-1401-EN p.196] [S:OM-1403-EN p.217] |
| Number range | ±1E−99 … ±9.999999999E99, and 0 | same | same | same | [S:OM-1401-EN p.75] [S:OM-1403-EN p.84] |
| Stacks | GOSUB 10, FOR–NEXT 5, function 16, data 8 | same | same | same | [S:OM-1401-EN p.196] [S:OM-1403-EN p.217] |
| Line numbers | 1–65279 | same | same | same | [S:OM-1401-EN p.89] [S:OM-1401-EN p.181] |
| Input line | 79 keystrokes (the 80th is refused) | same | 80 characters including ENTER; a stored line may not exceed 79 bytes (RENUM error 3) | same | [S:OM-1401-EN p.66] [S:OM-1403-EN p.72] [S:OM-1403-EN p.201] |
| Modes | CAL, RUN, PRO only (no RESERVE mode, no RSV key) | same | same + MATRIX sub-mode of CAL | same | [S:OM-1401-EN p.13] [S:OM-1403-EN p.50] |
| BASIC keywords | 90 (new ROM) | = 1401 | 97 + a second table of `EF`-prefixed words | = 1403 | [ROM:pc1401/bas-1401.rom@AA91] [ROM:pc1403/extrom08.bin@446E] [ROM:pc1403/extrom08.bin@485A] |

The PC-1401 exists with two ROMs. The old one spells two keywords `DEC` and `FAC`; the new one `DECI` and `FACT`
[S:FISCHEL-1401-SH p.70-71]. The dumped (new) ROM's table contains `DECI` and `FACT` [ROM:pc1401/bas-1401.rom@AB41]
[ROM:pc1401/bas-1401.rom@AB66]. Write `FACT` and avoid `DECI`/`HEX` if the program must run on both.

## Program structure

| Rule | Source |
|---|---|
| Every program line starts with a line number 1–65279; several statements on one line are separated by `:` | [S:OM-1401-EN p.89] [S:OM-1403-EN p.104] |
| Lines are executed in line-number order; entering a line with an existing number replaces the old line (also across "different" programs in memory) | [S:OM-1401-EN p.89] |
| Several programs may live in memory; end each with `END` so execution does not run into the next | [S:OM-1401-EN p.130] |
| A label is a one-character string at the start of a line: `10 "A": PRINT "FIRST"`. `DEF` + that key starts the program there (like `GOTO`, variables kept). Allowed label keys: A S D F G H J K L, the key after L (printed `=`?, unverified), Z X C V B N M and SPC. The PC-1403 ROM takes exactly these letters, SPC and `,` (whether `,` is the key after L is unverified) | [S:OM-1401-EN p.98] [S:OM-1403-EN p.107] [ROM:pc1403/extrom08.bin@6384] [ROM:pc1403/extrom08.bin@4342] |
| Labels also work as jump targets: `GOSUB "DEC"` jumps to the line beginning `"DEC":` (longer label strings are used this way in Laue's listings) | [S:LAUE-1403-SH p.9] |
| `AREAD v` on the first line after a label takes the value typed before `DEF`+key (no quotes needed for strings); elsewhere it is ignored. After a PRINT it reads the displayed value | [S:OM-1401-EN p.122-123] |
| `REM` ends the line: everything after it is a comment | [S:OM-1401-EN p.157] |
| `RUN` clears all variables except A–Z, resets WAIT, USING, PRINT=LPRINT and the DATA pointer. `GOTO n` (as a command) and `DEF`+key start without clearing any of these. All three clear the FOR and GOSUB stacks | [S:OM-1401-EN p.116] [S:OM-1401-EN p.121] |
| `NEW` (PRO mode only; ERROR 9 in RUN mode) clears programs and data | [S:OM-1401-EN p.119] |

Commands that work only from the keyboard: `CONT`, `LIST`, `LLIST`, `NEW`, `RUN`, `PASS`, `CLOAD`, `CLOAD?`, (`CSAVE`, `MERGE`,
`RENUM`, `DELETE` on the PC-1403) [S:OM-1401-EN p.109] [S:OM-1403-EN p.118].

PC-1401: `PRINT` and `LPRINT` typed as a direct command give ERROR 1, with or without a printer; `CSAVE`, `LLIST`,
`WAIT n` and `BEEP n` typed directly run (the ROM in the emulator) [EMU:c1401-printer].
PC-1403: `PRINT` typed as a direct command in RUN mode gives ERROR 1 as well; it works in a program line
(`LPRINT` works directly) [HW:2026-12-08 maintainer's PC-1403H].

PC-1403: each keyword record carries a "direct" and a "program" permission bit, tested before the handler runs
(else ERROR 1) [ROM:pc1403/extrom08.bin@66D3] [ROM:pc1403/extrom08.bin@67BE]:

| Permission | Keywords |
|---|---|
| Direct command only | `RUN`, `CONT`, `PASS`, `LIST`, `LLIST`, `CLOAD`, `MERGE`, and every `EF` statement (`DELETE`, `RENUM`, `COPY`, `INIT`, `KILL`, `NAME`, `SET`, `FILES`, `LFILES`) |
| Program only | `ON`, `IF`, `FOR`, `LET`, `REM`, `END`, `NEXT`, `STOP`, `READ`, `DATA`, `PAUSE`, `GOSUB`, `AREAD`, `RETURN`, `RESTORE`, `CHAIN` |

An expression alone as a program statement (`10 A`) is ERROR 9; typed directly it is a calculation and shows the
value [ROM:pc1403/extrom08.bin@68A3] [ROM:pc1403/extrom08.bin@68AA].

**A command typed without a line number is one statement only.** Joining statements with `:` in RUN mode
(`POKE &FF01,&30,&E8: NEW`) gives ERROR 1 on every Sharp pocket computer checked so far [HW:2026-11-30 maintainer's SC61860 machines].
Type each statement on its own line. `:` joins statements only inside a numbered program line, and this example
cannot be one either, because `NEW` is keyboard-only.

## Variables

| Kind | Name | Holds | Storage | Source |
|---|---|---|---|---|
| Fixed numeric | `A`–`Z` | one number | 8 bytes each in the fixed area; never freed | [S:OM-1401-EN p.76] |
| Fixed string | `A$`–`Z$` | **max 7 characters**; longer values are cut off at the end | **the same 8 bytes as `A`–`Z`**: `A` and `A$` are one cell | [S:OM-1401-EN p.76-77] [S:OM-1401-EN p.94] [S:FISCHEL-1401-SH p.19] |
| Fixed as array | `A(1)`–`A(26)`, `A$(1)`–`A$(26)` | `A(1)` = `A`, `A(2)` = `B` … `A(26)` = `Z` | the fixed cells | [S:OM-1401-EN p.81] |
| Extended fixed array | `A(27)` … | created on first use | 7-byte header + 8 bytes per element in the program/data area (PC-1403 manual) | [S:OM-1401-EN p.81] [S:OM-1403-EN p.91] |
| Simple ("two-letter") | `AB`, `C1`, `XY$` … | number, or string of **max 16 characters** | 7 bytes name + 8 (numeric) / 16 (string) bytes; created on first assignment | [S:OM-1401-EN p.77-78] [S:OM-1401-EN p.81] |
| Array | `DIM B(n)`, `DIM T(r,c)`, `DIM N$(n)*len` | numbers or strings of `len` 1–80 characters (default 16) | 7 bytes header + 8·elements or len·elements | [S:OM-1401-EN p.78-81] |

Rules:

- A name is a letter followed by letters or digits; **only the first two characters count** (`ABC` = `ABD` = `AB`). On the
  PC-1403 the first letter must be uppercase [S:OM-1401-EN p.77] [S:OM-1403-EN p.85].
- Keywords cannot be variable names (`PI`, `IF`, `TO`, `ON`, `SIN` …) [S:OM-1401-EN p.78].
- `AB` and `AB$` are different variables; `A` and `A$` are **not** [S:OM-1401-EN p.77] [S:OM-1401-EN p.76].
- Reading a fixed cell as the wrong type gives ERROR 9 (`A=123` then `PRINT A$`) [S:OM-1401-EN p.76].
- `DIM`: at most 2 dimensions, each index 0–255; `DIM B(3)` gives B(0)–B(3). `DIM B(256)` is ERROR 3. Redimensioning an
  existing array is ERROR 3. Arrays must be dimensioned before use (except the `A()` form) [S:OM-1401-EN p.128] [S:OM-1401-EN p.180].
  Example cost: `DIM Z$(2,3)*10` = 7 + 10·12 = 127 bytes [S:OM-1401-EN p.81].
- `CLEAR` frees simple variables and arrays, sets A–Z to 0 and A$–Z$ to empty [S:OM-1401-EN p.125].

### The `A()` overlap rules

| Rule | Source |
|---|---|
| If an array `A` or `A$` was dimensioned, `A(2)` means that array's element, not `B`; `A(9)` after `DIM A(5)` is an error | [S:OM-1401-EN p.81] |
| If `A(n)` was already used in the fixed form, `DIM A(…)` fails until `CLEAR` | [S:OM-1401-EN p.81] |
| `A(27)`… must be contiguous in memory: creating any other variable between `A(28)` and `A(30)` makes the later one an error | [S:OM-1401-EN p.82] |
| `A(30)` and `A$(30)` share one cell; they cannot coexist | [S:OM-1401-EN p.82] |
| The extended form has one dimension only; `A$(n)` holds max 7 characters; `A(0)` / `A$(0)` is an error | [S:OM-1401-EN p.82] |
| PC-1403: matrix X, Y, M of the CAL-mode matrix functions are the BASIC arrays `X(,)`, `Y(,)`, `M(,)`; matrix element X(i,k) = `X(i−1,k−1)`; RUN, CLEAR and NEW erase them | [S:OM-1403-EN p.50] |

## Operators and expressions

| Priority (high → low) | Operators | Source |
|---|---|---|
| 1 | parentheses | [S:OM-1401-EN p.189] |
| 2 | variables and pseudovariables | |
| 3 | functions | |
| 4 | `^` and `ROT` (evaluated right to left) | |
| 5 | unary minus | |
| 6 | `*` `/` | |
| 7 | `+` `-` | |
| 8 | `<` `<=` `=` `<>` `>=` `>` | |
| 9 | `AND` `OR` (`NOT` exists as a keyword); PC-1403 also `XOR` | [S:OM-1401-EN p.189] [ROM:pc1401/bas-1401.rom@AC19] [ROM:pc1403/extrom08.bin@5F24] |

PC-1403 evaluator binding classes, tightest first: 01 `MDF` `REC` `POL` `DECI` `HEX`; 02 the other functions and
`NOT`; 03 `^` `ROT` (right to left); 04 signs; 05 `*` `/`; 06 `+` `-`; 07 relations; 08 `AND` `OR` `XOR`
[ROM:pc1403/extrom08.bin@5F24]. So `MDF`, `REC`, `POL`, `DECI` and `HEX` bind tighter than the other functions.

- Within level 3/4, the later entry binds tighter: `-2^4` = −(2⁴) [S:OM-1401-EN p.190].
- Function arguments need no parentheses: `LOG 100+100` = `(LOG 100)+100`. Functions with two or more arguments need them
  [S:OM-1401-EN p.167] [S:OM-1401-EN p.175].
- A comparison yields 1 (true) or 0 (false). `IF` treats any value > 0 as true, ≤ 0 as false [S:OM-1401-EN p.84] [S:OM-1401-EN p.136].
- `AND`, `OR`, `NOT` work bitwise on 16-bit integers: `17 OR 22` = 23, `NOT X` = −X−1 [S:OM-1401-EN p.85-86].
  Keep operands below 32768 in magnitude [S:LAUE-1403-SH p.13].
- Hex constants: `&FF` = 255, max `&FFFF` = 65535 [S:OM-1401-EN p.74].
- Strings: only `+` (concatenation); string and numeric cannot be mixed (`"15"+10` is illegal); the string work area is
  **79 characters** [S:OM-1401-EN p.83-84]. Strings compare character by character by code [S:OM-1401-EN p.84].
- A string constant cannot contain `"` [S:OM-1401-EN p.74].

## Statements

| Statement | Form and behaviour | Abbrev. | Source |
|---|---|---|---|
| `LET` | `LET v=expr`; `LET` may be omitted **except after THEN** | LE. | [S:OM-1401-EN p.142] |
| `IF … THEN` | `IF cond THEN statement` or `IF cond statement`; **no ELSE**. The statement after THEN may be another IF. Unless it jumps (`GOTO`, `END`, `ON…GOTO`) execution continues with the next statement either way | T. | [S:OM-1401-EN p.136] [ROM:pc1401/bas-1401.rom@AA91] |
| | Books also write `IF cond THEN 320` and `IF cond GOTO 10` | | [S:FISCHEL-1401-SH p.70] [S:LAUE-1403-SH p.14] |
| `GOTO`, `GOSUB` | `GOTO expr`, `GOSUB expr`; target 1–65279 or ERROR 4; no comma inside the expression; label strings allowed | G. / GOS. | [S:OM-1401-EN p.133-134] |
| | PC-1403 (ROM reading, not yet tested on hardware): in a program `GOTO`, `ON … GOTO` and `RETURN` must end the line: the CR must follow the target (`10 GOTO 30:END` is ERROR 1); `GOSUB` may be followed by `:` | | [ROM:pc1403/extrom08.bin@7321] [ROM:pc1403/extrom08.bin@730B] [ROM:pc1403/extrom08.bin@7338] |
| `ON … GOTO/GOSUB` | `ON k GOTO 100,200,300`; manual: k ≤ 0 or > count falls through to the next **line**. PC-1403 ROM: k out of range (0, negative, above 80, or more than there are targets) continues after the ON statement (after a `:` on the same line, else the next line) | O. | [S:OM-1401-EN p.146-147] [ROM:pc1403/extrom08.bin@7298] |
| `RETURN` | without GOSUB: ERROR 5 | RE. | [S:OM-1401-EN p.159] |
| `FOR … TO … STEP` / `NEXT v` | test at NEXT, so the body runs at least once; STEP 0 loops forever; nesting ≤ 5; `NEXT` must name the variable; leave a loop only through NEXT (set the variable past the limit) | F. / N. | [S:OM-1401-EN p.131-132] [S:OM-1401-EN p.145] |
| `END`, `STOP` | STOP shows `BREAK IN n`; `CONT` resumes | E. / S. | [S:OM-1401-EN p.130] [S:OM-1401-EN p.160] |
| `DIM`, `CLEAR` | see Variables | D. / CL. | [S:OM-1401-EN p.125] [S:OM-1401-EN p.128] |
| `DATA`, `READ`, `RESTORE [n]` | RESTORE n goes to the first DATA line > n (manual wording). PC-1403 ROM: line n must exist (else ERROR 4) and READ searches from line n itself; only a `DATA` at the start of a line (after an optional label and `:`) counts | DA. / REA. / RES. | [S:OM-1401-EN p.126] [S:OM-1401-EN p.156] [S:OM-1401-EN p.158] [ROM:pc1403/extrom08.bin@740D] [ROM:pc1403/extrom08.bin@7392] |
| `INPUT` | `INPUT A`, `INPUT "A=";A` (cursor after prompt), `INPUT "A=",A` (prompt cleared at first key), several groups per statement; ENTER alone keeps the old value | I. | [S:OM-1401-EN p.137-138] |
| `PRINT`, `PAUSE`, `WAIT`, `USING` | see Display | P. / PAU. / W. / U. | below |
| `LPRINT` | like PRINT on the CE-126P printer (24 columns; two-item form: two 12-column halves); no wait | LP. | [S:OM-1401-EN p.143] |
| `BEEP n` | n beeps of about 4 kHz (integer part; negative: none, no error); the emulator's BEEP (the ROM at 0AC3 on a 4 kHz Xout) sounds like a real PC-1401's, by ear | B. | [S:OM-1401-EN p.124] [HW:2026-12-05 PC-1401] |
| `DEGREE`, `RADIAN`, `GRAD` | angle unit for SIN/COS/TAN/ASN/ACS/ATN/POL/REC | DE. / RAD. / GR. | [S:OM-1401-EN p.127] [S:OM-1401-EN p.135] [S:OM-1401-EN p.154] |
| `RANDOM` | new random seed (otherwise RND repeats after power-on) | RA. | [S:OM-1401-EN p.155] |
| `TRON`, `TROFF` | trace: stops after each statement, ↓ continues (manual). PC-1403 ROM: it stops (`nnn:`) at each line end and after each jump, not at a `:` | TR. / TROF. | [S:OM-1401-EN p.161-162] [ROM:pc1403/extrom08.bin@7470] |
| `CSAVE`, `CLOAD`, `CLOAD?` | `CSAVE "name","pass"`; CLOAD replaces the program in memory | CS. / CLO. | [S:OM-1401-EN p.112-115] |
| `PRINT #`, `INPUT #` | data to/from tape: `PRINT # "F";A,B,X$`, `D*` = D…Z and A(27)…, `B(*)` = whole array; simple variables and arrays must exist before `INPUT #` | P.# / I.# | [S:OM-1401-EN p.139-141] [S:OM-1401-EN p.152-153] |
| `PASS "x"` | password of up to 7 characters: no LIST, no edit, no CSAVE until `PASS` with the same word (or NEW on the PC-1401) | PA. | [S:OM-1401-EN p.120] [S:OM-1403-EN p.133] |
| `PEEK`, `POKE`, `CALL` | not in the manuals; see Machine access | | [S:LAUE-1403-SH p.11] [S:FISCHEL-1401-SH p.45] |

### PC-1403 only

| Statement | Form and behaviour | Source |
|---|---|---|
| `MDF x` | rounds x to the decimals of the current `USING` format (`USING "###.###":A=MDF(5/9)` → 0.556) | [S:OM-1403-EN p.161] |
| `CHAIN ["name"][,line]` | loads a program from tape and runs it | [S:OM-1403-EN p.140-141] |
| `MERGE ["name"]` | appends a tape program to the one in memory | [S:OM-1403-EN p.118] [S:OM-1403-EN p.121] |
| `RENUM [new][,[old][,step]]` | PRO mode; defaults 10,first,10; renumbers GOTO/GOSUB/THEN/ON/RESTORE targets but not computed ones (`GOTO 2*A`) | [S:OM-1403-EN p.134] |
| `DELETE [from][,[to]]` | PRO mode, direct command only; deletes line ranges. ROM: bare `DELETE`, `,` alone, `,,`, to before from or text after the numbers is ERROR 1; from and to must be existing lines (ERROR 4); works only in the last merged program block (`from,` to its end, `,to` from its first line) | [S:OM-1403-EN p.125] [ROM:pc1403/extrom08.bin@77C6] |
| `OPEN`, `CLOSE`, `SAVE`, `LOAD` | CE-140F disk commands (the PC-1460 serial-port versions are in the ROM but no keyword reaches them): `OPEN "X:name" FOR INPUT\|OUTPUT\|APPEND AS #n` (n one digit 2–7, drive X: or Y: required); `CLOSE [#n[,#n…]]`; `SAVE "[X:]name[.ext]"[,A]` and `SAVE M`; `LOAD "[X:]name[.ext]"[,R]` (direct command only) and `LOAD M`; `MERGE`/`CHAIN` with a drive load from disk. Default drive X:, extension .BAS. No drive: ERROR 8 (CLOSE alone, RUN and END close all files and stay quiet); bad syntax ERROR 1; SAVE of a protected or empty program does nothing | [ROM:pc1403/extrom08.bin@4634] [ROM:pc1403/extrom0a.bin@7B12] [ROM:pc1403/extrom0a.bin@7BF8] [ROM:pc1403/extrom0a.bin@729B] [ROM:pc1403/extrom0a.bin@6E41] [ROM:pc1403/extrom0a.bin@4705] |
| `EF`-prefixed words: `APPEND AS COPY DSKF DELETE EOF FILES INIT KILL LOF LOC LFILES NAME OUTPUT RENUM SET XOR` | second keyword table. `DELETE`, `RENUM` documented; `COPY`, `NAME`, `SET`, `KILL`, `INIT`, `FILES`, `LFILES` and the functions `EOF`, `LOC`, `LOF`, `DSKF` are working CE-140F code; `APPEND`, `AS`, `OUTPUT` belong to `OPEN`. `XOR` is a binary operator: 16-bit bitwise exclusive or, operator code 21 (token `EF A1`), binding like `AND`/`OR` | [ROM:pc1403/extrom08.bin@485A] [ROM:pc1403/extrom0a.bin@4000] [ROM:pc1403/extrom0a.bin@7A05] [ROM:pc1403/extrom0a.bin@7E05] [ROM:pc1403/extrom08.bin@4CDD] [ROM:pc1403/extrom08.bin@5F24] |

## Functions

| Group | Functions | Notes | Source |
|---|---|---|---|
| Pseudovariables | `INKEY$`, `MEM`, `PI` | `PI` = 3.141592654 | [S:OM-1401-EN p.166-167] |
| Arithmetic | `ABS`, `INT`, `SGN`, `SQR`, `SQU` (square), `CUR` (cube root), `RCP` (1/x), `FACT` (`FAC` old ROM), `x ROT n` (n-th root: `125 ROT 3` = 5), `RND` | | [S:OM-1401-EN p.167-174] |
| Exp/log | `EXP`, `LN`, `LOG` (base 10), `TEN` (10^x) | | [S:OM-1401-EN p.169-174] |
| Trig | `SIN`, `COS`, `TAN`, `ASN`, `ACS`, `ATN` | angle mode applies | [S:OM-1401-EN p.167-174] |
| Hyperbolic | `HSN`, `HCS`, `HTN`, `AHS`, `AHC`, `AHT` | | [S:OM-1401-EN p.168-170] |
| Angles | `DEG` (d.mmss → decimal), `DMS` (decimal → d.mmss) | 55°10'44.5" = 55.10445 | [S:OM-1401-EN p.169] |
| Coordinates | `POL(x,y)`, `REC(r,θ)` | results go to **Y and Z** (overwrites them) | [S:OM-1401-EN p.171-172] |
| Strings | `ASC`, `CHR$`, `LEN`, `LEFT$(s,n)`, `MID$(s,start,n)` (start at 1), `RIGHT$(s,n)`, `STR$`, `VAL` | VAL of a non-number is 0; VAL stops at the first character that is not a digit, sign or E. PC-1403 ROM: blanks and any number of `+` and `-` before the number are skipped, an odd count of `-` makes it negative (`VAL "--5"` = 5) | [S:OM-1401-EN p.175-176] [ROM:pc1403/extrom08.bin@4E1C] |
| Undocumented | `PEEK`, `HEX`, `DECI` | `HEX` is used in print lists to show values in hex (`PRINT HEX A`). PC-1403 ROM: HEX gives up to 10 hex digits (top digit F = negative) and marks the result as pending (FF13 b4); it is turned back into its value as soon as it is used in a further operation. `DECI` converts such a HEX result back to the decimal number | [S:SCHULZE-1403-SPB p.144] [ROM:pc1401/bas-1401.rom@AB87] [ROM:pc1403/extrom08.bin@4A47] [ROM:pc1403/extrom08.bin@4AB6] |
| PC-1403 only | `MDF` | | [ROM:pc1403/extrom08.bin@4611] |

`RND x`: 0 ≤ x < 1 gives 0 ≤ r < 1; integer x ≥ 1 gives an integer 1…x; non-integer x ≥ 1 gives 1…⌈x⌉
[S:OM-1401-EN p.172].

**Not available** on either machine (absent from both keyword tables): `ELSE`, `DEF FN`, `INSTR`, `ON ERROR`, `TAB`, `CLS`,
`LOCATE`, `CURSOR`, `GCURSOR`, `GPRINT`, `POINT`, `INKEY` (without $), `TIME`, `STRING$`, `SPACE$`
[ROM:pc1401/bas-1401.rom@AA91] [ROM:pc1403/extrom08.bin@446E]. Sharp's comparison chart lists `CURSOR`, `GCURSOR`, `GPRINT` and `POINT` for the PC-1500 only
[S:OM-1401-EN p.198-201].

## Keyword tables and abbreviations (PC-1403)

Read from the PC-1403 ROM and checked in the Calc-U-1403 emulator on a PC-1403H. The PC-1401's tokenizer is not read
yet; its table has a per-letter index too (unverified that it works the same).

| Item | Rule | Source |
|---|---|---|
| Main table | 97 entries at 446E–475E in bank 08, grouped by first letter (A…W); the byte F0 at 475F ends it. Entry: `[flags<<4 \| length] name token handler(hi lo)`, no bank byte. Flags: b4 starts a letter group (in the record itself), b5/b6 are the program/direct permission of the record **before** it (read through the byte after that record's handler), b7 always set | [ROM:pc1403/extrom08.bin@446E] |
| Second table | 17 entries at 485A–48E4, the same layout, F0 at 48E5. A program stores its tokens behind the prefix `EF` (`RENUM` = `EF A8`) | [ROM:pc1403/extrom08.bin@485A] [ROM:pc1403/extrom08.bin@6F9B] |
| Indexes | per letter A–Z, a pointer to the first name character of the letter's first entry (00 00: no entry): main 435C, second 4760. Per token from 80, a pointer to the name: main 4390, second 4794 (used by `LIST`) | [ROM:pc1403/extrom08.bin@6E46] [ROM:pc1403/extrom08.bin@5A0B] |
| Flag bits | b4 (bit 0 of the high nibble) is set on the first entry of each letter group; the tokenizer stops scanning a letter at the next entry with this bit. b5 and b6 **are** read, by the statement dispatch: after the handler address it reads the next record's length byte, so b5 (allowed in a program) and b6 (allowed as a direct command) of a record belong to the keyword before it; a missing permission is ERROR 1. That is why the nibble does not follow the kind (`COS` E, `SIN` A). Direct only and program only: see [Program structure](#program-structure) | [ROM:pc1403/extrom08.bin@6E90] [ROM:pc1403/extrom08.bin@66CB] [ROM:pc1403/extrom08.bin@66D3] [ROM:pc1403/extrom08.bin@67BE] |
| Matching | the tokenizer looks up the first letter, then tries that letter's entries in table order: the main table first, the second table only when no main entry matches. A keyword is taken as soon as its whole name has matched, whatever follows (no longest match): `TOTAL` becomes `TO` + `TAL`. Spaces inside a keyword are skipped: `P R I N T` is `PRINT`, `AS N` is `ASN`. Lower case is compared as upper case | [ROM:pc1403/extrom08.bin@6E0E] [EMU:c1403-keyword-abbrev] |
| Abbreviation | a dot takes the first entry (in that order) whose name starts with the letters typed so far. `D.` = `DIM`, `DE.` = `DEGREE` (not `DEG` or `DELETE`), `CO.` = `CONT`, `AS.` = `ASN`, `RE.` = `RETURN`, `REN.` = `RENUM`, `DEL.` = `DELETE`; letters without a main entry go to the second table: `K.` = `KILL`, `X.` = `XOR`. A word complete before the dot is stored as it is, and the dot stays (`PI.` lists as `PI .`) | [ROM:pc1403/extrom08.bin@6EF0] [EMU:c1403-keyword-abbrev] |
| Dot as a character | the tokenizer's usual entry clears FF57 bit 6; while it is set, a dot is an ordinary character (and a line is cut at 78 bytes). Only 699C sets it: the re-tokenizer of the PC-1425's BASIC/TEXT commands, which no keyword or jump reaches on the PC-1403, so a dot always abbreviates | [ROM:pc1403/extrom08.bin@6E0E] [ROM:pc1403/extrom08.bin@699C] [ROM:pc1403/extrom08.bin@6975] |
| Statement or expression word | the statement dispatch takes main tokens 80–AF and `EF` tokens 80–A7 as expression words (functions, operators), the rest as statements. `TO`, `STEP`, `THEN`, `OUTPUT`, `APPEND`, `AS` have the handler 0D77: ERROR 1 when they start a statement | [ROM:pc1403/extrom08.bin@668B] [ROM:pc1403/extrom08.bin@66B4] [ROM:pc1403/introm.bin@0D77] |

The emulator check typed every prefix of every keyword with a dot (194 lines: `10 A.`, `20 AR.` …) and read the lines
back with `LIST`: each gave the keyword the rule predicts. `10 REN.:P.:X.:MD.` is stored as `EF A8 3A DE 3A EF A1 3A
80` [EMU:c1403-keyword-abbrev]. The full list with codes and abbreviations is in Sharp-BASIC-Ref, `Keyword-Tokens.md`,
table `Pc140x`, rows tagged `1403` (the PC-1401/1402 and PC-1421 are in the same table).

### How a typed line is stored (PC-1403)

Typed on a PC-1403H in the Calc-U-1403 emulator and read back from the program area (FF01 to FF03)
[EMU:c1403-line-storage]; the typed lines and the stored bytes are kept as test fixtures in Sharp-Data-Exchange
(`tests/fixtures/pc1403/`).

| Item | Rule | Example |
|---|---|---|
| Line number | the leading digits; spaces between them are skipped | `60 010 A` is line 60010 |
| Range | 1–65279; 0 and 65280 give ERROR 4 | |
| Colon after the number | one `:` right after the line number is dropped | `20 :A` stores `A`, `20 ::` stores `:`, `53 2:E` is line 532 with `E` |
| Empty line | a line number with nothing after it (spaces and one `:` dropped) deletes that line | `30` deletes line 30 |
| Order | lines are kept sorted; a line replaces an earlier one with the same number | |
| Spaces | dropped everywhere outside strings and the text after `REM` | `PR X` stores `PRX`, `DATA "A,B", C D` stores `DATA "A,B",CD` |
| Lower case | stored as upper case outside strings and `REM` text; kept inside them | `print x` stores `DE 58`; `REMab` stores `D7 61 62` |
| Where keywords match | at every letter, inside a name too | `XTO=1` stores `X`, `TO`, `=1` |
| `DATA` | its items are tokenized like any other text | `DATA PRINT` stores `DC DE` |
| `REM` | the rest of the line is stored as typed, spaces included | `REM PRINT  X` stores `D7 20 50 52 49 4E 54 20 20 58` |
| Strings | `"` to `"`, or to the end of the line if not closed; nothing inside is tokenized | `A$="X` stores `41 24 3D 22 58` |
| Comparison operators | stored as two characters | `<=` is `3C 3D` |
| √ and π keys | √ stores the character FC, SHIFT EXP the character FB (π); SHIFT √ stores the token `CUR` (89) | `A=√4` stores `41 3D FC 34` |

## Display, PRINT, PAUSE, WAIT, USING

| Form | PC-1401/1402 (16 columns) | PC-1403 (24 columns) | Source |
|---|---|---|---|
| `PRINT x` | number right-aligned, string left-aligned | same | [S:OM-1401-EN p.150] [S:OM-1403-EN p.167] |
| `PRINT x,y` | two 8-column halves, each number right / string left in its half | two 12-column halves; max 2 items; numbers > 12 digits lose low digits, strings cut to 12 | [S:OM-1401-EN p.150] [S:OM-1403-EN p.167] |
| `PRINT x;y;…` | packed from the left, no spaces: `10.20.ABCDEF` | same | [S:OM-1401-EN p.151] [S:OM-1403-EN p.168] |
| Too long | only the leftmost 16 characters show; the rest cannot be seen | 24 | [S:OM-1401-EN p.151] |
| After PRINT | waits for ENTER, unless `WAIT n` is active | same | [S:OM-1401-EN p.165] |
| `PAUSE` | as PRINT, then about 0.85 s and continues; not redirected by PRINT=LPRINT | same | [S:OM-1401-EN p.148] [S:OM-1403-EN p.165] |
| `WAIT n` | PRINT shows n/59 s then continues (0–65535, 65535 ≈ 19 min); `WAIT` alone restores waiting for ENTER | same | [S:OM-1401-EN p.165] [S:OM-1403-EN p.181] |
| `PRINT=LPRINT` / `PRINT=PRINT` | redirect PRINT to the printer / back | same | [S:OM-1401-EN p.150] |

Numbers are shown with a trailing decimal point (`10.`), and use E notation when they do not fit (`1.23456789E 12`)
[S:OM-1401-EN p.64] [S:OM-1401-EN p.151].

`USING` masks (stay in force for all following output until the next `USING`; `USING` alone cancels)
[S:OM-1401-EN p.163] [S:OM-1401-EN p.184]:

| Character | Meaning | Source |
|---|---|---|
| `#` | one digit position, right-aligned; **one `#` is needed for the sign**: `"####"` holds −999…999; a value that does not fit is ERROR 7 | [S:OM-1401-EN p.185] |
| `.` | decimal point; extra decimals are **truncated, not rounded** | [S:OM-1401-EN p.185] |
| `^` | E notation: `"##.##^"` → ` 1.25E 02` | [S:OM-1401-EN p.164] [S:OM-1401-EN p.186] |
| `&` | one string character, left-aligned, padded or cut | [S:OM-1401-EN p.187] |
| mixed | each switch between `#` and `&` starts the next item: `PRINT USING "###.##&&";25;"CR"` | [S:OM-1401-EN p.187] |

USING limits on the PC-1401: more than 16 mask columns in `PRINT x` is ERROR 7; an integer part over 8 columns in
`PRINT x,y` is ERROR 7; at most 11 integer `#` count [S:OM-1401-EN p.164] [S:OM-1401-EN p.188].

### INKEY$ and key loops

```
10 A$=INKEY$: IF A$="" THEN 10
20 IF A$="Q" THEN END
30 PRINT A$: GOTO 10
```

- `INKEY$` returns the last key pressed as a one-character string; ENTER, CL, SHIFT, DEF, the arrow keys (and on the
  PC-1403 the scientific function keys) return the empty string [S:OM-1401-EN p.166] [S:OM-1403-EN p.182].
  PC-1403 ROM: INKEY$ scans the keys held down at that moment, once, without waiting or debouncing, and looks the key up
  in the unshifted table whatever SHIFT or SML say; only a value 20–5F gives a character, anything else (no key,
  control keys, function tokens) gives `""` [ROM:pc1403/extrom08.bin@5FFF]. So a key must be held while INKEY$ runs.
- Right after a PRINT or PAUSE, INKEY$ reads the display instead of a key (PC-1401 manual) [S:OM-1401-EN p.166].
- In a program started with `DEF`+key, the first INKEY$ may return the start key [S:OM-1403-EN p.182].
- The manual's own loop uses `ASC A$=0` as the "no key" test [S:OM-1401-EN p.166].

### Graphics

There is no graphics statement. Single dots can be set by `POKE` into the LCD driver RAM, one byte per 5-dot-wide
column, bits 0–6 = the 7 dots of the column (bit 0 at the top, unverified) [S:FISCHEL-1401-SH p.70] [S:SCHULZE-1403-SPB p.135].

| Model | Column addresses | Notes | Source |
|---|---|---|---|
| PC-1401 | positions 1–8: 24576–24615 (6000–6027, ascending); positions 9–16: 24679 down to 24640 (6067–6040, descending) | clear the display first; Saretz switches the display to "graphics" with `CALL 37102` (both ROMs; stops the program, so put it at the end of a section) or version-dependent CALLs (44552 old / 44654 new) | [S:FISCHEL-1401-SH p.71-72] |
| PC-1403 | display RAM in 3000–30BF, in six blocks (Schulze's map) | positions 19–24 are used by BASIC as scratch (e.g. FOR–NEXT), so garbage appears there | [S:SCHULZE-1403-SPB p.135-137] |

## Errors

Shown as `ERROR n` (direct) or `ERROR n IN line` [S:OM-1401-EN p.185]. Clear with CL; in PRO mode ↑/↓ shows the line
with the cursor at the fault [S:OM-1401-EN p.178].

| Code | Meaning | Typical causes | Source |
|---|---|---|---|
| 1 | syntax error | misspelling, `;` at the end of PRINT, `3*/2` | [S:OM-1401-EN p.180] [S:OM-1403-EN p.199] |
| 2 | calculation error | result > 9.999999999E99, divide by 0, `LN -30`, `ASN 1.5` | same |
| 3 | DIM / argument error | array exists, not dimensioned, index out of range, `DIM B(256)`, `WAIT 66000`, POKE value > 255 | same; [S:LAUE-1403-SH p.13] |
| 4 | line number error | target line missing, line > 65279 | [S:OM-1401-EN p.181] [S:OM-1403-EN p.200] |
| 5 | nesting error | GOSUB > 10, FOR > 5, RETURN without GOSUB, NEXT without FOR, READ without DATA, buffer overflow | same |
| 6 | memory overflow | DIM too large, program too large | same |
| 7 | PRINT USING error | value does not fit the mask (too many integer digits, longer than 24). The manuals also list a bad mask here, but the PC-1403 ROM gives ERROR 1 for a bad mask (a character other than `#` `&` `^` `.`, or a wrong order) | same; [ROM:pc1403/extrom09.bin@52C4] [ROM:pc1403/extrom09.bin@515A] |
| 8 | I/O device error | printer / cassette problem | same |
| 9 | other error | type mismatch (`A$` read after `A=…`), NEW in RUN mode, `CHR$` of an illegal code | same; [S:OM-1401-EN p.119] [S:OM-1401-EN p.178] |

PC-1403 RENUM adds: 1 = bad syntax or missing jump target; 3 = new number > 65279 or a line > 79 bytes; 4 = old line or
target missing; 6 = not enough memory; 9 = not in PRO mode, order would change, computed target
[S:OM-1403-EN p.201]. The ROM differs in detail [ROM:pc1403/extrom08.bin@7933] [ROM:pc1403/extrom08.bin@7CF5]:

| Code | RENUM cause (ROM) |
|---|---|
| 1 | syntax; `GOTO`, `GOSUB` or `THEN` without a target |
| 3 | step 0 or above 65279; a computed new number above 65279; new-number digits + line bytes (with the CR) above 80 |
| 4 | a typed new or old of 0 or above 65279 (not ERROR 3); old line or a jump target not in the block |
| 6 | no room for the work table or the longer program |
| 9 | not PRO mode; new not above the line before old; a computed target (`GOTO A`, `GOTO 10+A`); a statement after `THEN` that RENUM does not accept (`LOAD`, the `EF` statements, a variable: `THEN A=1`) |

## Memory use

| Item | Bytes | Source |
|---|---|---|
| Line header | line number (2, high byte first) + length (1); line ends with 0D | [S:LAUE-1403-SH p.18-19] |
| Manual's count | line number 3, each keyword 1 (PC-1403: 1 or 2), every other character 1 | [S:OM-1401-EN p.81] [S:OM-1403-EN p.90] |
| Simple numeric / string variable | 7 + 8 / 7 + 16 | [S:OM-1401-EN p.81] |
| Array | 7 + elements × 8 (numeric) or × length (string) | [S:OM-1401-EN p.81] |
| `A(27)`… | 7 + 8 per element | [S:OM-1403-EN p.91] |

Keywords are stored as one-byte tokens (PC-1403's second table: `EF` + token), so spaces and long names do not cost
extra; several statements per line save the 3-byte header each time [S:LAUE-1403-SH p.19] [S:SCHULZE-1403-SPB p.189].
The full line and token format is in [`../Shared/BASIC-Program-Format.md`](../Shared/BASIC-Program-Format.md) (not needed
for writing programs).

## Machine access: PEEK, POKE, CALL

| Form | Behaviour | Source |
|---|---|---|
| `PEEK a` | byte at address a (0–65535) | [S:LAUE-1403-SH p.12] [S:FISCHEL-1401-SH p.46] |
| `POKE a,b1,b2,…` | writes b1 to a, b2 to a+1 …; values 0–255 (else ERROR 3); writes to ROM are ignored | [S:LAUE-1403-SH p.11-13] |
| `CALL a` | runs machine code at a; the code returns with `RTN` (opcode 37). On entry X (internal RAM 04/05) holds the interpreter's program position | [S:SCHULZE-1403-SPB p.258] |
| Internal ROM 0000–1FFF | cannot be read with PEEK; on the PC-1403 PEEK returns INT(a/256) there | [S:SCHULZE-1403-SPB p.181] [S:LAUE-1403-SH p.16] |
| Danger | a wrong POKE into system RAM can hang the machine until ALL RESET | [S:LAUE-1403-SH p.12] |

Useful addresses (decimal in brackets):

| Item | PC-1401/1402 | PC-1403/1403H | Source |
|---|---|---|---|
| Fixed variable `X` / `X$` (8 bytes) | 48A0 − 8·ASC("X") (18592 − 8·ASC) | FDE0 − 8·ASC("X") (64992 − 8·ASC) | [S:FISCHEL-1401-SH p.17] [S:LAUE-1403-SH p.17] |
| BASIC start pointer (low, high) | 46E1 (18145); default 3800 (1401) / 2000 (1402) | FF01 (65281); default E030 (1403) / 8030 (1403H) | [S:FISCHEL-1401-SH p.51] [S:SCHULZE-1403-SPB p.206] |
| BASIC end pointer | 46E3 | FF03 | [S:FISCHEL-1401-SH p.51] [S:SCHULZE-1403-SPB p.206] |
| PRINT=LPRINT flag | `POKE 18135,58` on, `,0` off | FF12: 8 on, 0 off | [S:FISCHEL-1401-SH p.40] [S:SCHULZE-1403-SPB p.207] |
| Password lock | `POKE 18137,0` off | FF14 bit 5 | [S:FISCHEL-1401-SH p.40] [S:SCHULZE-1403-SPB p.208] |
| Printer present | `PEEK 18104`: 0 = on, 15 = off/absent | FF57 bit 2 = CE-126P ready, set when LLIST/LPRINT find the printer (FF52 is only the 11-pin send register; Schulze p.209 reads it as 0 on, 15 off) | [S:FISCHEL-1401-SH p.46] [ROM:pc1403/extrom09.bin@4B43] [ROM:pc1403/extrom09.bin@4A13] |
| Power off | books: `CALL 53` (= &0035); the ROM code there does not power off but restarts through the reset code | books: `CALL &0035` (restarts, as on the PC-1401); `CALL &04E3` powers off unless BRK is held | [S:FISCHEL-1401-SH p.41] [S:SCHULZE-1403-SPB p.181] [ROM:pc1401/cpu-1401.rom@0035] [ROM:pc1403/introm.bin@0035] [ROM:pc1403/introm.bin@04E3] |

Reserving room for machine code: move the BASIC start up, then `NEW`. PC-1403: in RUN mode type `POKE &FF01,&30,&E8` (ENTER), switch to PRO mode, type `NEW` (ENTER); this frees
E030–E82F and MEM drops from 6878 to 4830 [S:PC14XX-INTERNALS]. PC-1401: raise 46E1/46E2 the same way [S:FISCHEL-1401-SH p.54].

## Pitfalls

1. **No `ELSE`**: use `IF c THEN 100` / `GOTO` around blocks. The statement after THEN runs only when true, but the
   following statements on the same line run in both cases unless the THEN part jumps [S:OM-1401-EN p.136].
2. **`LET` is required after THEN** when assigning: `IF A>1 THEN LET B=2` [S:OM-1401-EN p.142].
3. **`A` and `A$` are the same cell**; mixing types gives ERROR 9 [S:OM-1401-EN p.76].
4. **Fixed strings hold 7 characters**, simple strings 16, array strings up to 80 (default 16); excess is cut silently
   [S:OM-1401-EN p.78-79] [S:FISCHEL-1401-SH p.19]. Use `DIM S$(0)*80` for one long string.
5. **Only two characters of a name count**: `TOTAL` and `TOTE` are both `TO…`, which is also a keyword; choose names
   that are not keywords or keyword prefixes [S:OM-1401-EN p.77-78].
6. **`A(n)` aliases A–Z**: `A(3)` is `C`; `DIM A(…)` conflicts with earlier `A(n)` use; `A(27)`+ must be created in one
   go before other variables [S:OM-1401-EN p.81-82].
7. **`POL`/`REC` overwrite `Y` and `Z`** [S:OM-1401-EN p.171-172]. On the PC-1403, arrays `X`, `Y`, `M` are the CAL-mode
   matrices [S:OM-1403-EN p.50].
8. **`RUN` clears all non-fixed variables**; start with `GOTO` or `DEF` to keep them [S:OM-1401-EN p.121].
9. **PRINT stops** until ENTER unless `WAIT n` is set; `PAUSE` always continues [S:OM-1401-EN p.165] [S:OM-1401-EN p.148].
10. **Display width**: 16 (1401/1402) or 24 (1403) characters; longer output is lost on the display; a numeric `PRINT`
    field also reserves the sign position [S:OM-1401-EN p.151] [S:OM-1401-EN p.185].
11. **USING truncates, does not round** (PC-1403: use `MDF` to round) [S:OM-1401-EN p.185] [S:OM-1403-EN p.161].
12. **String work area 79 characters**: long concatenations fail [S:OM-1401-EN p.83].
13. **Logical operators are bitwise 16-bit**: `NOT 1` = −2, not 0; write `A=0` instead of `NOT A` [S:OM-1401-EN p.86].
14. **Commas inside GOTO/GOSUB/ON targets** are not allowed (`GOTO A(1,2)`) [S:OM-1401-EN p.133-134].
15. **FOR loops**: max 5 nested, body runs at least once, NEXT needs the variable; jumping out leaves a stack entry
    (manual: exit only via NEXT) [S:OM-1401-EN p.131-132].
16. **GOSUB** max 10 deep [S:OM-1401-EN p.133].
17. **Old/new PC-1401**: `FAC`/`DEC` vs `FACT`/`DECI`, and different ROM CALL addresses [S:FISCHEL-1401-SH p.70-71].
18. **No CURSOR, GPRINT, POINT, INSTR, DEF FN, ON ERROR** [ROM:pc1401/bas-1401.rom@AA91] [ROM:pc1403/extrom08.bin@446E].
19. **Programs share line numbers**: a new line silently replaces an old one with the same number [S:OM-1401-EN p.89].
20. **PC-1250-family POKE/CALL programs** do not work and can lock the keyboard [S:OM-1403-EN p.219].
21. **No `:` in direct commands**: `POKE &FF01,&30,&E8: NEW` typed without a line number gives ERROR 1; enter the
    statements one at a time [HW:2026-11-30 maintainer's SC61860 machines]. Books print such one-liners; they are meant as two keyboard entries.

## Example

```
10 "A": CLEAR: WAIT 0: USING
20 INPUT "N=";N
30 IF N<1 THEN 20
40 F=1: FOR I=1 TO N: F=F*I: NEXT I
50 WAIT 118: PRINT "N!=";F
60 IF F<>FACT N THEN PRINT "MISMATCH"
70 END
```

Start with `DEF` `A`. Line 50 shows the result for about 2 s ([S:OM-1403-EN p.104] uses `WAIT 118` for that);
`FACT` needs the new PC-1401 ROM or a PC-1403.
