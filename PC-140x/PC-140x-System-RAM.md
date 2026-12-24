# PC-140x system RAM: pointers, buffers and system variables

Summary: PC-140x system variables, BASIC pointers, buffers, variable area, reserving machine-code space.
Scope: PC-1401 (= EL-5500II), PC-1402, PC-1421 (= EL-5510), PC-1403, PC-1403H (= EL-5500III). Region overview in [PC-1401-Memory-Map.md](PC-1401-Memory-Map.md) and [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md).
Sources: FISCHEL-1401-SH, SCHULZE-1403-SPB, LAUE-1403-SH, HRAST-1403-NOTES, PC14XX-INTERNALS, POCKETTOOLS-EN, SHARPER-CLUBZEITSCHRIFT-02-1986, FFXX68-EXTROM09, ROM:pc1401, ROM:pc1403, ROM:pc1421
Status: cited; ROM-verified: the small system RAM and the PC-1403 rows that cite the ROM disassembly's reviewed ranges (FF00–FF1F, FF2C–FF3C, FF40–FF65, FF71–FF8F, FF94–FFAA, FFAC–FFBF, internal RAM 35/36); entries marked "ROM" in the last column are also referenced by `LIDP` in the ROM dumps (the meaning is from the book unless stated).

Pointers are 2 bytes, **low byte first** [S:FISCHEL-1401-SH p.47] [S:SCHULZE-1403-SPB p.206]. Fischel's authors
give decimal addresses; they are converted here. "ROM" in a source column means the address appears as an `LIDP`
operand in the dump, which confirms that the system uses it, not what it means.

## Common rules

| Item | PC-1401/1402 | PC-1421 | PC-1403/1403H | Source |
|---|---|---|---|---|
| fixed variable `X` / `X$` (8 bytes) | 48A0 − 8·ASC(X) (decimal 18592 − 8·ASC) | 4850 − 8·ASC(X) | FDE0 − 8·ASC(X) (decimal 64992 − 8·ASC) | [S:FISCHEL-1401-SH p.17] [S:LAUE-1403-SH p.17] [ROM:pc1401/cpu-1401.rom@0478] [ROM:pc1421/cpu-1421.rom@0478] [ROM:pc1403/introm.bin@0490] |
| fixed variable block | 45D0 (Z) – 469F (A) | 4580 – 464F | FB10 (Z) – FBDF (A) | same |
| string in a fixed variable | byte 0 = F5, bytes 1–7 = up to 7 characters, padded with 00 | | same | [S:FISCHEL-1401-SH p.18-19] [S:LAUE-1403-SH p.26] |
| BASIC start pointer → | the FF start marker; first line one byte later | | same | [S:FISCHEL-1401-SH p.54] [S:SCHULZE-1403-SPB p.148] |
| `NEW` | writes FF behind the start marker and sets end = start + 1; the old program stays in RAM | | same | [S:FISCHEL-1401-SH p.20] [S:SCHULZE-1403-SPB p.148] |
| Reserving machine-code space | set the start pointer higher (low/high byte), then `NEW` | | `POKE &FF01,…` then `NEW` | [S:FISCHEL-1401-SH p.54] [S:PC14XX-INTERNALS] [S:POCKETTOOLS-EN p.38] |

Example for the PC-1403: in RUN mode type `POKE &FF01,&30,&E8` (ENTER), switch to PRO mode, type `NEW` (ENTER). This moves the BASIC start from E030 to E830 and leaves E030–E82F
(2 KB) free; MEM drops from 6878 to 4830 [S:PC14XX-INTERNALS]. Typed as one line, `POKE &FF01,&30,&E8: NEW`
gives ERROR 1: a direct command takes one statement only [HW:2026-11-30 maintainer's SC61860 machines].

## PC-1401 / PC-1402 (system area 46A0–47FF)

Saretz's list [S:FISCHEL-1401-SH p.78-80] was made on an old-ROM PC-1401 [S:FISCHEL-1401-SH p.44]; Gindhart's and
Birkicht's pages do not say which version.

| Address | Size | Meaning | Source |
|---|---|---|---|
| 46A0 | 8 | BCD value used by the CPU ROM's register-save routines (meaning unknown) | [ROM:pc1401/cpu-1401.rom@0434] |
| 46A8 | 8 | BCD value; sits where the PC-1403 ROM uses FFE8 (memory M), so probably M (unverified) | [ROM:pc1401/cpu-1401.rom@03F2] |
| 46B5 | 2 | pointer to just before the last executed statement | [S:FISCHEL-1401-SH p.78] ROM |
| 46B8 | 1 | printer: 0 = connected and on, 15 = off or absent | [S:FISCHEL-1401-SH p.46-47] ROM |
| 46B9 | 2 | pointer into the input/output buffer | [S:FISCHEL-1401-SH p.78] ROM |
| 46BD | 1 | 4 = printer on, else 0 | [S:FISCHEL-1401-SH p.47] ROM |
| 46C0 | 1 | F5: the password is stored like a string variable | [S:FISCHEL-1401-SH p.49] [EMU:c1401-pass] |
| 46C1 | 7 | password characters (Gindhart: 46C1–46C8), 00 after them | [S:FISCHEL-1401-SH p.49] [S:FISCHEL-1401-SH p.23] [EMU:c1401-pass] |
| 46D7 | 1 | PRINT=LPRINT flag: 8 = on, 0 = off (Saretz p.78); "any value ≥ 58" (Saretz p.47); `POKE 18135,58` / `,0` (Birkicht) | [S:FISCHEL-1401-SH p.78] [S:FISCHEL-1401-SH p.47] [S:FISCHEL-1401-SH p.40] ROM |
| 46D8 | 1 | WAIT interval flag: 2 = on, 6 = off; the later ROM: 06 after a cold start and still 06 after `WAIT 10` (meaning open) | [S:FISCHEL-1401-SH p.78] ROM [EMU:c1401-inspector] |
| 46D9 | 1 | password protection: 32–63 on, 0–31 off (bit 5); Gindhart reads 40 / 8; the later ROM: 08 after a cold start, `PASS "AB"` sets bit 5 (28), `PASS "AB"` again clears it (08) and leaves 46C0–46C7 | [S:FISCHEL-1401-SH p.78] [S:FISCHEL-1401-SH p.23] ROM [EMU:c1401-pass] |
| 46DC | 2 | ROM address of the last executed statement (Saretz prints "18140 L / 18140 H") | [S:FISCHEL-1401-SH p.78] |
| 46E1 | 2 | **BASIC start pointer**; default 3800 (PC-1401), 2000 (PC-1402) | [S:FISCHEL-1401-SH p.51] [S:FISCHEL-1401-SH p.78] [ROM:pc1401/bas-1401.rom@8A7F] |
| 46E3 | 2 | **BASIC end pointer** (→ FF end marker); typing lines changes only it, the markers and the lines of 46E1–46FF | [S:FISCHEL-1401-SH p.51] [S:FISCHEL-1401-SH p.79] ROM [EMU:c1401-program-pointers] |
| 46E5 | 2 | WAIT duration: `WAIT 10` stores 000A | [S:FISCHEL-1401-SH p.51] ROM [EMU:c1401-inspector] |
| 46EB | 2 | address of the last used fixed variable; the later ROM keeps the address − 1 (4697 after `PRINT A`, A at 4698) | [S:FISCHEL-1401-SH p.79] ROM [EMU:c1401-inspector] |
| 46EE | 2 | address of the variable last read by INPUT; the later ROM keeps the address − 1 (468F after `INPUT B`) | [S:FISCHEL-1401-SH p.79] ROM [EMU:c1401-inspector] |
| 46F3 | 1 | FOR level: 6, 24, 42, 60, 78, 96 = 0…5 open loops; 00 until a program runs; 18 inside one loop | [S:FISCHEL-1401-SH p.79] ROM [EMU:c1401-inspector] |
| 46F4 | 1 | GOSUB level: 104, 106, … 124 = 0…10; 00 until a program runs; 6C two levels deep, the return addresses at 6068 and 606A | [S:FISCHEL-1401-SH p.79] ROM [EMU:c1401-inspector] |
| 46F9 | 1 | USING: digits before the point | [S:FISCHEL-1401-SH p.79] |
| 46FA | 1 | USING: digits after the point, +1 | [S:FISCHEL-1401-SH p.79] |
| 46FB | 1 | USING: string width | [S:FISCHEL-1401-SH p.79] |
| 46FC | 2 | **lowest variable address**: start of arrays and two-letter variables; 45D0 when there are none; MEM is computed from it | [S:FISCHEL-1401-SH p.51] [S:FISCHEL-1401-SH p.79] ROM |
| 46FE | 2 | start address of the BASIC program ("first statement"); on the later ROM 3803 after a cold start of a PC-1401 and still 3803 after lines are typed and RUN, so not the program's start there (meaning open) | [S:FISCHEL-1401-SH p.79] ROM [EMU:c1401-program-pointers] |
| 4700 | 2 | cursor address after BREAK or error | [S:FISCHEL-1401-SH p.79] ROM |
| 4702 | 2 | address of the next statement after BREAK (for CONT) | [S:FISCHEL-1401-SH p.79] ROM |
| 4704 | 2 | address where an error occurred | [S:FISCHEL-1401-SH p.79] |
| 4706 | 5 × 18 | FOR stack, loops 1–5 at 4706, 4718, 472A, 473C, 474E; each: loop-variable address (2), end value (7, BCD as a fixed variable without byte 7), STEP (7), address after the FOR (2) | [S:FISCHEL-1401-SH p.79-80] |
| 4760 | 19 | USING format string (Saretz: "18 bytes", 18272–18290) | [S:FISCHEL-1401-SH p.80] |
| 47B0 | 80 | input/output buffer (Saretz 18352–18431; Gindhart 18351–18430) | [S:FISCHEL-1401-SH p.80] [S:FISCHEL-1401-SH p.24] [ROM:pc1401/cpu-1401.rom@026C] |
| 6068 | 20 | GOSUB return addresses 1–10 (in the display RAM) | [S:FISCHEL-1401-SH p.80] |

The FOR and GOSUB "levels" are the low bytes of stack pointers: 46F3 = 06 + 18·n points into 4706… (page 47), and
46F4 = 68 + 2·n into 6068… (page 60) (derived from the values above).

PC-1402: same system area; only the BASIC start differs (2000) [S:POCKETTOOLS-EN p.38] [ROM:pc1401/bas-1401.rom@8AD3].

## PC-1421 differences

| Address | Size | Meaning | Source |
|---|---|---|---|
| 4580 | 208 | fixed variables Z…A (moved down by 80 bytes) | [ROM:pc1421/cpu-1421.rom@0478] [S:SHARPER-CLUBZEITSCHRIFT-02-1986 p.30] |
| 4650–468F | 64 | eight 8-byte BCD work cells of the financial routines (4650, 4658, … 4688); they do not hold the financial values. Solver for n, i, PV, FV, PMT: 4650 (1+i)^−n, 4658 i as a fraction, 4660 (1 − v)/i, 4678 1+i, 4680 f(i), 4688 f′(i). AMRT: 4660 payment number, 4668 PRN, 4670 INT, 4678 BAL. ACC: 4680 SPRN, 4688 SINTE. Between Ni and CFi 4660 holds the count | [ROM:pc1421/bas-1421.rom@933D] [ROM:pc1421/bas-1421.rom@959D] [ROM:pc1421/bas-1421.rom@99D5] |
| 4690 | 1 | flags of the solvers: b0 BREAK seen, b1 i = 0, b2 IRR starts from a guess, b3 the solver runs for IRR, b4 the cash-flow array exists; rate search: b5 last round, b6 restarted once, b7 found | [ROM:pc1421/bas-1421.rom@9638] [ROM:pc1421/bas-1421.rom@9A4F] [ROM:pc1421/bas-1421.rom@D921] |
| 4691 | 1 | rate search: high nibble the phase (3, 2, 1), low nibble the rounds left (15 per phase) | [ROM:pc1421/bas-1421.rom@9638] |
| 4692 | 1 | number of the last cash flow (0–13h) | [ROM:pc1421/bas-1421.rom@983B] |
| 4693, 4694 | 2 | loop index; token or operator being worked on | [ROM:pc1421/bas-1421.rom@A6EB] |
| 4695 | 1 | b0: MU (1) or MAR (0) was used last; b1 which of the two is being computed; b2 sign of BAL; b3, b4 target of an assignment: NI both, CFI b4 | [ROM:pc1421/bas-1421.rom@9DC5] [ROM:pc1421/bas-1421.rom@99D5] [ROM:pc1421/bas-1421.rom@D637] |
| 4696–4699 | 4 | text pointer of COMP (4696/4697), cash-flow index (4698), internal RAM 33 kept while CAL mode is left (4699) | [ROM:pc1421/bas-1421.rom@A423] [ROM:pc1421/bas-1421.rom@C717] |
| 46A0–47FF | | as PC-1401 (the ROM uses the same addresses: 46B8, 46D7–46D9, 46E1, 46E3, 46FC, 4700, 47B0 …) | [ROM:pc1421/bas-1421.rom@8AAE] |

The financial values are ordinary BASIC variables below 4580, created on first use and dropped by `CLEAR` and `RUN`.
Their first name byte is the token, the second 00: n 6E, i 69, CST EA, SEL EB, MAR EC, MU ED, PV EE, FV EF, PMT F0,
NPV F1, IRR F2, PRN F3, INTE F4, BAL F5, SPRN F6, SINTE F7. The cash flows are one array, name bytes F9 80, of 20
numbers; byte 7 of each holds its repeat count Ni [ROM:pc1421/bas-1421.rom@A18B] [ROM:pc1421/bas-1421.rom@A302].

Sharper's MEM-saving routine uses 46FC = 17792 (4580) for the "PC-1421/22" and 17872 (45D0) for the PC-1401/02
[S:SHARPER-CLUBZEITSCHRIFT-02-1986 p.30].

## PC-1403 / PC-1403H

Main list: Schulze [S:SCHULZE-1403-SPB p.205-210]. Hrast's handwritten "important addresses" [S:HRAST-1403-NOTES p.12]
and the compiled PC14XX notes [S:PC14XX-INTERNALS] agree where they overlap. Addresses below FB10 move with the RAM
size; FB10 and above are fixed (see [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#ram-placement)).

### Small system RAM (RAM base + 00 … 2F)

| Address (8 KB / 32 KB) | Size | Meaning | Source |
|---|---|---|---|
| E000 / 8000 | 6 | signature 20 21 22 23 24 25, written by ALL RESET and checked at every power-on; missing: the ROM looks for a packed image (signature 10–15, left by MEM_PACK_OFF, bank 0A 45DF), else shows `MEMORY ALL CLEAR O.K.?` | [ROM:pc1403/extrom0a.bin@41AD] [ROM:pc1403/extrom0a.bin@4181] [ROM:pc1403/extrom0a.bin@4221] |
| E006 / 8006 | 32 | copy of FF00–FF1F (base + 6 + n = FF00 + n); checked at power-on (RAM size, FF00 b0, FF11, FF15, FF1C, FF1E) and copied back to FF00–FF1F, so a `POKE` there has no lasting effect | [ROM:pc1403/extrom0a.bin@417C] [ROM:pc1403/extrom0a.bin@4136] [S:SCHULZE-1403-SPB p.204] |
| E007 / 8007 | 2 | copy of the BASIC start pointer FF01 | [S:SCHULZE-1403-SPB p.206] [ROM:pc1403/extrom0a.bin@41F2] |
| E009 / 8009 | 2 | copy of the BASIC end pointer FF03 | [S:SCHULZE-1403-SPB p.206] [ROM:pc1403/extrom0a.bin@4243] |
| E00B / 800B | 2 | copy of the MERGE pointer FF05 | [S:SCHULZE-1403-SPB p.207] |
| E00F / 800F | 8 | copy of the password FF09–FF10 | [S:SCHULZE-1403-SPB p.207] |
| E017, E01B, E022, E024, E025 | | copies of FF11, FF15, FF1C, FF1E, FF1F, read by the power-on check | [ROM:pc1403/extrom0a.bin@4114] [ROM:pc1403/extrom0a.bin@4185] |
| E026 / 8026 | 10 | cleared by ALL RESET with the rest of base + 00…2F | [ROM:pc1403/extrom0a.bin@41AD] |
| E030 / 8030 | 1 | FF: start marker of the BASIC area | [S:LAUE-1403-SH p.18] [ROM:pc1403/extrom0a.bin@41DA] |

Power-on check (bank 0A 417C): a changed RAM-size code (copy of FF1F) gives the prompt; copy of FF00 b0 set: short
check only (FF11 = 01, or FF1C = FB10); else FF15 b5 and b7 must be clear and the copy of FF1E must be A5 or 5A (5A
also keeps the RND seed), with the A5 marker intact in internal RAM 20–27; then the copy is validated (pointers, the
two FF markers, the array chain ending at FB0F) and installed. Any failure ends at `MEMORY ALL CLEAR O.K.?`
[ROM:pc1403/extrom0a.bin@417C] [ROM:pc1403/extrom0a.bin@4329].

### Large system RAM (FB10–FFFF)

| Address | Size | Meaning | Source |
|---|---|---|---|
| FB10 | 208 | fixed variables Z…A | [S:SCHULZE-1403-SPB p.205] [S:LAUE-1403-SH p.17] ROM |
| FC00 | 2 | ROM version bytes written by `CALL &1FD0` (FC00 from bank 09, FC01 from bank 0B; 1 = 0223, 2 = 0229, 3 = 0233). FC00–FC14 is also the number-to-text buffer of `PRINT#` to the CE-140F: 1C53 writes `+d.dddE+dd` there (FC00–FC13 spaces, FC14 = 00), overwriting the version bytes | [S:SCHULZE-1403-SPB p.205] [ROM:pc1403/introm.bin@1FD0] [ROM:pc1403/introm.bin@1C53] [ROM:pc1403/extrom0a.bin@68FB] |
| FC00 | 58 | during a matrix operation: the caller's internal RAM 06–3F (CAL mode: 56 bytes, 10–47); overwrites the version bytes | [ROM:pc1403/extrom0b.bin@5F78] [ROM:pc1403/extrom0b.bin@5F89] |
| FC3B | 1 | matrix operation code 00–10 (see [PC-1403-Matrix-Routines.md](PC-1403-Matrix-Routines.md)) | [ROM:pc1403/extrom0b.bin@5E47] |
| FC40 | 8 | matrix scalar n, or the determinant after det (FC40–FC47; the PC14XX notes say 12 bytes) | [ROM:pc1403/extrom0b.bin@6846] [S:PC14XX-INTERNALS] |
| FC48 | 4 × 2 | pointers to the matrices of the running operation: first, second, work matrix 1, work matrix 2 (each to the entry's length low byte) | [ROM:pc1403/extrom0b.bin@5BFC] |
| FC50 | 176 | "probably for disk operations" (unverified) | [S:PC14XX-INTERNALS] |
| FD60 | 24 | display buffer: character codes of the 24 positions shown (Schulze: FD60–FD78) | [S:SCHULZE-1403-SPB p.205] [S:PC14XX-INTERNALS] ROM |
| FE06 | 5 × 18 | FOR stack, loops 1–5 at FE06, FE18, FE2A, FE3C, FE4E; each: +0 loop-variable address − 1 (2, low first), +2 end value (7: float bytes 0–6, the guard byte dropped), +9 STEP (7; 1 without STEP), +16 address of the byte before the statement after the FOR (2, low first: the `:`, the next line's length byte or the CR) | [S:SCHULZE-1403-SPB p.205-206] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom08.bin@70ED] |
| FE00 | 9 | CAL mode: FE00 + n = parentheses opened at operand level n (n = 0–8) | [ROM:pc1403/introm.bin@04FD] [ROM:pc1403/introm.bin@058B] |
| FE20 | 7 × 8 | CAL mode: pushed operands, level n at FE20 + 8·(n − 1), n = 1–7; the top of the stack is floatY, so 8 levels in all, (36) low nibble counts them. The operator still pending on a pushed number is kept in its byte 1, b0–b2. Shares the memory of the FOR stack | [ROM:pc1403/introm.bin@050E] [ROM:pc1403/introm.bin@054A] |
| FE60 | 78–80 | string buffer: strings, PRINT and USING format (Schulze FE60–FEAD, PC14XX FE60–FEAF) | [S:SCHULZE-1403-SPB p.206] [S:PC14XX-INTERNALS] |
| FEB0 | 80 | input/output buffer: every key typed; the interpreter reads direct commands from here | [S:SCHULZE-1403-SPB p.206] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/introm.bin@03A2] |
| FF00 | 1 | flags: b0 program locked for good by `PASS "w";` (see [below](#a-program-in-ram-what-the-rom-keeps-emulator)): CSAVE M, CLOAD, CLOAD M and CLEAR in a program give ERROR 1, RUN keeps the arrays, CE-140F LOAD and SAVE do nothing, MEM_PACK_OFF refuses (error 9), the power-on check is short; b1/b2 = 16 KB / 8 KB packed image; b4 set at every cold start; b6 INPUT# running | [ROM:pc1403/extrom0a.bin@4190] [ROM:pc1403/extrom0a.bin@5734] [ROM:pc1403/extrom0a.bin@4705] [ROM:pc1403/extrom0a.bin@4221] [ROM:pc1403/extrom0a.bin@5E96] |
| FF01 | 2 | **BASIC start pointer** (→ FF marker); default RAM base + 30 (E030 / 8030) | [S:SCHULZE-1403-SPB p.206] [S:LAUE-1403-SH p.20] ROM |
| FF03 | 2 | **BASIC end pointer** (→ FF end marker) | [S:SCHULZE-1403-SPB p.206] [S:LAUE-1403-SH p.20] ROM |
| FF05 | 2 | MERGE pointer: start of the last merged program block | [S:SCHULZE-1403-SPB p.206-207] ROM |
| FF07 | 2 | **variable pointer**: start of the most recently created array or two-letter variable; FB10 when none | [S:SCHULZE-1403-SPB p.207] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom0a.bin@45BD] |
| FF09 | 8 | password: FF09 = F5, FF0A–FF10 up to 7 characters (one 00 after a shorter one) | [S:SCHULZE-1403-SPB p.207] [S:LAUE-1403-SH p.26] |
| FF11 | 1 | state of the variable area at power-on: 01 valid (ALL RESET sets it), 00 clear the variables, other values below 80 move the variable area (FF1C), 80 or more: `MEMORY ALL CLEAR O.K.?` (Hrast: 128 = prompt pending) | [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom0a.bin@41D2] [ROM:pc1403/extrom0a.bin@432F] [ROM:pc1403/extrom0a.bin@4435] |
| FF12 | 1 | flags: b3 PRINT=LPRINT (Schulze: 8 on, 0 off); b2 output goes to the printer; b0 set: a failed 11-pin select is not reported; b7 the program has merged blocks (FF05 above the start); b6 set while a value is formatted that does not go to the printer, tested only by an unused routine; b5 tested with b2 before a printer line and cleared, but no instruction sets it | [S:SCHULZE-1403-SPB p.207] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom09.bin@4D3A] [ROM:pc1403/extrom09.bin@494E] [ROM:pc1403/extrom0a.bin@6312] [ROM:pc1403/introm.bin@11F1] [ROM:pc1403/extrom09.bin@4FC9] [ROM:pc1403/extrom09.bin@4C63] |
| FF13 | 1 | flags: b2 set = `WAIT` without argument, PRINT stops until ENTER (also set by RUN); `WAIT n` clears it and stores n in FF47; b1 the next READ must search for a DATA statement first (set by RESTORE and at the start); b3 the A() extension beyond Z exists; b4 floatX holds a pending HEX result, turned back into its value (CHK_FF13B4 → DECI) as soon as it is used; b6, b7 cleared with the arrays; b5 set by the evaluator entry 0B28 (meaning not traced). Hrast: bit value 4 = WAIT (Schulze p.207 reads 2 as "off", 6 as "on") | [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom09.bin@5ADD] [ROM:pc1403/extrom0a.bin@472F] [ROM:pc1403/extrom0a.bin@5356] [ROM:pc1403/introm.bin@0B28] [ROM:pc1403/extrom08.bin@740D] [ROM:pc1403/extrom08.bin@7392] [ROM:pc1403/extrom08.bin@4A4D] |
| FF14 | 1 | password protection active when bit 5 (32) is set | [S:SCHULZE-1403-SPB p.208] [S:LAUE-1403-SH p.26-27] ROM |
| FF15 | 1 | power-on check flags: 10 after ALL RESET; b4 clear = pointers of a packed image still A0 pages low; b5, b6 or b7 set = prompt | [ROM:pc1403/extrom0a.bin@41D9] [ROM:pc1403/extrom0a.bin@4192] [ROM:pc1403/extrom0a.bin@432F] |
| FF16 | 1 | mode: 0 BASIC, 64 TEXT (b6), 128 Japanese mode (b7: codes A0–DF show and print as katakana; `POKE &FF16,128` sets it on an export PC-1403H, see [katakana input](PC-140x-Keyboard.md#katakana-input-pc-1403--pc-1403h)); every start drives OUT5 high, then clears b7 when IA8 follows it and sets b7 when IA8 stays low (0F3B, called from the common end of every cold start, is the ROM's only writer of b7). A PC-1403H (export) reads `PEEK &FF16` = 00 after power-on: the OUT5–IA8 link is present there, and the ROM sets b7 only on units without it | [S:SCHULZE-1403-SPB p.208] [S:HRAST-1403-NOTES p.12] [HW:2026-12-01 PC-1403H] [HW:2026-12-24 PC-1403H] [ROM:pc1403/introm.bin@0F3B] [ROM:pc1403/extrom0a.bin@4138] [ROM:pc1403/extrom0a.bin@4A9C] [ROM:pc1403/extrom09.bin@4B90] |
| FF1A | 2 | BASIC start (base + 30), set with FF01 by ALL RESET (use not traced) | [ROM:pc1403/extrom0a.bin@41E2] |
| FF1C | 2 | top of the variable area (FB10); at power-on an old value other than FB10 makes the ROM move arrays and variables to FB10 | [ROM:pc1403/extrom0a.bin@45B4] [ROM:pc1403/extrom0a.bin@4447] [ROM:pc1403/extrom0a.bin@4114] |
| FF1E | 1 | power-off marker: its copy must read A5 or 5A at power-on (5A also keeps the RND seed); cleared at start (Hrast: saved stack pointer R) | [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom0a.bin@4198] [ROM:pc1403/extrom0a.bin@4131] |
| FF1F | 1 | RAM-size code from the probe: 01, 02, 04, 08, 10 = 2, 4, 8, 16, 32 KB; converted to the RAM base F8/F0/E0/C0/80 | [ROM:pc1403/extrom0a.bin@4507] [ROM:pc1403/introm.bin@1173] |
| FF2C | 2 | RESTORE/READ pointer | [S:SCHULZE-1403-SPB p.208] ROM |
| FF2E | 2 | address − 1 of the data of the last variable assigned by LET, READ or an implicit assignment (Schulze: the last used fixed variable; the ROM notes any variable) | [S:SCHULZE-1403-SPB p.208] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom08.bin@64A1] |
| FF30 | 1 | kind of that variable: 88 (136) number, 00 fixed string (A$–Z$, A$(n): F5 + 7 characters), else the element size of a two-letter or array string | [S:SCHULZE-1403-SPB p.208] [ROM:pc1403/extrom08.bin@64A1] |
| FF31 | 2 | address − 1 of the variable last read by INPUT or AREAD | [S:SCHULZE-1403-SPB p.208] [S:HRAST-1403-NOTES p.12] ROM |
| FF33 | 1 | room of the string variable a pending INPUT or AREAD fills (0 = fixed variable, F5 + 7 characters) | [ROM:pc1403/extrom08.bin@651C] |
| FF34 | 1 | low byte (page FE) of the start of the text in the input buffer: the start of the line being tokenized, or the end of the INPUT prompt where the entry begins | [ROM:pc1403/extrom08.bin@6E0E] [ROM:pc1403/extrom08.bin@5A4E] [ROM:pc1403/extrom08.bin@651C] |
| FF35 | 1 | FOR level: 6, 24, 42, 60, 78, 96 = 0…5; low byte of the pointer FE06 + 12h·n (06 empty, 60 full). Every FOR takes a new level, also for a variable with an open loop | [S:SCHULZE-1403-SPB p.209] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/extrom08.bin@70ED] |
| FF36 | 1 | GOSUB level: low byte of the pointer FFAC + 2·n: AC (172) = empty (RETURN gives ERROR 5), AE = 1 … C0 (192) = 10 levels, full. Schulze's "172 = 1" is one off | [S:SCHULZE-1403-SPB p.209] [ROM:pc1403/extrom08.bin@7338] [ROM:pc1403/extrom08.bin@70AE] |
| FF37 | 1 | evaluator value-stack pointer, low byte in page FD: C0 empty, 8 slots of 8 bytes (FDC0–FDFF) | [ROM:pc1403/extrom08.bin@5BF3] [ROM:pc1403/extrom08.bin@48E6] |
| FF38 | 1 | evaluator operator-stack pointer, low byte in page 30: 40 empty (3040–304F). Codes on that stack: 2B + 2D − 2A * 2F / 5E ^ 83 ROT, 3C < 3D = 3E > 61 >= 62 <= 63 <>, 64/65 unary + −, A1 AND, A2 OR, 21 XOR (token EF A1), function tokens, 00–03 EOF DSKF LOF LOC; binding classes, tightest first: 01 MDF REC POL DECI HEX, 02 other functions, 03 ^ ROT (right to left), 04 signs, 05 * /, 06 + −, 07 relations, 08 AND OR XOR, 09 `)` `,`, 0A `(` | [ROM:pc1403/extrom08.bin@5BF3] [ROM:pc1403/extrom08.bin@48E6] [ROM:pc1403/extrom08.bin@5F24] |
| FF39 | 1 | string buffer pointer: low byte (page FE) of the next free byte; 60 = empty, the buffer is FE60–FEAF | [ROM:pc1403/introm.bin@0B3E] [ROM:pc1403/extrom08.bin@4D7F] |
| FF3A | 1 | argument count of the function being evaluated (commas + 1; 01 at the start) | [ROM:pc1403/extrom08.bin@5BF3] [ROM:pc1403/extrom08.bin@5DEE] |
| FF3B | 1 | character code of the last DEF key used | [S:SCHULZE-1403-SPB p.209] |
| FF3C | 1 | evaluator byte-stack pointer: low byte (page 30) of the next free byte; 50 = empty (stack from 3050). Holds the second name byte of an array while its subscripts are evaluated | [ROM:pc1403/introm.bin@0B4D] [ROM:pc1403/introm.bin@0BEE] |
| FF40 | 1 | USING: b3 = `^` in the mask (E notation) | [ROM:pc1403/extrom09.bin@52C4] |
| FF41 | 1 | USING: integer columns, the sign included (at most 11; 2 with `^`). Schulze: digits before the point | [S:SCHULZE-1403-SPB p.209] [ROM:pc1403/extrom09.bin@52C4] |
| FF42 | 1 | USING: decimals + 1, the point counted (0 = no point). Schulze: digits after the point | [S:SCHULZE-1403-SPB p.209] [ROM:pc1403/extrom09.bin@52C4] |
| FF43 | 1 | USING: width of the `&` (string) field. The mask parser writes FF40–FF42 only when the mask has a numeric field and FF43 only when it has an `&` field; an empty mask clears all four (all 0 = no USING). The number and string formatter reads them | [S:SCHULZE-1403-SPB p.209] [ROM:pc1403/extrom09.bin@52C4] [ROM:pc1403/extrom09.bin@4FD4] |
| FF46 | 1 | stack level R + 2 stored by the arithmetic prologue (02CE, the level of the routine that called it); the calculation-error exit 0D60 reloads R from it, so ERROR 2 returns from the whole calculation | [ROM:pc1403/introm.bin@02CE] [ROM:pc1403/introm.bin@0D60] |
| FF47 | 2 | WAIT interval n (0–65535), the PRINT pause in ticks of 16.95 ms | [S:SCHULZE-1403-SPB p.209] [S:PC14XX-INTERNALS] [ROM:pc1403/extrom09.bin@5ADD] |
| FF49 | 2 | X saved for the error exit of the I/O routines (FF51 := the caller's stack level) | [ROM:pc1403/introm.bin@0AC9] |
| FF4F | 1 | last array subscript of the element being located: the column c of A(r,c), or the only subscript; read with FF50 by the array lookup at 178C. DIM stores it as dimension byte +1 (Hrast's note, hard to read, gives "cursor/display coordinates") | [ROM:pc1403/introm.bin@1A33] [ROM:pc1403/introm.bin@178C] [S:HRAST-1403-NOTES p.12] |
| FF50 | 1 | first array subscript, the row r of A(r,c); 0 for a one-dimensional array. DIM stores it as dimension byte +2: `DIM B(1,2)` gives 02 01 08 (c, r, element size) [EMU:c1403-matrix] | [ROM:pc1403/introm.bin@1A4A] [ROM:pc1403/introm.bin@178C] |
| FF52 | 1 | shift register of the byte being sent on the 11-pin port: select code, CE-126P data byte, CE-140F byte (Schulze p.209 reads it as "printer: 0 on, 15 off") | [ROM:pc1403/extrom09.bin@4A13] [ROM:pc1403/extrom0a.bin@6317] [ROM:pc1403/extrom0a.bin@659C] [ROM:pc1403/extrom0a.bin@667A] |
| FF53 | 1 | column (00–4F) in the input buffer while a PRINT/LPRINT line is built | [ROM:pc1403/extrom09.bin@4F3D] |
| FF54 | 1 | key flags: b0 key held, b1 auto-repeat allowed, b2 blink the cursor, b3 no repeat (the release is reported to bank 08), b4 the cursor block is shown (blink phase) | [ROM:pc1403/introm.bin@149A] [ROM:pc1403/introm.bin@14BF] [ROM:pc1403/extrom09.bin@450E] |
| FF55 | 1 | input-line state: b0 a result is shown; b1 an error is shown (most keys ignored; probable); b2 a program line is in the input buffer for editing (after ↑/↓, BREAK or an error); b5 a line is being edited or an entry typed (cursor on); b6 the line is not a plain number (a function key then does not apply to it at once) | [ROM:pc1403/extrom08.bin@6043] [ROM:pc1403/extrom08.bin@6161] [ROM:pc1403/extrom08.bin@5B7E] [ROM:pc1403/extrom08.bin@5B14] [ROM:pc1403/extrom08.bin@65CD] |
| FF57 | 1 | peripheral flags: b0 cut instead of round, once (the rounding routine 033C clears it; bank 08 sets it at 5302 and 5604); b2 CE-126P ready (select 0F answered, then select 20 and data byte 0F sent); b3 a serial device answered; b4 the serial device reports its port open; b5 serial device error (ERROR 8); b6 conversion mode of the tokenizer (`.` no abbreviation, lines cut at 78 bytes), set only by the PC-1425 re-tokenizer at 699C, which nothing reaches on the PC-1403 | [ROM:pc1403/introm.bin@033C] [ROM:pc1403/extrom08.bin@5302] [ROM:pc1403/extrom08.bin@5604] [ROM:pc1403/extrom09.bin@4B43] [ROM:pc1403/extrom09.bin@4BA8] [ROM:pc1403/extrom08.bin@699C] |
| FF58 | 2 | program pointer at the end of the last finished statement; ERROR and BREAK messages take the line number from it, ↑/↓ put the cursor there | [ROM:pc1403/extrom08.bin@66ED] [ROM:pc1403/extrom08.bin@5B7E] |
| FF5E | 1 | key code stored by `CALL &14BF` / `CALL &149A` | [S:SCHULZE-1403-SPB p.209] [S:SCHULZE-1403-SPB p.214] ROM |
| FF65 | 2 | where a halted program stopped (BREAK, STOP, BRK key, single step, TRON); CONT and ↓ continue from it | [ROM:pc1403/extrom08.bin@6598] [ROM:pc1403/extrom08.bin@6658] |
| FF69 | 2 | cursor position at ERROR | [S:SCHULZE-1403-SPB p.209] |
| FF6B | 1 | flags: b0 handakuten next, b1/b2 one/two consonants of a romaji syllable pending, b3 voicing mark keyed (all katakana input); b4 the key starts a new syllable; b7 the text expander ends at the address in FF6C (set) or at CR (clear) | [ROM:pc1403/extrom0b.bin@55B9] [ROM:pc1403/extrom08.bin@62A2] [ROM:pc1403/extrom08.bin@6AF0] |
| FF6C | 2 | pointer to the end of the display string (secondary source) | [S:FFXX68-EXTROM09] ROM |
| FF70 | 1 | low byte of the free place in the romaji buffer: C8 empty … CB full | [ROM:pc1403/extrom0b.bin@562D] |
| FF71 | 1 | P only, kept there by the far call on the way in and on the way back (the bank is on the bank stack) | [ROM:pc1403/introm.bin@1D84] |
| FF72 | 2 | pointer of the far-call bank stack (address of its last byte); FF73 when empty. Frames of 3 bytes from FF74 up: the old 3C00 value, then the caller's return address. Only 7 frames fit (FF74–FF88): an 8th ends on the flag byte FF8B, a 9th overwrites the jump at FF8C; nothing checks the depth | [ROM:pc1403/extrom0a.bin@4201] [ROM:pc1403/introm.bin@1D84] |
| FF8B | 1 | b0 SHIFT lock (control value 16); b1 the logarithm is multiplied by the power's exponent (operator `^`, 575B); b2 a RENUM scan is running (errors then show as ERROR n IN line) | [ROM:pc1403/extrom08.bin@4F56] [ROM:pc1403/extrom08.bin@575B] [ROM:pc1403/extrom08.bin@7ED4] [ROM:pc1403/extrom08.bin@694F] |
| FF8C | 3 | jump `JP 40jj` (79 40 jj) that the far call builds and `CALL`s to enter the bank | [ROM:pc1403/introm.bin@1D84] [ROM:pc1403/introm.bin@1E2A] |
| FF8F | 1 | target bank of the far call (written by the bank-specific entries; AND 0F goes to 3C00) | [ROM:pc1403/introm.bin@1D4C] [ROM:pc1403/introm.bin@1DAD] |
| FF93 | 1 | CAL display format: b0 FIX, b1 SCI, b2 ENG (none: floating), high nibble the TAB decimals | [ROM:pc1403/extrom0b.bin@4716] [ROM:pc1403/extrom0b.bin@4AF2] |
| FF94 | 1 | scratch flags of the 11-pin and CE-140F code: b0 = select needs an answer (code 0F), and per command string / array mode, LFILES; b1 MERGE or whole array; b2 CHAIN; b5, b6 status or checksum byte being received, b6 also no drive; b7 a name of only "d:" | [ROM:pc1403/extrom09.bin@4A72] [ROM:pc1403/extrom0a.bin@6707] [ROM:pc1403/extrom0a.bin@6E41] [ROM:pc1403/extrom0a.bin@77A7] |
| FF95 | 1 | b7: LOAD …,R (run after loading). Schulze's bank-switch program also uses FF95 [S:SCHULZE-1403-SPB p.189]; the ROM's far call does not | [ROM:pc1403/extrom0a.bin@6E8D] [ROM:pc1403/extrom0a.bin@43CD] |
| FF96 | 1 | file number 2–7 of the current CE-140F PRINT#/INPUT# | [ROM:pc1403/extrom0a.bin@6805] |
| FF97 | 1 | drive letter of the last FILES, 58 (`X`) after start | [ROM:pc1403/extrom0a.bin@43C7] [ROM:pc1403/extrom0a.bin@780F] |
| FF98 | 2 | start of the merged program block currently in use | [S:SCHULZE-1403-SPB p.209-210] ROM |
| FF9C | 1 | serial port flags: b7 open (Schulze: 128 open, 0 closed); b6 text end received; b5 bytes caught in FFA7–FFAA; b4 LPRINT line left open by `;`; b3 tokenize the received line; b2 rest of an LPRINT line pending; b1 program line complete; b0 a variable received | [S:SCHULZE-1403-SPB p.210] [ROM:pc1403/extrom0a.bin@50D0] [ROM:pc1403/extrom0a.bin@4E45] [ROM:pc1403/extrom09.bin@57DE] [ROM:pc1403/extrom0a.bin@53AE] |
| FF9D | 1 | serial port: end-of-text code, default 1A | [S:SCHULZE-1403-SPB p.210] [ROM:pc1403/extrom0a.bin@45C2] |
| FF9E | 1 | serial port: baud rate, b0 300, b1 600, b2 1200 (01, 02, 04); default 04 | [S:SCHULZE-1403-SPB p.210] [ROM:pc1403/extrom0a.bin@4F36] |
| FF9F | 1 | serial format: b7 8 data bits, b6 parity, b5 even, b4 2 stop bits, b3 code B (else A), line end b2 CR, b1 CR LF, b0 LF; default 84 | [S:SCHULZE-1403-SPB p.210] [ROM:pc1403/extrom0a.bin@4F36] [ROM:pc1403/extrom0a.bin@45C2] |
| FFA0 | 1 | serial line width, default 27 (39); set only by CONSOLE, which the PC-1403 keyword table lacks (Schulze: characters per line, CONSOLE) | [S:SCHULZE-1403-SPB p.210] [ROM:pc1403/extrom0a.bin@45C2] [ROM:pc1403/extrom0a.bin@5100] |
| FFA1 | 1 | columns left on the current serial line | [ROM:pc1403/introm.bin@097D] [ROM:pc1403/extrom09.bin@5976] |
| FFA2 | 1 | serial transfer flags: b7 a 00 byte ends the text (string), b6 receive (LOAD, INPUT #1; else send), b3 first line | [ROM:pc1403/extrom0a.bin@4A8E] [ROM:pc1403/extrom0a.bin@4CD4] [ROM:pc1403/extrom0a.bin@4DF3] |
| FFA3 | 1 | low byte of the start of the current LPRINT item in the buffer; FFA4: low byte of its end | [ROM:pc1403/extrom09.bin@4F55] [ROM:pc1403/extrom09.bin@5AD0] |
| FFA7 | 4 | bytes still arriving after RR went off, FF after them | [ROM:pc1403/extrom0a.bin@4E37] [ROM:pc1403/extrom0a.bin@5494] |
| FFAC | 20 | GOSUB return addresses 1–10: 2 bytes each, the address before the statement after the GOSUB | [S:SCHULZE-1403-SPB p.210] [ROM:pc1403/extrom08.bin@7338] |
| FFC0 | 8 | katakana input: FFC0 length and FFC1 … codes of the syllable just converted | [ROM:pc1403/extrom08.bin@624F] |
| FFC8 | 4 | romaji letters typed, at most 3 (FFC8–FFCA), then 00 | [ROM:pc1403/extrom0b.bin@562D] |
| FFE8 | 8 | calculator memory M | [S:SCHULZE-1403-SPB p.210] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/introm.bin@040A] |
| FFF0 | 8 | last calculation | [S:HRAST-1403-NOTES p.12] |
| FFF8 | 8 | last value computed or assigned ("answer") | [S:SCHULZE-1403-SPB p.210] [S:HRAST-1403-NOTES p.12] [ROM:pc1403/introm.bin@1218] |

- Schulze writes the 2-byte entries as e.g. "65285-65286 &FF04-&FF05" for the MERGE pointer and "&FE0E-&FE15" for the
  STEP value; his decimal figures (FF05–FF06, FE0F–FE15) are taken here [S:SCHULZE-1403-SPB p.205-206].
- The FOR level byte is the low byte of a pointer into the FOR stack (FE06 + 18·n), as on the PC-1401 (derived).
  For GOSUB the ROM confirms the PC-1401 pattern: AC + 2·n for the stack at FFAC, so 172 = 0 levels and 192 = 10
  (Schulze writes 172 = 1) [ROM:pc1403/extrom08.bin@7338].
- Display memory, status bits and the bank-switch scratch at 3000–30BF are in
  [PC-1403-Memory-Map.md](PC-1403-Memory-Map.md#display-ram-and-scratch-3000-30bf).

### A program in RAM: what the ROM keeps (emulator)

In Calc-U-1403 (PC-1403H, cold boot, ENTER at `MEMORY ALL CLEAR O.K.?`) [EMU:c1403-program-pointers]:

| Event | System RAM afterwards |
|---|---|
| Cold boot, ENTER | FF01 = FF05 = 8030, FF03 = 8031, FF07 = FB10; FF09–FF10 00; FF14 = 00 |
| Lines typed in PRO mode | FF03 moves to the new end marker; FF05 stays at the start (8030); FF07 stays, also with an array present (`DIM B(5)` → FF07 = FAD9, kept when a line is added); FF14 = 08 from the first line on (bit 3, meaning unknown; `NEW` leaves it) |
| `NEW` | FF03 = start + 1; FF13 06 → 02 |
| Pointer copies at RAM base + 6 (8006 …) | written by the ROM when it stores a typed line and when it powers down (POWER OFF); a `POKE`-like write of FF03 alone is not copied while the machine waits for a key |
| Lines written into RAM by hand (FF marker, lines, FF marker), FF03 set, FF05 = start | `RUN` runs them; after POWER OFF and ON the program and FF03 are kept and the copy at 8009 matches |

So a loaded program needs FF01 (unchanged), FF03 and the two markers; FF05 = start is what typing leaves.

On the PC-1401 (Calc-U-1403, the later ROM, cold boot; it asks nothing) [EMU:c1401-program-pointers] [EMU:c1401-pass]:

| Event | System RAM afterwards |
|---|---|
| Cold boot | 46E1 = 3800, 46E3 = 3801, 46FC = 45D0, 46FE = 3803; 46C0–46C7 00, 46D9 = 08 |
| `10 PRINT 1`, `20 END` typed in PRO mode | 46E3 = 380C, the end marker; 46E1, 46FC and 46FE stay; 46E9–46EA and 46F1 change as well (meaning open) |
| `RUN` | 46E1, 46E3, 46FC and 46FE stay |
| `PASS "AB"` | 46C0 = F5, 46C1–46C2 `AB`, 00 after them; 46D9 = 28 (bit 5) |
| `PASS "AB"` again | 46D9 = 08; 46C0–46C7 stay |
| Lines written into RAM by hand (FF marker, lines, FF marker), 46E3 set (a PC-1402: from 2000) | `RUN` runs them and `LIST` lists them |

So a loaded program needs 46E1 (unchanged), 46E3 and the two markers; there is no MERGE pointer.

`CLOAD` of a BASIC file (PC-1403H, CE-126P, a tape the ROM recorded; before it `NEW`, `DIM B(5)`, `A=7`, `B(5)=3`)
[EMU:c1403-cload-writes]:

| File | What `CLOAD` writes |
|---|---|
| ID 70 (`CSAVE "A"`) | FF03 to the new end; FF05 (start), FF07 and the variables and arrays stay (`A` 7, `B(5)` 3 afterwards); FF13 bit 2 set (02 → 06); onto a program protected with `PASS "CD"`: FF14 bit 5 cleared (28 → 08), FF09–FF10 left as they were (F5 43 44 …) |
| ID 71 (`CSAVE "A","AB"`) | the same, and the password: FF09 = F5, FF0A–FF0B = 41 42, FF0C–FF10 = 00, FF14 bit 5 set (08 → 28): the program is protected at once (no `LIST`, `CSAVE` does nothing) |

`PASS "ABC"` in RUN mode with a program in memory writes FF09 = F5, FF0A–FF0C = 41 42 43, FF0D–FF10 = 00, and sets FF14
bit 5 (08 → 28); the copies at 800F … follow at once. With no program (after `NEW`) the same `PASS` gives ERROR 1 and
changes nothing [EMU:c1403-pass] [ROM:pc1403/extrom0b.bin@7890]. This matches the password layout above [S:SCHULZE-1403-SPB p.207-208] [S:LAUE-1403-SH p.26-27].

`PASS "AB";` (a `;` after the closing quote) locks the program for good: it also sets FF00 bit 0 (10 → 11), and from then
on `PASS "AB"` gives ERROR 9. The program still runs, and `RUN` keeps the arrays it would otherwise drop; `CLOAD` gives
ERROR 1, and `NEW` changes nothing [EMU:c1403-pass-lock]. By the code only `MEMORY ALL CLEAR` ends it
[ROM:pc1403/extrom0a.bin@41FA]
[ROM:pc1403/extrom0b.bin@7931] [ROM:pc1403/extrom0b.bin@78E8] [ROM:pc1403/extrom0a.bin@46FC].

## Internal RAM 30–3F

No catalogued source documents how these ROMs use 30–3F; the CPU page only says "system, do not change"
([../CPU/SC61860-Programmers-Model.md](../CPU/SC61860-Programmers-Model.md)). ROM observations:

| Fact | Source |
|---|---|
| Both ROMs address every byte 30–3F with `LP`/`LIP` (linear-sweep count, approximate) | [ROM:pc1401/bas-1401.rom@8AA6] [ROM:pc1403/extrom0a.bin@43EA] |
| Cold start clears bits 3 and 4 of (32) (`ANIM E7`) on both machines; the PC-1401 also sets (38) = A0 | [ROM:pc1401/bas-1401.rom@8AA6] [ROM:pc1403/extrom0a.bin@43EA] |
| PC-1403 cold start computes the BASIC start (RAM base + 30) into (2A, 2B) | [ROM:pc1403/extrom0a.bin@41DA] |
| PC-1403: an orderly power-off leaves A5 in (20–27); the cold start keeps its findings in (30): b0 marker missing, b1 key held at power-on, b4 RND seed kept | [ROM:pc1403/extrom0a.bin@4159] |
| When BASIC `CALL`s machine code, X (04, 05) holds the interpreter's current position in the program | [S:SCHULZE-1403-SPB p.258] |
| The BCD operation registers 10–2F are the numeric work area (used by the PC-1403 maths entry points) | [S:FFXX68-EXTROM08] |
| PC-1403 (35), the program state: b0 halted at FF65 (BREAK, STOP, BRK key, step, TRON; CONT or ↓ resumes), b1/b2 INPUT waits for a number/string, b3 PRINT waits for ENTER, b4 a program is active (running or halted), b5 BREAK requested | [ROM:pc1403/extrom08.bin@6658] |
| PC-1403 (36), the statement loop: b0 single step, b1 direct command, b2 TRON, b3 jump pending (continue at (3A-3B)), b4 start at (3A-3B), b5 END done, b6 THEN, b7 ON … GOTO | [ROM:pc1403/extrom08.bin@6658] |
| PC-1403 statement loop: (3A-3B) where the loop continues, (3C-3D) the current line number (high byte first), (38-39) the text pointer | [ROM:pc1403/extrom08.bin@6658] [ROM:pc1403/extrom08.bin@6FB6] |

In CAL mode 32–3F have other meanings:

| Byte | PC-1403 | Source |
|---|---|---|
| (32) | b1 D.MS result (not rounded), b2 exponent form, b3 HEX, b4 STAT, b5 TAB pressed, its digit awaited, b6 HYP, b7 SHIFT | [ROM:pc1403/extrom0b.bin@4623] [ROM:pc1403/extrom0b.bin@45A0] [ROM:pc1403/extrom0b.bin@4910] |
| (35) | b0 the exponent is keyed, b1 the next digit starts a new number, b2 floatX holds a value that C-CE clears first, b3 an operator is pending, b4 the decimal point is keyed | [ROM:pc1403/extrom0b.bin@48D8] |
| (36) | low nibble: operand level n (FE20); b4 a result is shown, b7 an error is shown | [ROM:pc1403/introm.bin@050E] [ROM:pc1403/extrom0b.bin@4910] [ROM:pc1403/extrom0b.bin@45A0] |
| (37) | low nibble: the pending operator, 00 + 01 − 02 × 03 ÷ 04 y^x 05 root; high nibble: the operator just keyed | [ROM:pc1403/extrom0b.bin@455D] |
| (39) | CAL code of the key (table 4508) | [ROM:pc1403/extrom0b.bin@4508] |
| (3C) | matrix mode: b7 on; b0–b2 the screen (0 X dimensions, 1 X elements, 2 Y dimensions, 3 Y elements, 4 operation menu, 5 number keyed in the menu, 6 determinant shown), b4 the columns field, b5 an error text | [ROM:pc1403/extrom0b.bin@57EE] [ROM:pc1403/extrom0b.bin@5845] |

Statistics (STAT mode) keep their sums in the variables Z = n, Y = Σx, X = Σx², W = Σxy, V = Σy, U = Σy²
[ROM:pc1403/extrom0b.bin@519E].

| Byte | PC-1421 | Source |
|---|---|---|
| (32) | as above; b6 is FIN mode, b1 and b3 are never set | [ROM:pc1421/bas-1421.rom@8C4C] |
| (3C) | b0 Ni keyed, waits for CFi; b1 p2, b2 p1 keyed; b3 the ACC sum shown is PRN (else INT), b4 an ACC result is shown; b7 an AMRT result is shown: b5 PRN, b6 INT, neither BAL | [ROM:pc1421/bas-1421.rom@8A40] [ROM:pc1421/bas-1421.rom@9153] [ROM:pc1421/bas-1421.rom@8E40] |
| (3D) | b0 COMP, b1 STO, b2 STO then `.`, b3 RCL, b4 RCL then `.`, b7 a recalled cash flow is shown | [ROM:pc1421/bas-1421.rom@8C4C] [ROM:pc1421/bas-1421.rom@8E40] |
