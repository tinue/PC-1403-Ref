# BASIC program format (RAM and tape)

Summary: How a tokenised BASIC program is stored in RAM and on tape, and the token tables.
Scope: how a tokenised BASIC program is stored in RAM and in a CSAVE file on the old series (PC-1245, PC-1250/1251/1255, PC-1252/1253), new series (PC-1260/1261/1262, PC-1350, PC-2500, PC-1401/1402, PC-1421, PC-1403/1403H, PC-1425, PC-1450, PC-1460) and extended series (PC-1360, PC-1475, PC-1280). Tape framing, IDs and checksums: [Tape-Format.md](Tape-Format.md). Token tables: [data/](data/).
Sources: SHARP-1250A-TAPE, SHARP-1260-TAPE, SHARP-1350-MLRM, ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I, BERWANGER-1360-SH, PC14XX-INTERNALS, POCKETTOOLS-EN, ROM:pc1250/bas-1250.rom, ROM:pc1350/bas-1350.rom, ROM:pc1403/extrom08.bin, ROM:pc1360/B0-1360.rom, report-cpu
Status: ROM-verified for the token tables of the models with a dump in `roms/`; line formats cited; the PC-1360 tokenizer also emulator-verified. PC-1280 and PC-1440/1445 rest on PocketTools only.

"PocketTools" means the C sources of PocketTools 2.1 (`bas2img.c`, `wav2bin.c`), a secondary source.

## The three formats at a glance

| | Old series | New series | Extended series |
|---|---|---|---|
| Models | PC-1245, 1250, 1250A, 1251, 1251H, 1252, 1253, 1255 | PC-1260/61/62, 1350, 2500, 1401/02, 1421, 1403/03H, 1425, 1450, 1460 | PC-1360/1365, 1475, 1280 |
| Line number | 2 bytes, BCD with E prefix: line XYZ = `EX YZ` | 2 bytes binary, high first | as new |
| Line length byte | none | yes, after the line number | yes |
| Line end | 00 | 0D | 0D |
| Program start / end in RAM | FF / FF | FF / FF | FF / FF |
| End on tape | F0 | FF FF | FF FF |
| Character set | own ("old") code, not ASCII | ASCII 20–7E + specials | as new |
| Keyword tokens | 1 byte, 7D–7F and 81–DF | 1 byte, 80–EF (PC-1421: up to F9); PC-1403/1425 also `EF xx` | always 2 bytes, `FE xx` |
| Highest line number | 999 | 65279 (PocketTools) | 65279 (PocketTools) |
| Tape BASIC ID | 20 | 70 | 72 (PocketTools) |

Sources per row are in the sections below. Model grouping follows PocketTools' token groups
[S:POCKETTOOLS-EN p.27] and was checked against the ROM keyword tables where a dump exists.

## Old series (PC-1245/1250/1251/1255)

```
FF | E0 10 | 51 34 44 49 41 45 42 | 00 | E0 20 … 00 | … | FF
   | 10     A  =  4  9  1  5  2   | end
```

| Item | Rule | Source |
|---|---|---|
| Start marker | FF before the first line | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.19-20] |
| Line number | 2 bytes: E0 + hundreds digit, then tens and units as packed BCD. 10 = `E0 10`, 123 = `E1 23` | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.20] [S:SHARP-1250A-TAPE p.12] |
| Body | characters and 1-byte tokens | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.19] |
| Line end | 00 | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.20] [S:SHARP-1250A-TAPE p.12] |
| Program end | FF in RAM; NEW just moves the end marker behind the start marker | [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.20] |
| On tape | the lines, then F0 | [S:SHARP-1250A-TAPE p.3, p.13] |

Example from Laue's PC-1251 dump: `40 GOTO 20` = `E0 40 D7 42 40 00` [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.19].
Sharp's own example, `10 INPUT A,B` = `E0 10 C2 51 1B 52 00` [S:SHARP-1250A-TAPE p.12].

### Old character set

Characters use the old code, not ASCII [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.119]:

| Code | Characters |
|---|---|
| 10–1F | insert mark, space, `"`, `?`, `!`, `#`, `%`, `¥`, `$`, π, √, `,`, `;`, `:`, `@`, `&` |
| 30–39 | `(` `)` `>` `<` `=` `+` `-` `*` `/` `^` |
| 40–49 | digits 0–9 |
| 4A–4C | `.`, exponent E, full block |
| 51–6A | A–Z |
| 82–84 | `>=`, `<=`, `<>` (stored as tokens) |

The ROM keyword table spells every keyword in this code (A = 51 … Z = 6A, space = 11, `$` = 18)
[ROM:pc1250/bas-1250.rom@412A]. PocketTools' `wav2bin.c` table `CodeOld` agrees and fills 4D/4E as `~`/`_`.

### Old tokens

File: [data/tokens-pc125x.csv](data/tokens-pc125x.csv), extracted from the keyword table
[ROM:pc1250/bas-1250.rom@412A] (same codes at [ROM:pc1245/bas-1245.rom@412A]). Differences inside the family:

- 9B SETCOM is a live keyword on the PC-1250 and PC-1253; on the PC-1245 its table entry is blanked
  [ROM:pc1245/bas-1245.rom@412A] [ROM:pc1253/bas-1253.rom@40F6].
- 9C and 9D (OPEN, CLOSE per PocketTools) have blanked entries in all three ROMs; Laue lists 9B–9D as unused
  [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.119].
- The PC-1253 table lacks 96 ERROR and 9D [ROM:pc1253/bas-1253.rom@40F6].

## New series (PC-1260 … PC-1460)

```
FF | 00 0A | 03 | DE 41 0D | 00 14 | 02 | D8 0D | FF
   | 10    | len| PRINT A CR | 20  | len| END CR | end
```

| Item | Rule | Source |
|---|---|---|
| Start marker | FF (PC-1350: at 6030) | [S:SHARP-1350-MLRM p.26, p.38] |
| Line number | 2 bytes binary, high byte first: 12 = `00 0C`, 123 = `00 7B` | [S:SHARP-1260-TAPE p.12] [S:SHARP-1350-MLRM p.177] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.41] |
| Length | 1 byte: number of bytes after it, up to and including the 0D | [S:SHARP-1260-TAPE p.12] [S:SHARP-1350-MLRM p.26, p.177] |
| Body | ASCII characters and tokens | [S:SHARP-1350-MLRM p.26] |
| Line end | 0D | [S:SHARP-1350-MLRM p.26] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.41] |
| Program end | FF | [S:SHARP-1350-MLRM p.26] [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.41] |
| On tape | the lines, then FF FF + checksum | [S:SHARP-1260-TAPE p.1-2] |
| Largest line number | 65279 (FEFF); a first byte FF would read as the end marker | PocketTools `bas2img.c` (unverified) |

What the PC-1403 stores for a typed line (spaces, lower case, line numbers, `DATA`, the √ and π keys):
[PC-140x-BASIC.md](../PC-140x/PC-140x-BASIC.md#how-a-typed-line-is-stored-pc-1403).

The length byte lets the interpreter skip from line to line without scanning
[S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.42]. On the PC-1350 the system pointers at 6F01/6F03 hold the
addresses of the start and end markers (high bytes FF) [S:SHARP-1350-MLRM p.40].

Sharp's tape-paper example, `10 INPUT A,B` / `20 C=√(A*A+B*B)` / `30 PRINT C` / `40 END`:
`00 0A 05 DF 41 2C 42 0D  00 14 0D 43 3D FC 28 41 2A 41 2B 42 2A 42 29 0D  00 1E 03 DE 43 0D  00 28 02 D8 0D`
[S:SHARP-1260-TAPE p.12] [S:SHARP-1350-MLRM p.177].

### New character set

20–7E are ASCII [S:SHARP-1350-MLRM p.138] [S:BERWANGER-1360-SH p.66]. Codes F0 and up are not tokens but special
characters on the PC-1350: F5 ♠, F6 ♥, F7 ♦, F8 ♣, F9 ■, FA □, FB π, FC √; FF is the program begin/end code
[S:SHARP-1350-MLRM p.138]. So `√` inside a line is the character FC, not the SQR token 94 (the example above uses FC).
PocketTools adds F1–F4 年 月 日 円 for Japanese models and notes that the PC-1401/1402/1421 show 5C as `¥`
(`wav2bin.c` `CodeNew`).

### New-series tokens

| File | Models | Notes |
|---|---|---|
| [data/tokens-new.csv](data/tokens-new.csv) | PC-1260/61/62, 1350, 2500, 1401/02, 1403/03H, 1425, 1450, 1460 | one code space; each model implements a subset. Only B9 clashes: EQU# on the PC-1260, TEST on the PC-2500 |
| [data/tokens-pc1421.csv](data/tokens-pc1421.csv) | PC-1421 (EL-5510) | shares 81–B7 and C0–E4 with the PC-1401; financial keywords at B8–BF, CE–CF, E5–F9. MDF is BB here but 80 on the PC-1403 |
| [data/tokens-new-ef.csv](data/tokens-new-ef.csv) | PC-1403/03H, PC-1425, PC-1460 (PocketTools: also 1416G/17G, 1440, 1445) | second byte of the two-byte `EF xx` tokens |

The ROM keyword tables used are listed in each CSV header, e.g. [ROM:pc1350/bas-1350.rom@A638] and
[ROM:pc1403/extrom08.bin@446E]. The PC-1350 table agrees with Sharp's printed code chart [S:SHARP-1350-MLRM p.138].

Model subsets that matter when reading a foreign program: 81–90 (REC … FACT) exist only on the PC-1401/1403/1450
and PC-1421 (PC-1425 has a few of them); B9/BA EQU#/MEM# only on the PC-126x; BB–BF file commands not on the PC-1260 or PC-1401;
E6–EB graphics only on the PC-1350/2500.

### Two-byte tokens on the PC-1403 class

The PC-1403 and PC-1425 keep a second keyword table whose entries are stored behind a prefix byte EF:
EOF = `EF 80`, XOR = `EF A1`, RENUM = `EF A8`, FILES = `EF B0`, OUTPUT = `EF E0` …
[ROM:pc1403/extrom08.bin@485A] [ROM:pc1425/b0-1425.bin@4813] [S:PC14XX-INTERNALS]. Supporting ROM evidence:
the byte pair 67 EF (`CPIA EF`) occurs nine times in PC-1403 bank 0 (first at [ROM:pc1403/extrom08.bin@5A0B]),
21 times over its four banks, and never in the PC-1401 ROMs. PocketTools uses the same prefix (`bas2img.c` `BAS_NEW_CODE` = EF). The PC-1403 tokenizer writes EF and then the
code when a word matches the second table [ROM:pc1403/extrom08.bin@6F9B]; `10 REN.:P.:X.:MD.` is stored as
`EF A8 3A DE 3A EF A1 3A 80` [EMU:c1403-keyword-abbrev]. Table layout and the abbreviation rule:
[PC-140x-BASIC.md](../PC-140x/PC-140x-BASIC.md#keyword-tables-and-abbreviations-pc-1403).

## Extended series (PC-1360, PC-1475, PC-1280)

| Item | Rule | Source |
|---|---|---|
| Start / end marker | FF / FF; their addresses are in the interpreter's parameter block | [S:BERWANGER-1360-SH p.9] |
| Line | line number high, low; distance to line end; codes; 0D | [S:BERWANGER-1360-SH p.9] |
| Keywords | every keyword is two bytes: FE, then the code | [S:BERWANGER-1360-SH p.9, p.65] |
| Characters | ASCII | [S:BERWANGER-1360-SH p.66] |
| Numeric line numbers after GOTO/GOSUB etc. | compiled to `1F hi lo` behind GOTO, GOSUB, THEN, RESTORE, ARUN, AUTOGOTO and each `,` of an `ON … GOTO/GOSUB` list, if the number is 1–65279 and followed by `,`, `:` or the line end; else digits (`GOTO 10+1`, `GOTO 0`) | [ROM:pc1360/B0-1360.rom@54E8] [EMU:Calc-U-1403 PC-1360 v5]; PocketTools `bas2img.c` (`BAS_EXT_LINE_NB`) agrees |
| Blanks | dropped outside strings, inside keywords too (`P R I N T`, `OPEN $`); unlike the PC-1403, also every blank after REM | [EMU:Calc-U-1403 PC-1360 v5] |
| Lower case | never a keyword, and kept as lower case outside strings (the PC-1403 stores upper case) | [EMU:Calc-U-1403 PC-1360 v5] |
| Line length | at most 78 body bytes after tokenizing; a longer line is refused with ERROR 3 | [EMU:Calc-U-1403 PC-1360 v5] |

Tokens: [data/tokens-ext-fe.csv](data/tokens-ext-fe.csv), from [ROM:pc1360/B0-1360.rom@58E9] and
[ROM:pc1475/b0-1475.rom@4C94]; it agrees with Berwanger's list [S:BERWANGER-1360-SH p.65]. The code numbers differ
completely from the new series (PRINT = `FE 60` here, DE there). The PC-1475 adds the PC-1401-style functions 81–90,
XOR (A5), DEFDBL/DEFSNG and file-record keywords; the PC-1360 dump has the Kanji string functions (D3, E0–E2, ED–EF).
Unlike the other families, the ROM table entry is `[flags|len] [token] [handler hi lo] [name]`
[ROM:pc1360/B0-1360.rom@58E9].

Every keyword, each dotted prefix of every keyword (251 lines) and the rules above were typed on the PC-1360 ROM
(version 5) in Calc-U-1403 and the program area read back [EMU:Calc-U-1403 PC-1360 v5]; the fixtures are in Sharp-Data-Exchange `crates/sharpdx/tests/fixtures/pc1360/`.
The ROM's listing (`LIST`, `SAVE ,A`) puts a blank before and after each keyword, writes compiled line numbers in
decimal and spells FB/FC as ` PI `/` SQR `, inside strings too [EMU:Calc-U-1403 PC-1360 v5].

## Recognising the format

| Evidence | Format |
|---|---|
| Tape ID 20/21 | old |
| Tape ID 70/71 | new (check model for `EF xx` tokens and the PC-1421 table) |
| Tape ID 72/73 | extended [ROM:pc1360/B4-1360.rom@689F] |
| RAM image: FF, then a byte E0–E9 followed by a valid BCD byte | old |
| RAM image: FF, then two bytes and a length byte that points at a 0D | new or extended |
| Bytes FE xx inside lines | extended (or a Japanese new-series model, where FE xx are two-byte characters per PocketTools) |
| Bytes EF xx inside lines | PC-1403 class |
| Letters 51–6A, line ends 00 | old |

## Conflicts and corrections

- The research summary describes the old format as "line hi, lo + tokens + 00" [R:report-cpu]. The line number is
  in fact BCD with an E prefix [S:ANWENDUNGSHANDBUCH-SHARP-PC1245-1251-1260-1261-I p.20] [S:SHARP-1250A-TAPE p.12];
  PocketTools' `bas2img.c` writes it the same way.
- The same summary gives FE as the two-byte prefix of the PC-1403/1425/1440/1445/1460 [R:report-cpu]. The PC-1403 and
  PC-1425 ROMs and PC14XX-INTERNALS show EF; FE is the extended series' prefix.
- PC-1421 B9: the ROM spells AMRT, PocketTools ARMT [ROM:pc1421/bas-1421.rom@C0CF].
- PC-1421 abbreviations: a dot takes the first entry of its table whose name starts with the letters typed, even
  after a complete word, so these read as financial keywords: AM. AMR. AP. BA. BG. BGN. BGNO. BGNOF. CF. COM. DAY.
  DAYS. EF. ER. ERA. ERAS. FI. INT. IR. MA. MD. NP. PM. SE. SI. SIN. SINT. SP. SPR. [ROM:pc1421/bas-1421.rom@C0CF].
  Typed into its ROM: `SI.` and `SIN.` store F7 (SINTE), `INT.` F4 (INTE), `MER.` `M` E5 (ERASE), `P.` DE (PRINT);
  every other prefix of a PC-1401 keyword stores what the PC-1401 stores (`abbrev.bas` of sde's PC-1401 fixtures)
  [EMU:c1421-headless].
- PocketTools lists CSI, INP, OUT, CIRCLE, PAINT in the EF table. CIRCLE and PAINT are the PC-1460's
  [ROM:pc1460/extrom00.bin@48BF]; CSI, INP and OUT are in no ROM checked (presumably PC-1440/1445, no dump).
- PocketTools puts MDF at 80 for "PC-1401 version 1"; the PC-1401 dump in `roms/` (the later ROM) has no 80 token,
  the PC-1403 has it [ROM:pc1401/bas-1401.rom@AA91] [ROM:pc1403/extrom08.bin@446E].
