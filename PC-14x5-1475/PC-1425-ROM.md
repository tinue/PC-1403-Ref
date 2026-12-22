# PC-1425 ROM

Summary: What the PC-1425's ROM contains (table mode, distributions), how it differs from the PC-1403's, and its bugs.
Scope: PC-1425 only. What it shares with the PC-1403 is in [../PC-140x/](../PC-140x/): memory map, system RAM, ROM routines, defects.
Sources: ROM:pc1425/*, ROM:pc1403/*, ROM:pc1460/*, PC-1425-MODE-D-EMPLOI-FR, SARETZ-1350-SPB-B, EMU (as marked)
Status: ROM-verified; column *Seen* says what was also observed in the emulator, nothing of it on a real PC-1425

The CPU has the PC-1403's mask ROM: the dump is byte-identical, and all 3,832 calls and jumps of the four banks into 0000–1FFF land on the start of an
instruction. The banks are the PC-1403's and PC-1460's BASIC, tape, printer, disk and plotter code with a statistics part in place of the
PC-1403's matrix part and most of its scientific functions.

The images are PockEmul's. They lack four of the eight banks (next section), and the emulator's authors wrote "POCKEMUL" into bank 08 at 7FF0 [ROM:pc1425/b0-1425.bin@7FF0].

## Banks

| Bank | Image | Contents | Source |
|---|---|---|---|
| internal | `cpu-1425.bin` | as PC-1403. The jump table 1E90–1FCC fits only the PC-1403: here most slots reach another function | [ROM:pc1425/cpu-1425.bin@1E90] |
| 08 | `b0-1425.bin` | evaluator, functions, line editor, statement loop; keyword tables at 445E and 4813 (prefix EF); element and row operations on the statistics tables 7CA9–7FE0 | [ROM:pc1425/b0-1425.bin@445E] [ROM:pc1425/b0-1425.bin@4813] |
| 09 | `b1-1425.bin` | PRINT, LPRINT, LIST, serial output, DELETE, RENUM; from 7380 the plotter statements as in the PC-1460 | [ROM:pc1425/b1-1425.bin@5C96] |
| 0A | `b2-1425.bin` | cold start, tape, serial port, CE-140F, variables | [ROM:pc1425/b2-1425.bin@4000] |
| 0B | `b3-1425.bin` | CAL and STAT mode (to 4C74), table mode (4C75–6F52), distribution functions (6F53–7D06) | [ROM:pc1425/b3-1425.bin@4C90] |
| 0C, 0E | not dumped | called at 4000 (both), 4003, 4006, 4009 (0E): percentage points of the distributions, files of the table mode (inferred from the calls) | [ROM:pc1425/b3-1425.bin@4128] |

A service routine nothing calls selects 08–0F in four pairs [ROM:pc1425/b1-1425.bin@6901], so the ROM has eight banks, 128 KB, as Saretz writes [S:SARETZ-1350-SPB-B p.172].

## Status bits that differ from the PC-1403

| Address | PC-1425 | PC-1403 | Source |
|---|---|---|---|
| 303D b4 | RUN | PRO | [ROM:pc1425/b0-1425.bin@5752] |
| 303C b5 | PRO | – | [ROM:pc1425/b0-1425.bin@5752] |
| 303C b6 | STAT | – (STAT is 303C b3) | [ROM:pc1425/b3-1425.bin@41D6] |
| 303D b6 | CAL | CAL | [ROM:pc1425/b3-1425.bin@4206] |
| FF11 | 02 = variable area valid | 01 | [ROM:pc1425/b2-1425.bin@4212] |

## Statements and functions the PC-1403 does not have

| Keywords | Token | Note | Source |
|---|---|---|---|
| `NDS TDS XDS FDS` | EF 98–9B | probability of a normal, t, chi-square, F value: `FDS (n1,n2,x)` | [ROM:pc1425/b3-1425.bin@6F53] |
| `PND PTD PXD PFD` | EF 88–8B | the value that belongs to a probability; p is rounded to 3 decimals, below 0.0005 it becomes 0 | [ROM:pc1425/b3-1425.bin@70CC] |
| `BDS PDS` | EF 8C, 8D | binomial and Poisson distribution | [ROM:pc1425/b3-1425.bin@7275] [ROM:pc1425/b3-1425.bin@72EE] |
| `NCR NPR` | EF 86, 87 | keys SHIFT J, SHIFT H | [ROM:pc1425/b0-1425.bin@7B28] |
| `ERASE` | EF C0 | as on the PC-1360 | [ROM:pc1425/b0-1425.bin@6FAE] |
| `BASIC TEXT OPEN$ CONSOLE CONVERT`, `LOAD`, `SAVE`, `INPUT #1`, `PRINT #1` for the serial port, `LLINE RLINE GLCURSOR LTEXT GRAPH LF CSIZE COLOR SORGN CROTATE` | as PC-1460 | as on the PC-1460; no `CIRCLE`, no `PAINT` | [ROM:pc1425/b0-1425.bin@4813] |

Missing against the PC-1403: `HEX DECI DEG DMS POL REC HSN HCS HTN AHS AHC AHT MDF XOR` and the matrix mode.

Functions: normal by Hastings' approximation; chi-square, F and t by finite series below 40 degrees of freedom, from 40 on by approximations (error up to about
3E-4) [ROM:pc1425/b3-1425.bin@7528]. BASIC rounds the probabilities to 4 decimals, with 40 and more degrees of freedom to 3 [ROM:pc1425/b0-1425.bin@5BFA].

## Table mode

Ten spreadsheets, kept as BASIC arrays: titles `T0$`–`T9$`, headings `D0$`–`D9$`, data `D0(,)`–`D9(,)` [S:PC-1425-MODE-D-EMPLOI-FR p.13]. RUN, CLEAR and NEW keep a
complete set and delete an incomplete one [ROM:pc1425/b0-1425.bin@709A] [EMU:c1425-patched]. A cell without a value has the exponent 99. ENTER writes the statistics of the
chosen columns into the variables Z (n), Y Σx, X Σx², W Σxy, V Σy, U Σy², T mean x, S s, R σ, Q P O the same of y, N r, M a, L b [ROM:pc1425/b3-1425.bin@5EE9].
The state is in FE0F–FE27: FE16 = table shown + 1, FE10 and FE11 last column and row, FE20 and FE21 the cell, FE27 which kind of cell is shown.

## Behaviour that differs from the PC-1403

| Input | PC-1425 | PC-1403 | Source |
|---|---|---|---|
| a load or a new line that would reach the variables | ERROR 6 | the variables are deleted | [ROM:pc1425/b0-1425.bin@6B90] [ROM:pc1425/b2-1425.bin@5A1F] |
| `GOTO 0+20` | jumps to line 20 [EMU:c1425-patched] | ERROR 4 | [ROM:pc1425/b0-1425.bin@74E1] |

## Defects

*Seen*: **EMU** = in Calc-U's PC-1403H model with these four banks; **code** = read only. STAT and CAL mode unless marked.

| Trigger | Effect | Right | Address | Seen |
|---|---|---|---|---|
| table mode, column of two rows 111111, key D.V. | 50. The sum of squares has only 10 digits, the variance becomes −1, and the failed root is not noticed | `****` (σ = 0) | 0B:6C90 [ROM:pc1425/b3-1425.bin@6C90] | EMU |
| the same with 111111 and 111112, 123456 twice | 47.727 for the larger one; 50. | 60; `****` | 0B:6C90 | EMU |
| table mode: totals shown, then a row deleted or a value changed, another table and back | the old totals are shown as valid. The undumped bank 0E may prevent this on the machine | calculate again | 0B:4FA2 [ROM:pc1425/b3-1425.bin@4FA2] | EMU |
| 1 (x,y), then DISTRIBUTION N(x), 1.5 | E; 2 is accepted, and so is 1.5 without the (x,y) | 0.0668 | 0B:7CC5 [ROM:pc1425/b3-1425.bin@7CC5] | EMU |
| STAT: χ² for n = 1E9, p = 0.1 | E: the search starts at p instead of n. Inexact from about n = 1E5 (code) | `PXD (1E9,.1)` gives 1000000000 | 0B:7B8D [ROM:pc1425/b3-1425.bin@7B8D] | EMU |
| (x,y), CAL, C-CE, CAL, (x,y) | E: C-CE drops the mark for two variables | 0 | 0B:43DD [ROM:pc1425/b3-1425.bin@43DD] | EMU |
| 1 DATA, CD, (x,y) | E: with n = 0 again, "no data" is not set | 0 | 0B:490A [ROM:pc1425/b3-1425.bin@490A] | EMU |
| `BDS (0,5,0)`, `BDS (1,5,5)`, `PDS (0,0)` | ERROR 2 | 1 | 0B:7275, 72EE [ROM:pc1425/b3-1425.bin@7275] | EMU |
| a function of one argument with two: `SIN (4,7.8)`, also ASC, LEN, NOT, `-(4,7.8)` | 0.0992, the value of `XDS (4,7.8)` | ERROR 9 | 08:5ABC [ROM:pc1425/b0-1425.bin@5ABC] | EMU |
| a string in only one of the last two arguments: `BDS (1,2,"A")`, `TDS (4,"A")`, `PXD ("A",1)` | crash: the RTN goes into RAM, then MEMORY ALL CLEAR O.K.? `NCR ("A",1)` is safe | ERROR 9 | 08:5B70, 5BD7 [ROM:pc1425/b0-1425.bin@5B70] | EMU |
| `NCR (200,50)` | ERROR 2: the product exceeds 1E100 before the division | 4.538583779E 47 | 08:7B28 [ROM:pc1425/b0-1425.bin@7B28] | EMU |
| `INPUT #1 A,B,C`, the sender goes on without handshake after the line ends (`1` CR `3` CR `5` CR) | the last character before a line end that was held is read again: 1, 3, 3 (seen so on the PC-1450 in MAME). The byte taken from the 4-byte receive buffer is marked one place too low | 3 | 0A:54AF [ROM:pc1425/b2-1425.bin@54AF] | EMU (with the PC-1460's ROM) |
| program locked with `PASS "w";`: `CLEAR` | ERROR 1, but A–Z are 0 already | nothing changed | 08:709A [ROM:pc1425/b0-1425.bin@709A] | EMU |
| the same, `10 DIM B(5)`, `RUN` twice | ERROR 3 IN 10 the second time: RUN no longer deletes the arrays | runs | 08:70AE [ROM:pc1425/b0-1425.bin@70AE] | EMU |

`PASS "w";` with the semicolon locks a program for good: `PASS "w"` then gives ERROR 9 [ROM:pc1425/b0-1425.bin@6EBE]. The manual does not mention it.
